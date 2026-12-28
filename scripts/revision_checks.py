"""Re-test the v0.3.9 disputed poses against the reopened checkpoint meshes.

Run after Blender verify.py with the same PYTHONPATH as motion_check.py.
A rejected position is a counterexample, never an installation step. All
lengths are BU unless otherwise marked. The camera-independent measurements
are local to the bearing under test. No modification of the assembled kit.
"""
import argparse
from functools import lru_cache
import json
from math import radians

from assembly_review import assemble, obstacles, routes
from installation import read_table
from motion_check import CACHE, checked_scan, certify, gap_box
from neck_check import chords
from placements import at, point, turn, head
from retainers import CATCHES, PINS, pose
from solid_mesh import ROOT, Manifold, np, solid
from hinges import JAW

OUTPUT = ROOT/'references/data/engineering/revision039/Witness.json'


@lru_cache(None)
def scan(mode):
    return checked_scan(mode)


@lru_cache(None)
def shape(mode, name):
    if name not in scan(mode)['arrays_sha256']:
        raise ValueError((mode, name))
    with np.load(CACHE / mode / (name+'.npz')) as data:
        return solid(data['xyz'], data['triangles']), data['xyz']


def body(name, mode='Combined'):
    return shape(mode, name)[0]


def collision(trial, mode, skip):
    hits = {}
    for part in scan(mode)['parts']:
        name = part['id']
        if not part['installed'] or name == skip:
            continue
        other = body(name,mode)
        if gap_box(trial.bounding_box(), other.bounding_box()) > 0.:
            continue
        overlap = trial ^ other
        if not overlap.is_empty() and overlap.volume() > 1.e-10:
            hits[name] = dict(volume_BU3=overlap.volume(), bounds_BU=overlap.bounding_box())
    return hits


def shield():
    """Recover the actual oblique seat independently from the upper strut."""
    name = 'Cockpit_06'
    socket = 'Frame_03_Neck'
    bearing = next(c for c in CATCHES if c.step=='F03' and c.male.endswith('L'))
    matrix = pose('Combined', socket) @ np.linalg.inv(pose('Frame', socket)) @ bearing.world
    p, direction = matrix[:3,3], matrix[:3,2]
    pivot = p + (.5-p[0])/direction[0]*direction
    skew = np.cross(-direction, np.eye(3)).T
    rotation = np.eye(4)
    rotation[:3,:3] += -skew + skew @ skew
    results = {}
    for key, r in (('retained',np.eye(4)), ('Rx_minus_90',turn(0,-np.pi/2)), ('bore_minus_90',rotation)):
        trial = body(name).transform(at(pivot,pivot,r)[:3])
        # 14 equally spaced transverse sections through the engaged pin.
        gaps=[]
        for x in np.linspace(.470,.535,14):
            c=p+(x-p[0])/direction[0]*direction
            for angle in np.linspace(0.,2*np.pi,128,endpoint=False)+.009:
                axis=np.array([0.,np.sin(angle),np.cos(angle)])
                a=next((lo for lo,hi in chords(body(socket),c,axis) if lo>0.),None)
                b=next((hi for lo,hi in chords(trial,c,axis) if lo<0.<hi),None)
                if a is not None and b is not None and 0 < b < a < .1:
                    gaps.append(a-b)
        hits = collision(trial,'Combined',name)
        gap = trial.min_gap(body('Cockpit_08'),.5)
        if key=='retained':
            if hits or gap>.002 or len(gaps)!=14*128:
                raise ValueError(('shield retention',hits,gap,len(gaps)))
        elif not hits or gap<=.002:
            raise ValueError(('reconsider alternative shield position',key,hits,gap))
        results[key] = dict(good_rays=len(gaps), failed_rays=14*128-len(gaps),
                            radial_gap_BU=[min(gaps), max(gaps)] if gaps else None,
                            beam_gap_BU=gap, collisions=hits)
    return dict(pivot_BU=pivot.tolist(), bore=direction.tolist(), trials=results)


