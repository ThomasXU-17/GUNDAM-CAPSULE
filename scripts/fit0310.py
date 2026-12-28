# SPDX-License-Identifier: GPL-3.0-or-later
"""Bearing gauges and negative controls on the reopened v0.3.10 checkpoints."""
import argparse
from functools import lru_cache
import math

from helmet_retest import probe, save
from revision_checks import body, scan
from neck_check import chords
from placements import TRUSS, head, at, turn, point
from retainers import CATCHES, PINS, pose
from hinges import CHEEK, JAW, RAM
from solid_mesh import np
from optical_spine import optics


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def ray(b,p,axis=0):
    q=np.asarray(p,dtype=float)
    return (np.array(chords(b,q,np.eye(3)[axis]))+q[axis]).reshape((-1,2)).tolist()


@lru_cache(None)
def local(name,mode='Combined'):
    return body(name,mode).transform(np.linalg.inv(head(mode))[:3])


def shield():
    """A common line through two solids rules out axial shifts continuously."""
    neck='Frame_03_Neck'
    pin=next(h for h in CATCHES if h.step=='F03' and h.male.endswith('L'))
    tf=pose('Combined',neck)@np.linalg.inv(pose('Frame',neck))@pin.world
    a,p=-tf[:3,2],tf[:3,3]
    pivot=p+(.500-p[0])/a[0]*a
    skew=np.cross(a,np.eye(3)).T
    rotate=np.eye(4)
    rotate[:3,:3]+=-skew+skew@skew
    probe=pivot+np.array([0.,.09152,.35517])
    carrier=body('Frame_15')
    def central(b,origin):
        # Ignore other ribs on the same line, outside the test chord.
        pair,=[r for r in chords(b,origin,a) if r[0]<0<r[1]]
        return pair
    fixed=central(carrier,probe)
    result={}
    for key,r in [('world_X',turn(0,-np.pi/2)),('inclined_bore',rotate)]:
        target=body('Cockpit_06').transform(at(pivot,pivot,r)[:3])
        peg=central(target,pivot)
        movable=central(target,probe)
        throat=[(x-pivot[0])/a[0] for x in (.470,.535)]
        possible=[throat[0]-peg[1],throat[1]-peg[0]]
        forbidden=[fixed[0]-movable[1],fixed[1]-movable[0]]
        require(forbidden[0]<possible[0]<0<possible[1]<forbidden[1],(key,possible,forbidden))
        result[key]=dict(peg=peg,throat=throat,shell=movable,
                         possible_shift=possible,collision_interval=forbidden)
    # Second hypothesis. The split pin used in C07 might be mistaken
    # for the M15 locating land. Give it the entire bore, even ignoring
    # its small angular error and the different section of the throat.
    split=PINS['shield_L']
    mid=np.asarray(split.root)+np.asarray(split.axis)*split.end*.5
    src=point(pose('Combined',split.master),mid)
    target=body(split.master).transform(at(src,pivot,turn(0,-np.pi/2))[:3])
    q=np.array([.636,-.602,5.827])
    trials={}
    for label,u in [('world_X',np.eye(3)[0]),('bore',a)]:
        post=chords(body('Frame_17_Front_L'),q,u)
        guard=chords(target,q,u)
        # If no axial portion even reaches x=.470..535, the pin cannot
        # engage. Require only an overlap, not full insertion or capture.
        window=[(.470-.500-split.end*.5)/u[0],(.535-.500+split.end*.5)/u[0]]
        forbidden=[post[0][0]-guard[0][1],post[0][1]-guard[0][0]]
        require(len(post)==len(guard)==1 and forbidden[0]<window[0]<0<window[1]<forbidden[1],
                ('split pin',post,guard,window))
        trials[label]=dict(guard=guard[0],front_rod=post[0],possible_shift=window,
                           collision_interval=forbidden)
    return dict(axis=a.tolist(),pivot=pivot.tolist(),probe=probe.tolist(),saddle=fixed,cases=result,
                cockpit_split_pin=dict(midpoint=mid.tolist(),rest=src.tolist(),probe=q.tolist(),
                                       trials=trials))


