"""Negative controls for the installed latches and lift-off hinges.

All probes use the saved triangulations. A blocked counterfactual is NOT an
installed overlap: it is the collision that would occur if somebody skipped
the listed release. Compare at the same offset after the intended release.
The complete positive travel is covered separately by motion_check.py.
"""
from functools import lru_cache
import csv
import math
import numpy as np

from assembly_review import OUT, assemble, routes, releases, prepared, Hinge, Joint, write_table
from motion_check import checked_scan, RESERVE, parameters, fixture_spec, brace_spec
from print_audit import CACHE
from retainers import CATCHES, squeezed
from carriage import CARRIAGE
from saddle import bearings
from solid_mesh import arrays, solid, self_hits
from placements import MODEL, SIDES

MIN_BLOCK=1.e-10


def read(name):
    with (OUT/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def counterfactual(a,b,good_a,good_b,direction,offsets,opposite=False):
    """Find an actual solid interference and check the paired release."""
    for t in offsets:
        delta=t*np.asarray(direction)
        wrong=a.translate(delta)
        if wrong.min_gap(b,.0002)>1.e-6:
            continue
        blocked=(wrong ^ b).volume()
        if blocked<=MIN_BLOCK:
            continue
        after=good_a.translate(-delta if opposite else delta)
        gap=after.min_gap(good_b,.003)
        if gap<=RESERVE or not (after ^ good_b).is_empty():
            raise ValueError(f'Release failed at offset {t}, gap {gap}')
        return t,blocked,gap
    raise ValueError('No interference detected without a release')


def checks(mode,entries,mesh):
    paths={p[1]:p for p in entries}
    if len(paths)!=len(entries):
        raise ValueError('Duplicate path names in '+mode)
    small=[.043,.023,.063,.012,.084,.005,.099,.118,.177]
    def test(label,name,kind,moving,fixed,closed,after,direction,offsets=small,missing='latched'):
        step,path,_,a,b,values,motion=paths[name]
        if not ((moving in a and fixed in b) or (fixed in a and moving in b)):
            raise ValueError((step,name,'different pair',moving,fixed))
        if max(offsets)>max(values)+1.e-10:
            raise ValueError((step,name,'outside stroke'))
        try:
            pos,block,gap=counterfactual(*closed,*after,direction,offsets,opposite=kind in ('stop','lift_stop'))
        except Exception as e:
            raise ValueError((mode,step,name,label,missing,str(e))) from e
        return dict(mode=mode,step=step,mechanism=label,kind=kind,moving=moving,fixed=fixed,
                    omitted=missing,offset_BU=format(pos,'.10g'),overlap_if_forced_BU3=format(block,'.10g'),
                    gap_after_release_BU_capped=format(gap,'.10g'),travel=path,rotation_deg='')
    for joint in CATCHES:
        if joint.mode!=mode:
            continue
        path=next(p for p in entries if joint in releases(p[-1]))
        if isinstance(path[-1],Joint):
            # Arc length at the tip is reported alongside the angle.
            op=path[-1]
            a,b=mesh(joint.male),mesh(joint.female)
            after=prepared(joint.male,op,a)
            tip=joint.world[:3,3]+joint.shape.end*joint.world[:3,2]
            radius=np.linalg.norm(np.cross(tip-op.center,op.direction))
            for angle in (.55,.8,1.1,1.4,1.7):
                wrong=op(a,angle)
                block=(wrong ^ b).volume()
                if block<=MIN_BLOCK:
                    continue
                free=op(after,angle)
                gap=free.min_gap(b,.003)
                if (not (free ^ b).is_empty() or gap<=RESERVE):
                    raise ValueError('Canopy lock does not release')
                yield dict(mode=mode,step=path[0],mechanism=joint.pin,kind='split_pin',
                           moving=joint.male,fixed=joint.female,omitted='latched',
                           offset_BU=format(radius*math.radians(angle),'.10g'),
                           overlap_if_forced_BU3=format(block,'.10g'),
                           gap_after_release_BU_capped=format(gap,'.10g'),travel=path[1],
                           rotation_deg=format(angle,'.10g'))
                break
            else:
                raise ValueError('Canopy opens without a release')
            continue
        # Always withdraw the socket relative to the plug. This is equivalent
        # to withdrawing the male in the opposite direction.
        a,b=mesh(joint.female),mesh(joint.male)
        direction=joint.world[:3,2]
        sign=1 if joint.female in path[3] else -1
        # A01 plugs travel with a pivoted link. Compare the actual open
        # direction, then measure both witnesses in the common stud datum.
        op=path[-1]
        axis=direction
        if op.initial:
            hinge,angle=op.initial
            if ((joint.male,),hinge,angle) not in op.fixtures:
                raise ValueError('The stud must follow the pivoting socket')
            axis=hinge.matrix(angle)[:3,:3]@axis
        if joint.pin=='side_rod':
            # Both elbow pins enter horizontally. The cylinder is canted,
            # so use its actual horizontal stroke in the negative control.
            direction=sign*np.asarray(op.direction)
            if np.dot(direction,axis)<.998 or abs(direction@joint.world[:3,1])>1.e-7:
                raise ValueError((mode,path[1],'side rod skew'))
            axis=direction
        if not np.allclose(sign*np.asarray(op.direction),axis):
            raise ValueError((mode,path[1],'axial release is inconsistent'))
        yield test(joint.pin,path[1],'split_pin',joint.female,joint.male,(a,b),
                   (a,prepared(joint.male,path[-1],b)),direction,
                   offsets=[v for v in small if v<=max(path[5])])
    if mode in ('Frame','Combined'):
        from placements import MECHANISMS
        law=MECHANISMS['sensor_slide']
        name='sensor rise'
        _,_,_,_,_,offsets,lift=paths[name]
        stop=law[mode]['stop']
        raised=lift(mesh('Frame_13'),max(offsets))
        pair=(raised,mesh(stop))
        # At the upper limit compare further upward travel with a return
        # of the same distance along the slot. Do not exceed it in the guide.
        yield test('sensor travel limit',name,'lift_stop','Frame_13',stop,
                   pair,pair,lift.direction,[law['overtravel']],missing='beyond upper stop')
        for socket in bearings(mode):
            a,b=mesh(socket.female),mesh(socket.male)
            yield test(socket.pin,'ball coupling '+socket.female,'ball_socket',socket.female,
                       socket.male,(a,b),(a,squeezed(b,socket)),(0.,0.,-1.))
    def key(name,part,fixed,reverse=None):
        op=paths[name][-1]
        if reverse:
            joint,angle=reverse,90.
            start=lambda t:joint(mesh(part),angle*(1.-t))
        else:
            joint,angle=op.initial
            start=lambda t:joint(mesh(part),angle*t)
        b=mesh(fixed)
        for fraction in (0.,.5):
            yield test(name,name,'flat_key',part,fixed,(start(fraction),b),(start(1.),b),
                       op.direction,missing='closed' if not fraction else 'half open')
    if mode in ('Frame','Combined'):
        for s,side in SIDES:
            yield from key('heel slot '+side,'Frame_21_Foot_'+side,'Frame_21_'+side)
    if mode in ('Armor','Combined'):
        yield from key('lift folded ram','Armor_11_Ram','Armor_11')
        yield from key('jaw clip','Armor_18','Armor_26')
        yield from key('rear pivot','Armor_01_D','Armor_01_Frame')
        for s,side in SIDES:
            yield from key('link pivot '+side,'Armor_01_Arm_'+side,'Armor_01_Frame')
        for carrier in ('Armor_02_A','Armor_02_A_R'):
            yield from key('lift crown','Armor_02_B',carrier)
    if mode in ('Cockpit','Combined'):
        a,b=mesh('Cockpit_02_H'),mesh('Cockpit_02_A')
        release=paths['pilot lift'][-1]
        yield test('seat back','pilot lift','seat_tab','Cockpit_02_H','Cockpit_02_A',
                   (a,b),(release(a,0.),b),release.direction,[.175],missing='pilot upright')
    if mode=='Cockpit':
        from retainers import DESIGN
        retract=DESIGN['belly_lock']['retract']
        for s,side in SIDES:
            name='intake '+side
            inlet='Cockpit_16' if s>0 else 'Cockpit_15'
            plate='Cockpit_17'
            a,b=mesh(plate),mesh(inlet)
            op=paths[name][-1]
            if retract>max(paths[name][5]) or 'Cockpit_17' not in paths['belly plate'][3]:
                raise ValueError('Invalid C09 clearance')
            yield test('belly '+side,name,'transverse_pin',plate,inlet,(a,b),(a,op(b,retract)),
                       paths['belly plate'][-1].direction,[.012,.024,.048,.092],
                       missing='intake installed')
            wall='Cockpit_02_'+('D' if s>0 else 'C')
            yield from key('canopy lift','Cockpit_02_E',wall)
            yield from key('fit leaf '+side,'Cockpit_17_Door_'+side,'Cockpit_17')
            nose='Cockpit_22_'+side
            a,b=mesh(wall),mesh(nose)
            release=paths['clear hooks'][-1]
            yield test('nose hook '+side,'clear hooks','L_hook',wall,nose,(a,b),
                       (prepared(wall,release,a),b),release.direction,missing='not lifted')
    if mode=='Combined':
        yield from key('chest hinge forward','Cockpit_17','Armor_28')
        for s,side in SIDES:
            yield from key('hinge leaf '+side,'Cockpit_17_Door_'+side,'Cockpit_17')
            yield from key('fit flap '+side,'Cockpit_04' if s>0 else 'Cockpit_03','Armor_28')
            arm='Frame_03_C' if s>0 else 'Frame_03_B'
            a,b=mesh('Armor_11_Ram'),mesh(arm)
            motion=paths['trunk pin'][-1]
            keys,op,amount=next(item for item in motion.fixtures if arm in item[0])
            yield test('trunnion '+side,'trunk pin','cross_pin','Armor_11_Ram',arm,(a,b),
                       (a,op(b,amount)),motion.direction,[.085,.11,.15,.21,.28,.34,.043],
                       missing='arms at rest')
            for label in ('seat -Y','installed seat -Y door open'):
                j=CARRIAGE
                wall=j.mates[1 if s>0 else 0]
                a,b=mesh(j.male),mesh(wall)
                yield test('seat '+side,label,'rail_detent',j.male,wall,(a,b),
                           (squeezed(a,j),b),(0.,-1.,0.),[.064,.14,.2,.26,.31])
                # Check hard end stops after a detent has already been released.
                released=squeezed(a,j)
                for start,sign in ((0.,-1.),(j.stroke,1.)):
                    home=released.translate((0.,-start,0.))
                    yield test('seat stop '+side,label,'stop',j.male,wall,(home,b),(home,b),
                               (0.,-sign,0.),[.009],missing='overtravel' if sign>0 else 'undertravel')


def flex_cases(entries):
    """Share the exact same single- and twin-latch cases between the two checks."""
    from assembly_review import Compression
    tasks=[]
    for step,name,_,moving,fixed,offsets,op in entries:
        if isinstance(op,Compression):
            tasks.append((step,name,op.catch.male,(op.catch,),offsets))
        elif len(releases(op))>1:
            items=releases(op)
            for male in sorted({j.male for j in items}):
                group=tuple(j for j in items if j.male==male)
                tasks.append((step,name,male,group,[i/16 for i in range(17)]))
    return tasks


def flexures(mode,entries,mesh):
    """Probe self-intersection of the deformed meshes and same-mesh twin locks."""
    for step,name,key,items,ratios in flex_cases(entries):
        xyz,tri,_=arrays(mesh(key))
        targets=[mesh(j.female) for j in items]
        if items[0]==CARRIAGE:
            targets=[mesh(part) for part in CARRIAGE.mates]
        for fraction in ratios:
            points=xyz.copy()
            for j in items:
                r,o=j.world[:3,:3],j.world[:3,3]
                local=(points-o)@r
                points+=(j.shape.deflect(local,fraction)-local)@r.T
            v=points[tri]
            area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)
            body=solid(points,tri)
            displacement=np.linalg.norm(points-xyz,axis=1)
            gap=min(body.min_gap(t,.003) for t in targets)
            if (not np.isfinite(points).all() or area.min()<1.e-14 or
                    (fraction>0 and displacement.max()<1.e-10) or
                    body.num_tri()!=len(tri) or body.volume()<=0 or
                    len(body.decompose())!=1 or len(self_hits(points,tri)) or
                    gap<=RESERVE):
                raise ValueError(f'Invalid flexure {mode} {name} {key} at {fraction}')
            yield dict(mode=mode,step=step,path=name,part=key,fraction=fraction,
                       moved_vertices=int((displacement>0.).sum()),
                       max_shift_BU=format(displacement.max(),'.10g'),
                       volume_BU3=format(body.volume(),'.10g'),components=1,
                       self_intersections=0,minimum_gap_BU_capped=format(gap,'.10g'))