def beams():
    """Validate both cockpit side pegs, upper catches and wheel axes."""
    sides = {}
    for side,sign,k,wall,holder,seat in (
            ('L', 1,'Cockpit_08','Cockpit_02_D','Armor_33','Frame_03_C'),
            ('R',-1,'Cockpit_07','Cockpit_02_C','Armor_32','Frame_03_B')):
        pin = 'Armor_07_'+side
        post = point(pose('Combined',wall),(.895*sign,-.125,2.565))
        latch = point(pose('Combined',k),PINS['longeron_'+side].root)
        rotor = point(pose('Combined',pin),PINS['shoulder_root'].root)
        beam = body(k)
        sections=[]
        for axis in np.eye(3)[1:]:
            hole = chords(beam,post,axis)
            peg = chords(body(wall),post,axis)
            lo = max(b for a,b in hole if b<0)
            hi = min(a for a,b in hole if a>0)
            p,q = next((a,b) for a,b in peg if a<0<b)
            if not (lo<p<q<hi and abs(lo+hi)<5.e-6 and abs(p+q)<5.e-6):
                raise ValueError(('peg or hole off centre',side,hole,peg))
            sections.append(dict(hole_diameter_BU=hi-lo, peg_diameter_BU=q-p))
        gaps = {other:beam.min_gap(body(other),.1) for other in (wall,holder,pin,seat)}
        if not all(.0001 < d < .002 for d in gaps.values()):
            raise ValueError(('beam seats',side,gaps))
        trials=[]
        for angle in (55.,62.5,70.):
            motion = at(latch,latch,turn(0,radians(angle)-.172))
            test = beam.transform(motion[:3])
            trials.append(dict(angle_deg=angle,
                post_miss_BU=float(np.linalg.norm((point(motion,post)-post)[1:])),
                rotor_miss_BU=float(np.linalg.norm((point(motion,rotor)-rotor)[1:])),
                seat_overlap_BU3=(test ^ body(seat)).volume()))
        if min(t['post_miss_BU'] for t in trials) < 1.6 or trials[0]['seat_overlap_BU3']<=0:
            raise ValueError(('revisit tilt trials',side,trials))
        sides[side] = dict(part=k,post_BU=post.tolist(),latch_BU=latch.tolist(),rotor_BU=rotor.tolist(),
                           arm_min_z_BU=beam.bounding_box()[2], wall_max_z_BU=body(wall).bounding_box()[5],
                           sections=sections, gaps_BU=gaps, trials=trials)
    return dict(seat_max_z_BU=body('Cockpit_02_A').bounding_box()[5],
                pilot_max_z_BU=body('Cockpit_02_H').bounding_box()[5], sides=sides)


def jaw():
    """Move the pin and the two fork tips together, keeping the upper seat."""
    def local(name):
        return body(name).transform(np.linalg.inv(head('Combined'))[:3])

    def slab(x,y,z,sx,sy,sz):
        return Manifold.cube([sx,sy,sz],True).translate((x,y,z))

    mask = local('Frame_14')
    axle = local('Armor_26') ^ slab(0,-1.395,.149,.548,.392,.1924)
    ears = local('Armor_18') ^ slab(0,-1.397,.149,.47,.194,.202)
    def test(z):
        pin, fork = [b.translate((0.,0.,z-JAW[2])) for b in (axle, ears)]
        return dict(z_BU=z, pin_overlap_BU3=(pin^mask).volume(), fork_overlap_BU3=(fork^mask).volume(),
                    gap_BU=(pin+fork).min_gap(mask,.002))
    lo, hi = JAW[2], .4
    samples=[test(q) for q in (lo,.4,.94,.99,1.04,1.09)]
    if samples[0]['gap_BU']<.0001 or not all(
            r['pin_overlap_BU3']>0 and r['fork_overlap_BU3']>0 for r in samples[1:]):
        raise ValueError(('revisit hinge height',samples))
    for _ in range(24):
        mid=(lo+hi)*.5
        if test(mid)['gap_BU']<1.e-5:
            hi=mid
        else:
            lo=mid
    return dict(local_Z_gap_below_1e_5_BU=[lo,hi], trials=samples)


def cheeks(mode):
    """Preassembly and diagnostic 90° arcs with chin and sides parked."""
    book=[s for s in read_table('Steps') if s['mode']==mode]
    states,errors=assemble(mode,book,scan(mode))
    if errors:raise ValueError(errors)
    paths={r[1]:r for r in routes(mode,states)}
    def stock(k):return body(k,mode)
    installed={r['id'] for r in scan(mode)['parts'] if r['installed']}
    parked={}
    for name in ('rear panel','side swing L','side swing R','chin hinge'):
        _,_,_,moving,_,values,op=paths[name]
        for k in moving:
            parked[k]=op(stock(k),max(values))
    records={}
    for side in 'LR':
        step,_,_,moving,fixed,_,op=paths['cheek '+side]
        k,=moving
        piece,points=shape(mode,k)
        pre=certify(k,piece,points,obstacles(fixed,op,stock),op,0.,90.)
        scene={j:parked[j] if j in parked else stock(j) for j in installed-moving}
        entry=dict(step=step, preassembly_90_deg=dict(pre))
        if mode=='Armor':
            entry['parked_90_deg']=dict(certify(k,piece,points,scene,op,0.,90.))
        else:
            def hits(a):
                item=op(piece,a)
                return sorted(j for j,c in scene.items()
                              if gap_box(item.bounding_box(),c.bounding_box())<1.e-6
                              and item.min_gap(c,.00001)<1.e-6)
            lo,hi=0.,.25
            if hits(lo) or not hits(hi):
                raise ValueError(('review cheek sweep',k,hits(lo),hits(hi)))
            for _ in range(18):
                mid=(lo+hi)/2
                if hits(mid):
                    hi=mid
                else:
                    lo=mid
            against,=hits(hi)
            datum=np.linalg.inv(head(mode))
            tests=[]
            for angle in (.18,1.,12.,45.,90.):
                cut=(op(piece,angle)^scene[against]).transform(datum[:3])
                if cut.volume()<=0:
                    raise ValueError(('revisit interference',k,angle))
                tests.append(dict(angle_deg=angle,volume_BU3=cut.volume(),bounds_BU=cut.bounding_box()))
            entry.update(parked_gap_below_1e_6_deg=[lo,hi], obstacles=[against], interference=tests)
        records[k]=entry
    return records