def jaw():
    """The open red fork must allow the entire M26 face insertion stroke."""
    opened=local('Armor_18').transform(at(JAW,JAW,turn(0,np.pi/2))[:3])
    mask=local('Frame_14')
    rows=[]
    for x in (-.155,.155):
        lip=ray(opened,[x,JAW[1]+.0365,0],2)[-1]
        pin_relative=[z-JAW[2] for z in lip]
        solid,=ray(mask,[x,-1.20,0],2)
        limit=[solid[0]-pin_relative[1],solid[1]-pin_relative[0]]
        require(.15<limit[0]<.151 and limit[1]>1.32 and lip[1]<solid[0],('fork',x,lip,solid))
        rows.append(dict(x=x,opened_lip_Z=lip,lip_relative_to_pin=pin_relative,
                         face_Z=solid,excludes_pin_Z=limit,clear_Z=solid[0]-lip[1]))
    # Head axes, X=0.05 just beside the centre seam. Interrogate the front
    # occluder rather than counting holes on the isolated five-port post.
    occlusion={}
    for lifted in (False,True):
        heights={}
        for z in (2.315,1.937,1.554,1.075,.792):
            candidates=[]
            for r in scan('Armor')['parts']:
                if not r['installed']:continue
                k=r['id']
                part=local(k,'Armor')
                if lifted and k=='Armor_18':
                    part=part.transform(at(JAW,JAW,turn(0,np.pi/2))[:3])
                bb=part.bounding_box()
                if bb[0]<.05<bb[3] and bb[2]<z<bb[5]:
                    for lo,_ in ray(part,(.05,0,z),1):
                        candidates.append((lo,k))
            heights[str(z)]=sorted(candidates)[:2]
        occlusion['open' if lifted else 'shut']=heights
    return dict(pin=JAW,face_slide_BU=1.52,excludes_pin_Y=[-2.7565,-1.2365],
                sections=rows,front_ray_Y_and_part=occlusion)


def sensor():
    """Counterfactual only. Move the front optic, not the rest of its housing."""
    nose,=[b for b in optics().decompose() if b.bounding_box()[4]<0.]
    millimetres=scan('Combined')['mm_per_bu']
    samples={}
    for shift in (0.,-.15,-.20):
        trial=nose.translate((shift,0,.36))
        hits={n:(trial^local(n)).volume()*millimetres**3
              for n in ('Armor_02_A_R','Armor_03')}
        require(all(v>5. for v in hits.values()) if shift else not any(hits.values()),hits)
        samples[str(shift)]=hits
    # Measure the stop overhang at each end of both guide rails. The broad
    # lower flange must stay underneath while the narrow stem passes.
    sections=[]
    for side,s in (('Frame_07',-1),('Frame_08',1)):
        for y in (-.308,.196):
            fixed=ray(local(side),(.3*s,y,2.562))
            shoe=ray(local('Frame_13'),(.3*s,y,1.912))
            lip=min(min(s*a,s*b) for a,b in fixed if s*(a+b)>0)
            reach=max(max(s*a,s*b) for a,b in shoe)
            require(.025<reach-lip<.030,(side,y,lip,reach))
            sections.append(dict(wall=side,y=y,lip_abs_X=lip,flange_abs_X=reach,
                                 engagement=reach-lip))
    return dict(trial_lift=.36,overlap_mm3_by_shift=samples,shoe_sections=sections)