def verify(mode,steps,travel):
    data=checked_scan(mode)
    groups,_=assemble(mode,[s for s in steps if s['mode']==mode],data)
    entries=list(routes(mode,groups))
    evidence={(r['step'],r['path']):r for r in travel if r['mode']==mode}
    if len(evidence)!=len(entries):
        raise ValueError(mode+' travel coverage has changed')
    for step,name,unit,moving,fixed,offsets,motion in entries:
        record=evidence[step,name]
        required=dict(covered='True',unit=unit,moving=' '.join(sorted(moving)),
                      fixed=' '.join(sorted(fixed)),maximum=format(max(offsets),'.12g'),
                      brace=brace_spec(motion),fixtures=fixture_spec(motion),**parameters(motion))
        if any(record[k]!=v for k,v in required.items()) or int(record['intervals'])<1:
            raise ValueError('Please regenerate Travel.csv for '+mode+' '+name)
    @lru_cache(None)
    def mesh(key):
        with np.load(CACHE / mode / (key+'.npz')) as z:
            return solid(z['xyz'],z['triangles'])
    if mode=='Combined':
        from solid_check import PROXIMITY
        _,_,_,free,_,distances,slide=next(r for r in entries if r[1]=='close left frame')
        if free!={'Armor_30','Armor_33'} or not free<groups['M20']:
            raise ValueError('Unexpected M20 rail')
        for i in free:
            part=slide(mesh(i),max(distances))
            for j in groups['M20']-free:
                if part.min_gap(mesh(j),2*PROXIMITY)<=PROXIMITY or not (part^mesh(j)).is_empty():
                    raise ValueError('M20 free rail still touching the half frame')
    locks=list(checks(mode,entries,mesh))
    samples=list(flexures(mode,entries,mesh))
    mesh.cache_clear()
    return locks,samples


def main():
    locks=[]
    samples=[]
    steps=read('Steps')
    travel=read('Travel')
    for mode in MODEL['modes']:
        rows,poses=verify(mode,steps,travel)
        print(mode,len(rows),'negative controls and',len(poses),'flexure samples',flush=True)
        locks.extend(rows)
        samples.extend(poses)
    if not all(math.isfinite(float(r['overlap_if_forced_BU3'])) for r in locks):
        raise ArithmeticError('Non-finite negative control')
    write_table('Retention.csv',locks)
    write_table('Flexures.csv',samples)
    print('Verified',len(locks),'counterfactuals and',len(samples),'deformed poses')


if __name__=='__main__':
    main()