def top_end(mode,report=None):
    """Separate the in-slot stroke from a hypothetical opening of the finished kit."""
    from mask_roof import read_scene, installed_sensor, sweep, lid, LID, OPEN
    if report is None:
        objects,info=read_scene(mode)
        report=dict(scene=info)
        if mode!='Armor':
            report['installed_sensor']=installed_sensor(objects,mode)
        if mode!='Frame':
            report['open_lid']=sweep(objects,LID,lid,OPEN,3.,'deg')
    info=report['scene']
    if info['parts_sha256']!=scan(mode)['parts_sha256']:
        raise ValueError('Wrong roof test '+mode)
    result=dict(installed=info['installed'])
    if mode!='Armor':
        sensor=report['installed_sensor']
        if sensor['first_refined'] or not sensor['sampled_pairs_clear']:
            raise ValueError('Sensor travel '+mode)
        stop=sensor['upper_stop']
        result.update(sensor_design_BU=sensor['range'],neighbours=sensor['neighbours'],
                      proof=sensor['intervals_with_all_neighbours'],
                      sampled_gap_BU_and_pose=sensor['near_minimum_BU_and_pose'],
                      limit=stop['obstacle'],limit_bracket_BU=stop['bracket'])
    if mode!='Frame':
        hit=report['open_lid']['first_refined'][0]
        result.update(roof_first_hit=hit['obstacle'],roof_bracket_deg=hit['bracket'])
    return result