def vents():
    """Rays through the front comb and the two separate fastener seats."""
    result={}
    for mode in ('Armor','Combined'):
        for k in ('Armor_01_L','Armor_01_R'):
            shell=local(k,mode)
            gaps=[.234+.321*(i+.5) for i in range(5)]
            teeth=[.226+.321*i for i in range(6)]
            require(not any(ray(shell,(0,-1.186,z)) for z in gaps),('closed notch',mode,k))
            widths=[]
            for z in teeth:
                (lo,hi),=ray(shell,(0,-1.186,z))
                widths.append(hi-lo)
            # The fifth tooth includes an inner rib near its root.
            # Compare projections farther forward, away from the rib.
            front=[max(abs(x) for pair in ray(shell,(0,-1.310,z)) for x in pair) for z in teeth]
            require(min(widths)>.17 and front[2]>max(front[:2]+front[3:])+.09,(mode,k,widths,front))
            seats=[]
            for x,y,z,slope in ((1.581,-.454,.565,.21),(1.606,-.346,1.566,.148)):
                def cut(dy):
                    section,=ray(shell,(0,y+dy,z))
                    return sorted(map(abs,section))
                low,high=cut(.05)
                rim=cut(.13)[1]
                head=cut(-.058)[1]
                require(abs(high-x-.05*slope)<.00001 and high-low>.08 and
                        head>high and rim>high+.08*slope+.018,(mode,k,low,high,rim,head))
                seats.append(dict(YZ=[y,z],head_abs_X=head,wall_at_Y_plus_050=[low,high],
                                  rim_abs_X=rim,remaining_wall=high-low))
            result[mode+' '+k]=dict(Y=-1.186,open_Z=gaps,tooth_Z=teeth,widths=widths,
                                        outer_abs_X_at_Y_minus_1310=front,seats=seats)
    return result


def entry_test():
    """M26.6. Close each cheek separately to test the approach from outside."""
    import json
    from assembly_review import Slide
    from guide_check import law, fixtures
    from installation import OUT
    chapter=json.loads((OUT/'Guide.json').read_bytes())['modes']['Combined']
    action=next(s for s in chapter['steps'] if s['id']=='M26')['actions'][5]
    run,=action['runs']
    key='Frame_14'
    require(run['moving']==[key] and run['start']==1.52 and run['stop']==0 and
            set(('Armor_19','Armor_20'))<=set(fixtures(action)) and key not in fixtures(action),
            'Recheck the M26 fixture and the face stroke')
    start=law(run)(body(key),run['start'])
    inward=Slide(tuple(-v for v in run['axis']))
    values=[i*run['start']/400 for i in range(401)]
    mm=scan('Combined')['mm_per_bu']
    results={}
    for name in ('Armor_19','Armor_20'):
        closed=body(name)
        hit=probe(key,start,inward,{name:closed},values,mm)
        require(hit.get('obstacle')==[name] and .24<hit['low']<hit['high']<.27,(name,hit))
        depths=[(inward(start,d)^closed).volume()*mm**3 for d in values]
        hit.update(samples=len(depths),overlapping=sum(v>1.e-9 for v in depths),
                   travel_at_peak=values[depths.index(max(depths))],peak_sample_mm3=max(depths))
        results[name]=hit
    return results


def cheeks():
    results={}
    for mode in ('Armor','Combined'):
        def part(k):
            return local(k,mode)
        chin=part('Armor_18')
        for sign,side,board in ((1,'L','Armor_20'),(-1,'R','Armor_19')):
            b=part(board)
            ext=b.bounding_box()
            h=ext[5]-ext[2]
            ratio=h/(chin.bounding_box()[5]-chin.bounding_box()[2])
            visor=part('Armor_17')
            gap=b.min_gap(visor,.055)
            bottom=ext[2]-chin.bounding_box()[2]
            require(1.2<ratio<1.4 and -.02<bottom<0. and .02<gap<.05,(board,ratio,gap,bottom))
            # A rigid rotation about the shared Z axis preserves the
            # journal radius and axial insertion. Track the two end gaps.
            ear=part('Armor_21')
            center=np.array([sign*CHEEK[0],*CHEEK[1:]])
            sweep={}
            for a in (0.,25.,45.,70.,90.):
                item=b.transform(at(center,center,turn(2,sign*math.radians(a)))[:3])
                sweep[str(a)]={k:item.min_gap(ob,limit) for k,ob,limit in (
                    ('Armor_17',visor,.4),('Armor_18',chin,.65),('Armor_21',ear,.003))}
                require(.0012<sweep[str(a)]['Armor_21']<.0016,('journal',a,sweep))
            results[mode+' '+side]=dict(z_bottom=ext[2],z_top=ext[5],height=h,
              height_ratio=ratio,lower_lip_delta=bottom,axis=center.tolist(),sample_gaps=sweep)
    return results


def aerial():
    result={}
    for mode in ('Frame','Combined'):
        m=pose(mode,'Frame_09')
        hub=body('Frame_09',mode).transform(np.linalg.inv(m)[:3])
        box=hub.bounding_box()
        ratio=(box[3]-box[0])/(box[5]-box[2])
        # Read in its local frame. Combined lifts and pitches this carrier
        # separately before inserting it in the head, unlike Frame.
        holes=[ray(hub,(x,0,1.91),1)[0][0] for x in np.arange(-3,4)*.032]
        require(1.1<ratio<=1.6 and all(abs(y-(-1.515 if i%2==0 else -1.554))<.00001
                  for i,y in enumerate(holes)),(mode,ratio,holes))
        result[mode]=dict(local_bounds=box,width_to_height=ratio,leading_Y=holes,
          wing_gap={k:body('Frame_09',mode).min_gap(body(k,mode),.01) for k in ('Frame_10','Frame_11')})
    return result


def intake():
    side=body('Cockpit_15','Cockpit')
    housing=body('Cockpit_20','Cockpit')
    flange=ray(side,(-2.32,0.,2.8),1)[0]
    neighbour=ray(housing,(-2.32,0.,2.8),1)[0]
    require(.0001<flange[0]-neighbour[1]<.002 and neighbour[0]<.400,
            ('intake',flange,neighbour))
    # At y=.5 and z=2.8 the carrier is in front of all four vanes
    # as seen along +X. The oblique views are checked on the plate.
    # V1_04560 shows the nose as well as the engine side. Test which
    # lip centres are actually visible without assuming a camera distance
    # or deriving a blade angle from a single perspective projection.
    installed={r['id']:body(r['id'],'Cockpit') for r in scan('Cockpit')['parts'] if r['installed']}
    views={}
    for z in (3.062,2.8242,2.632):
        centres=[]
        for i in range(4):
            x=-1.614-(i-1.5)*.306-.086*(z-2.789)
            y=ray(side,(x,0.,z),1)[0][0]
            centres.append(np.array([x,y,z]))
        probes={}
        for angle,height in ((0,0),(20,20),(35,20),(45,0),(45,20),(90,0)):
            az,el=np.deg2rad([angle,height])
            axis=np.array([-math.cos(az)*math.cos(el),-math.sin(az)*math.cos(el),math.sin(el)])
            blockers=[]
            for q in centres:
                distance,part=min((hit.distance*8,k) for k,obj in installed.items()
                                  for hit in obj.ray_cast(q+axis*7.95,q-axis*.05))
                require(distance<=7.950001,(z,distance,part))
                blockers.append(part if distance<7.949999 else None)
            if not angle:
                require(blockers==['Cockpit_20']*4,('check right rail',z,blockers))
            if angle>=45 or (angle==20 and z>=2.8):
                require(not any(blockers),('oblique',z,angle,blockers))
            probes[f'{angle}/{height}']=blockers
        views[str(z)]=dict(front_centres=np.asarray(centres).tolist(),
                           blockers_by_azimuth_from_right_and_elevation=probes)
    return dict(station_XZ=[-2.32,2.8],duct_Y=flange,carrier_Y=neighbour,views=views,
                carrier_X=ray(housing,(-2.32,.50,2.8)),duct_X=ray(side,(-2.32,.50,2.8)),
                gap={k:side.min_gap(body(k,'Cockpit'),.004)
                     for k in ('Cockpit_03','Cockpit_07','Cockpit_17','Cockpit_20','Cockpit_25','Cockpit_29')})