def sight():
    """Negative control for C01.1 of the loose-parts preparation.

    Keep the sight at its *later*, raised position over the helmet. Slide
    the inclined pilot down the actual C01 preparation path. Compare this
    hypothetical placement with the formal forward parking position.
    """
    from hashlib import sha256
    from guide_check import law, fixtures, transform
    from handoffs import snapshot
    from installation import OUT, fingerprint
    prep=json.loads((OUT/'Preparation.json').read_bytes())
    guide=json.loads((OUT/'Guide.json').read_bytes())
    if prep['draft'] or guide['inputs']!=fingerprint():
        raise ValueError('Use the checked formal guide')
    for path,expected in prep['inputs'].items():
        if sha256((ROOT/path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=expected:
            raise ValueError('Revalidate '+path)
    page,=prep['modes']['Cockpit']
    actions=page['actions']
    pilot,sight='Cockpit_02_H','Cockpit_02_F'
    run,=actions[0]['runs']
    reach,=actions[7]['runs']
    down,=actions[8]['runs']
    if (page['id']!='C01' or len(actions)!=10 or run['moving']!=[pilot]
            or run['path']!='pilot lift' or run['axis']!=[0.,0.,1.]
            or run['start']!=1.98 or run['stop']!=0.
            or reach['moving']!=[sight] or reach['path']!='clearance C01.2'
            or down['path']!='remove sight' or down['start']!=.72):
        raise ValueError('Recheck pilot and sight preparation')
    parked=snapshot(actions[7],'start')[sight]
    early=snapshot(actions[7],'stop')[sight]
    for shot in actions[:7]:
        for end in ('start','stop'):
            if not np.allclose(snapshot(shot,end)[sight],parked,rtol=0,atol=2.e-8):
                raise ValueError('Sight not parked throughout the seat operation')
    human=body(pilot,'Cockpit')
    forward=body(sight,'Cockpit').transform(parked[:3])
    raised=body(sight,'Cockpit').transform(early[:3])
    initial=fixtures(actions[0])[pilot]
    samples=[]
    for height in np.linspace(run['start'],run['stop'],17):
        placement=transform(law(run),float(height))@initial
        person=human.transform(placement[:3])
        # An exact separating direction for this vertical translation.
        sep=person.bounding_box()[1]-forward.bounding_box()[4]
        if sep<=0 or not (person^forward).is_empty():
            raise ValueError('Check the parking position')
        samples.append(dict(lift_BU=float(height),forward_y_clearance_BU=sep,
                            raised_overlap_BU3=(person^raised).volume()))
    if (samples[0]['raised_overlap_BU3']>0 or
            min(samples[i]['raised_overlap_BU3'] for i in (4,11,16))<1.e-5):
        raise ValueError('Re-evaluate the early return of the sight')
    # The first collision is at the base of the control stick, well
    # before the helmet reaches the sight. Certify the whole clear prefix
    # separately, since several later contact windows are disconnected.
    from motion_check import RESERVE, Slide
    start=human.transform(snapshot(actions[0],'start')[pilot][:3])
    fall=Slide((0.,0.,-1.))
    def gap(distance):
        return fall(start,distance).min_gap(raised,.015)
    low=0.
    high=run['start']-next(s['lift_BU'] for s in samples if s['raised_overlap_BU3']>0.)
    if not gap(low)>RESERVE>=gap(high):
        raise ValueError('Check raised sight and start position')
    for _ in range(25):
        test=(low+high)/2
        if gap(test)>RESERVE:
            low=test
        else:
            high=test
    points=start.to_mesh64().vert_properties[:,:3].copy()
    clear=low-1.e-7
    prefix=certify(pilot,start,points,{sight:raised},fall,0.,clear)
    probe=high+.002
    overlap=fall(start,probe)^raised
    if not gap(low)>RESERVE>=gap(high) or overlap.volume()<1.e-9:
        raise ValueError('Check first approach to the sight')
    from pilot_fit import ORIGIN
    inverse=np.linalg.inv(transform(law(run),run['start']-probe)@initial)
    local=overlap.transform(inverse[:3]).translate(tuple(-a for a in ORIGIN))
    a,b,c,d,e,f=local.bounding_box()
    if not (-.05<a<d<.05 and -.56<b<e<-.45 and .2<c<f<.35):
        raise ValueError('Recheck first interference on the control stick')
    hit=dict(reserve_BU=RESERVE,certified_drop_BU=clear,intervals=prefix['intervals'],
             drop_bracket_BU=[low,high],remaining_lift_BU=run['start']-high,
             test_drop_BU=probe,overlap_BU3=overlap.volume(),
             cockpit_bounds_BU=list(overlap.bounding_box()),seat_local_bounds_BU=list(local.bounding_box()))
    return dict(step='C01',action=1,parked_through=7,return_action=8,early_return=hit,
                approach_BU=reach['start'],lower_BU=down['start'],samples=samples,
                preparation_sha256=sha256((OUT/'Preparation.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest())


def consistent(a,b):
    # Reordering floating point accumulations in the Boolean kernel can
    # change sub-ulp digits. Preserve all names, samples and count fields.
    if isinstance(a,dict):
        return isinstance(b,dict) and a.keys()==b.keys() and all(consistent(a[k],b[k]) for k in a)
    if isinstance(a,list):
        return isinstance(b,list) and len(a)==len(b) and all(consistent(x,y) for x,y in zip(a,b))
    if isinstance(a,float):
        return isinstance(b,float) and abs(a-b)<1.e-10
    return a==b


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Record new diagnostic observations')
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--sight',action='store_true',help='Check the C01 pilot and parked sight')
    mode.add_argument('--roof',action='store_true',help='Check only the roof and installed sensor')
    args=parser.parse_args()
    results=dict(library=scan('Combined')['parts_sha256'],mm_per_BU=scan('Combined')['mm_per_bu'])
    if args.sight:
        target=OUTPUT.with_name('Pilot.json')
        results.update(sight())
    elif args.roof:
        target=OUTPUT.with_name('Roof.json')
        results.update({m:top_end(m) for m in ('Armor','Frame','Combined')})
    else:
        target=OUTPUT
        results.update(Cockpit_06=shield(), Cockpit_07=beams(), Armor_26=jaw(),
                       Armor_19={m:cheeks(m) for m in ('Armor','Combined')})
    text=json.dumps(results,ensure_ascii=False,allow_nan=False,indent=2,sort_keys=True)+'\n'
    if args.write:
        target.write_text(text,encoding='utf-8',newline='\n')
    elif not consistent(json.loads(target.read_bytes()),json.loads(text)):
        raise ValueError('Diagnostics changed. Review the gauges and meshes before updating.')
    print('Checked the loose sight and pilot.' if args.sight else
          'Checked roof and sensor travel.' if args.roof else
          'Checked retained shield, cockpit posts, jaw height and cheek arcs.',target)


if __name__=='__main__':
    main()