def supports():
    result={}
    upper=np.asarray(TRUSS['shoulder_yz'])
    foot=np.asarray(TRUSS['foot_yz'])
    socket=upper+(foot-upper)*(TRUSS['socket_t']/TRUSS['peg_t'])
    for mode in ('Armor','Combined'):
        def stock(k):
            return body(k,mode)
        ram=stock('Armor_11_Ram')
        pivot=point(pose(mode,'Armor_11_Ram'),RAM)
        pin,=ray(ram,pivot)
        require(max(abs(pin[0]+.326),abs(pin[1]-.326))<.00001,('ram',pin))
        data=dict(ram_pivot=pivot.tolist(),shaft_X=pin,ram_gap=ram.min_gap(stock('Armor_11'),.003))
        for sign,side,k in ((1,'L','Armor_25'),(-1,'R','Armor_24')):
            matrix=pose(mode,k)
            def station(yz):
                return point(matrix,[0.,*yz])
            lug=station(foot)
            ear=station(TRUSS['ear_yz'])
            g=stock(k)
            lower,=ray(g,station(socket))
            end,=ray(g,lug)
            require(abs(max(map(abs,lower))-.554)<1.e-5 and abs(min(map(abs,end))-.317)<1.e-5,
                    (mode,k,lower,end))
            targets={'Armor_07_'+side:.38,'Armor_08_'+side:.004,'Armor_11':.01,
                     'Armor_11_Ram':.05,'Armor_23':.43}
            anchor='Armor_05' if mode=='Armor' else 'Cockpit_22_'+side
            targets[anchor]=.01
            gaps={n:g.min_gap(stock(n),limit) for n,limit in targets.items()}
            require(gaps[anchor]<.002 and gaps['Armor_07_'+side]>.20 and gaps['Armor_08_'+side]<.002,
                    (mode,k,gaps))
            data[k]=dict(angle_X_deg=math.degrees(math.atan2(matrix[2,1],matrix[1,1])),
                          bore_YZ=ear[1:].tolist(),shoulder_YZ=station(upper)[1:].tolist(),
                          blind_YZ=station(socket)[1:].tolist(),web_X=lower,
                          pin_YZ=lug[1:].tolist(),end_X=end,anchor=anchor,gaps=gaps)
            if mode=='Combined':
                old=point(pose(mode,'Armor_23'),(0,*foot))
                transverse=ray(stock(anchor),old)
                require(transverse and .270<min(map(abs,transverse[0]))<.28,('old lug',side,transverse))
                data[k].update(original_bearing_YZ=old[1:].tolist(),occupied_X=transverse)
        result[mode]=data
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    out=dict(library=scan('Combined')['parts_sha256'],units='BU',mm_per_BU=scan('Combined')['mm_per_bu'])
    for name,func in [('Cockpit_06',shield),('Armor_01',vents),('Armor_26',jaw),('Frame_13',sensor),
                      ('Frame_09',aerial),('Cockpit_15',intake),('Armor_19',cheeks),('M26_closed',entry_test),
                      ('Armor_11_24',supports)]:
        out[name]=func()
        print('Checked',name,flush=True)
    # Fold numerical noise from the CSG kernel below one nanometre.
    def compact(x):
        if isinstance(x,(float,np.floating)):return round(float(x),10)
        if isinstance(x,dict):return {k:compact(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)):return [compact(v) for v in x]
        return x
    save('Gauges.json',compact(out),args.write)


if __name__=='__main__':
    main()
