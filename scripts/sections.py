"""True cross-sections for the interactive inspection of a joint.

The two contours come from the checked Blender triangles in the same datum.
Follow the latch ramp as the bodies separate, or turn the keyed pin to its
release angle before sliding it out.
A separate blocked pose is a counterexample, never an assembly instruction.
"""
import argparse
import json
import math
from functools import lru_cache
from dataclasses import dataclass, replace

from installation import OUT, ROOT, read_table, transform, EYE, axis_data
from assembly_review import assemble, routes, releases, Compression, Joint, Hinge, Slide
from carriage import Carriage
from saddle import Cup
from snap_motion import ramp, ratio
from motion_check import CACHE, checked_scan
from dimensions import resolve
import hashlib
from placements import MODEL, SIDES, translate
from retainers import squeezed
from solid_mesh import np, solid
from manifold3d import CrossSection


def view(origin, u, v):
    """Rigid world-to-section transform with X along the stroke or the pin."""
    frame=EYE.copy()
    frame[:3,:3]=np.array([u,v,np.cross(u,v)])
    if not np.allclose(frame[:3,:3] @ frame[:3,:3].T, np.eye(3)):
        raise ValueError('Non-orthogonal section')
    return frame @ translate(*-np.array(origin))


@dataclass
class CrossCut:
    mode: str
    paths: list
    family: str
    keys: tuple
    moving: str
    width: float
    plane: np.ndarray
    sweep: float
    initial: float
    travel: float
    transition: object
    approach: object
    cycle: tuple = ()

    def positions(self):
        if self.family=='sensorStop':
            return [(0.,i*self.travel/40) for i in range(41)]
        if not self.cycle:
            return [(min(i/16,1.),max(0,i-16)*self.travel/24) for i in range(41)]
        # Slow down at the edges of the bead. Show the height of the lip
        # entering and leaving the throat, even for a very long shank.
        peak=max(q for t,q in self.cycle)
        first,last=[f(t for t,q in self.cycle if q==peak) for f in (min,max)]
        free=self.cycle[-1][0]
        if self.travel < free:
            raise ValueError('Section stroke too short '+self.paths[0])
        n=(0,10,22,34,40)
        distances=(0.,first,last,free,self.travel)
        t=np.interp(np.arange(41),n,distances)
        return [(float(ratio(self.cycle,x)),float(x)) for x in t]

    def image(self,mesh):
        left,right=self.keys
        shape=CrossSection.square((self.width,self.width*.52),True)
        @lru_cache(None)
        def section(key,amount,position):
            part=mesh(key)
            if (amount or self.initial) and key==self.keys[0]:
                part=self.transition(part,amount)
            if position and key==self.moving:
                part=self.approach(part,position)
            return part.transform(self.plane[:3]).slice() ^ shape

        def state(q,t):
            return (section(left,q,t),section(right,q,t))

        def path(cross):
            # Quantize for the offline vector illustration only. Numerical
            # checks above use the unsimplified full-resolution section.
            parts=[]
            for contour in cross.simplify(self.width*.000031).to_polygons():
                px=np.rint(contour*np.array([10000,-10000])/self.width).astype(int)
                parts.append('M'+'L'.join(str(x)+','+str(y) for x,y in px)+'Z')
            return ''.join(parts)

        paths=[]
        lookup={}
        def encode(a):
            d=path(a)
            if d not in lookup:
                lookup[d]=len(paths)
                paths.append(d)
            return lookup[d]

        frames=[]
        values=self.positions()
        for i,(q,t) in enumerate(values):
            a,b=state(q,t)
            if (i==0 and min(a.area(),b.area())<self.width**2*1.e-4
                    or (a^b).area()>1.e-9):
                raise ValueError((self.mode,self.paths[0],self.keys,i,a.area(),b.area(),(a^b).area()))
            frames.append([encode(a),encode(b)])
        # Choose a position close enough to the shoulder to show the actual
        # undercut. Compare the very same displacement after the release.
        blocks=[]
        for i,(q,t) in enumerate(values):
            if t==0. or q==0.:
                continue
            a,b=state(0.,t)
            cross=a^b
            blocks.append((cross.area(),i,a,b,cross))
        if self.family=='sensorStop':
            # This is a rigid stop. The negative control carries the sensor
            # past the end of its path, not through a supposed elastic latch.
            a,b=state(0.,self.travel+self.sweep)
            blocks.append(((a^b).area(),40,a,b,a^b))
        area,i,a,b,cross=max(blocks,key=lambda entry:entry[0])
        if area<1.e-10:
            raise ValueError((self.mode,self.paths[0],self.keys,'no visible retaining feature'))
        blocked=dict(index=i,pose=[encode(a),encode(b),encode(cross)])
        return dict(keys=self.keys,family=self.family,width=round(self.width,8),
                    paths=self.paths,moving=self.moving,initial=self.initial,
                    sweep=self.sweep,travel=self.travel,
                    frames=frames,values=values,blocked=blocked,contours=paths)


def compliant(mode,entries):
    for entry in entries.values():
        op=entry[-1]
        if not isinstance(op,Compression):
            continue
        catch=op.catch
        a,b=catch.male,catch.female
        k=catch.shape
        labels=[e[1] for e in entries.values() if catch in releases(e[-1])]
        frame=catch.world
        selected=entries[labels[0]]
        moving=a if a in selected[3] else b
        approach=selected[-1]
        if isinstance(k,Cup):
            family='cup'
            width=4.85*k.radius
            origin=(-.12*k.radius,0.,0.)
            axis=translate(x=-origin[0]) @ view((0,0,0),(0,0,1),(0,1,0))
            travel=1.48*k.radius
        elif isinstance(k,Carriage):
            family='detent'
            width=1.16
            axis=translate(x=k.back+.066,y=-k.reach)
            travel=k.stroke
        else:
            family='pin'
            width=max(k.end*1.82,(k.radius+k.lip)*5.4)
            axis=translate(x=-.51*k.end) @ view((0,0,0),(0,0,1),(0,1,0))
            max_throw=max(.075,k.crest-catch.entry+k.lip*2)
            motion=selected[-1]
            if isinstance(motion,Joint):
                # The nose latch swings with the lid. Use the actual arc,
                # not the axial approximation used for the straight pins.
                travel=math.degrees(max_throw/np.linalg.norm(
                    np.cross(frame[:3,3]-motion.center,motion.direction)))
                approach=motion
            else:
                travel=min(max_throw,max(selected[5]))
                if motion.initial:
                    # Both A01 members rotate together. View the pull in
                    # the stud frame to preserve the section plane.
                    approach=Slide(tuple(frame[:3,2]))
        cycle=ramp(catch)
        travel=min(max(selected[5]),max(travel,cycle[-1][0]*1.12))
        cut=CrossCut(mode,labels,family,(a,b),moving,width,axis@np.linalg.inv(frame),
                     k.press,0.,travel,lambda m,q,j=catch:squeezed(m,j,q),approach,cycle)
        yield cut
        if isinstance(k,Carriage):
            other=next(m for m in k.mates if m!=b)
            yield replace(cut,keys=(a,other),plane=translate(y=2*k.reach)@cut.plane)


def pivots(mode,entries):
    def cut(path,turn,part,fixed,radius,offset=0.,back=False):
        op=entries[path][-1]
        if back:
            joint=entries[turn][-1]
            angle=max(entries[turn][5])
        else:
            joint,angle=op.initial
        direction=np.array(axis_data(joint)['axis'])
        origin=np.array(joint.center)+offset*direction
        along=np.array(op.direction)
        width=radius*8
        plane=translate(x=-.47*radius) @ view(origin,along,np.cross(direction,along))
        labels=[path,turn]
        if 'installed '+turn in entries:
            labels.append('installed '+turn)
        if mode=='Cockpit' and part=='Cockpit_02_E':
            labels+=['test cover','close canopy','canopy -RX','installed canopy -RX','unclip for transfer']
        if path.startswith('fit leaf '):
            labels.append('index leaf '+path[-1])
        if path.startswith('fit flap '):
            labels+=['access flap '+path[-1]]
        return CrossCut(mode,labels,'key',(part,fixed),part,width,plane,
                        angle,90. if back else 0.,min(2.45*radius,max(entries[path][5])),
                        lambda m,q:joint(m,angle*(1.-q if back else q)),
                        lambda m,t:m.translate(tuple(along*t)))
    if mode in ('Armor','Combined'):
        yield cut('lift folded ram','fold ram','Armor_11_Ram','Armor_11',.083,.27)
        yield cut('lift crown','crown hinge','Armor_02_B','Armor_02_A',.086,-.33)
        yield cut('lift crown','crown hinge','Armor_02_B','Armor_02_A_R',.086,.33)
        yield cut('jaw clip','chin hinge','Armor_18','Armor_26',.054,.16)
        from nape_register import SHAFT_RADIUS, SECTION_X
        yield cut('rear pivot','rear panel','Armor_01_D','Armor_01_Frame',SHAFT_RADIUS,-SECTION_X)
        from helmet_links import R
        for s,side in SIDES:
            yield cut('link pivot '+side,'side swing '+side,
                      'Armor_01_Arm_'+side,'Armor_01_Frame',R)
    if mode in ('Frame','Combined'):
        for s,side in SIDES:
            yield cut('heel slot '+side,'heel tilt '+side,
                      'Frame_21_Foot_'+side,'Frame_21_'+side,.052,.129)
    if mode=='Cockpit':
        yield cut('canopy lift','uncover sight','Cockpit_02_E','Cockpit_02_D',.051,-.685)
        yield cut('canopy lift','uncover sight','Cockpit_02_E','Cockpit_02_C',.051,.685)
        for s,side in SIDES:
            yield cut('fit leaf '+side,'access door '+side,
                      'Cockpit_17_Door_'+side,'Cockpit_17',.02,.198)
    if mode=='Combined':
        yield cut('chest hinge forward','door -RX','Cockpit_17','Armor_28',.069,.239)
        for s,side in SIDES:
            yield cut('fit flap '+side,'swing flap '+side,
                      'Cockpit_04' if s>0 else 'Cockpit_03','Armor_28',.059)
            yield cut('hinge leaf '+side,'shut leaf '+side,
                      'Cockpit_17_Door_'+side,'Cockpit_17',.02,.198)


def interlocks(mode, entries):
    """Rigid captures. The gate must move clear before the second withdrawal."""
    if mode in ('Frame','Combined'):
        from placements import MECHANISMS, head, point
        spec=MECHANISMS['sensor_slide']
        q=spec[mode]
        base=head(mode)
        origin=point(base,(.19,q['plane_y'],q['plane_z']))
        labels=['sensor rise']+(['installed sensor rise'] if mode=='Combined' else [])
        yield CrossCut(mode,labels,'sensorStop',
                       ('Frame_13',q['stop']),'Frame_13',1.09,
                       view(origin,base[:3,0],base[:3,2]),spec['overtravel'],0.,q['lift'],
                       lambda b,t:b,entries['sensor rise'][-1])
    if mode in ('Cockpit','Combined'):
        from placements import MECHANISMS, cockpit, point
        spec=MECHANISMS['removable_pilot']
        seat=EYE if mode=='Cockpit' else cockpit(mode)['Cockpit_02_A']
        key=np.add(spec['seat_origin'],spec['key_center_in_seat'])
        origin=point(seat,key)-np.array([0.,spec['key_size'][1]*.39,0.])
        joint,angle=entries['pilot lift'][-1].initial
        yield CrossCut(mode,['pilot lift','pilot tilt'],'seatTab',
                       ('Cockpit_02_H','Cockpit_02_A'),'Cockpit_02_H',1.16,
                       view(origin,(0,1,0),(0,0,1)),angle,0.,.38,
                       lambda b,q,t=joint,d=angle:t(b,d*q),Slide((0.,0.,1.)))
    if mode=='Combined':
        # The post can only pass when the two opposed arms have been pulled
        # apart. Use the real axial distance and slope from the checked path.
        withdraw=entries['trunk pin'][-1]
        for s,side in SIDES:
            arm='Frame_03_C' if s>0 else 'Frame_03_B'
            _,slide,spread=next(v for v in withdraw.fixtures if arm in v[0])
            plane=view((s*.473,.871,3.349),slide.direction,-np.asarray(withdraw.direction))
            yield CrossCut(mode,['trunk pin','spread '+side],'gate',
                           (arm,'Armor_11_Ram'),'Armor_11_Ram',1.06,plane,
                           spread,0.,.29,lambda b,q,t=slide,d=spread:t(b,q*d),withdraw)
    if mode=='Cockpit':
        # C09/C06. The lower lug captures the plate. The separate spring
        # above it follows the same travel-dependent law as the live shot.
        from retainers import DESIGN
        q=DESIGN['belly_lock']
        drop=entries['belly plate'][-1]
        for sign,side in SIDES:
            name='intake '+side
            slide=entries[name][-1]
            joint,=releases(slide)
            distance=q['retract']
            envelope=ramp(joint)
            if distance<envelope[-1][0]:
                raise ValueError('Plate released before the inlet pin clears')
            def pull(m,u,op=slide,j=joint,points=envelope,length=distance):
                d=u*length
                return op(squeezed(m,j,ratio(points,d)),d)
            plane=view((sign*q['mouth_x'],q['y'],q['z']),slide.direction,(0,0,1))
            yield CrossCut(mode,[name],'belly',(joint.male,'Cockpit_17'),'Cockpit_17',
                           .924,plane,distance,0.,.143,pull,drop)
        # Follow C03 in reverse. The vertical lift flexes the small locking
        # pin. The two successive rolls release the hook before withdrawal.
        lift=entries['lift hooks'][-1]
        height=max(entries['lift hooks'][5])
        slide=entries['clear hooks'][-1]
        turns=[entries['seat hook '+side] for side in ('L','R')]
        angle=max(turns[0][5])
        if abs(angle-max(turns[1][5]))>1.e-10:
            raise ValueError('Expected matching rolls at C03')
        for s,side in SIDES:
            wall='Cockpit_02_D' if s>0 else 'Cockpit_02_C'
            seat='Cockpit_22_'+side
            joint=next(j for j in releases(lift) if j.male==wall)
            def release(b,q,j=joint):
                offset=height*min(1.,2*q)
                load=ratio(ramp(j),offset)
                body=lift(squeezed(b,j,load) if load else b,offset)
                for i,turn in enumerate(turns):
                    a=angle*min(1.,max(0.,4*q-2-i))
                    if a:
                        body=turn[-1](body,a)
                return body
            plane=view((joint.world[0,3],-2.272,2.788),(0,1,0),(0,0,1))
            yield CrossCut(mode,['clear hooks','seat hook '+side],'hook',(wall,seat),wall,
                           1.06,plane,angle,height,.34,release,slide)


def make(mode,steps):
    doc=checked_scan(mode)
    groups,_=assemble(mode,[r for r in steps if r['mode']==mode],doc)
    entries={e[1]:e for e in routes(mode,groups)}
    @lru_cache(None)
    def mesh(key):
        with np.load(CACHE/mode/(key+'.npz')) as data:
            return solid(data['xyz'],data['triangles'])
    @lru_cache(None)
    def local_from_world(key):
        # Recover the exact reference frame from the checked local/world pairs.
        # A canopy hinge can then be shown while mounted on a different kit.
        with np.load(CACHE/mode/(key+'.npz')) as data:
            xyz=data['xyz']
            local=data['local_xyz']
        p=np.column_stack((local,np.ones(len(local))))
        transform,_,rank,_=np.linalg.lstsq(p,xyz,rcond=None)
        world=EYE.copy()
        world[:3]=transform.T
        rotation=world[:3,:3]
        if (rank!=4 or np.max(np.abs(p@transform-xyz))>1.e-7
                or not np.allclose(rotation.T@rotation,np.eye(3),atol=1.e-6)
                or np.linalg.det(rotation)<0.):
            raise ValueError('Local mesh frame differs for '+key)
        return np.linalg.inv(world)

    rows=[]
    for op in list(compliant(mode,entries))+list(pivots(mode,entries))+list(interlocks(mode,entries)):
        print(mode,op.paths[0],op.keys,flush=True)
        row=op.image(mesh)
        # Map section X, Y, normal and origin to each master. At playback
        # the stationary member defines the live cutting plane.
        drawing=np.linalg.inv(op.plane)
        row['local']={key:np.round((local_from_world(key)@drawing)[:3],11).ravel().tolist()
                      for key in op.keys}
        rows.append(row)
    mesh.cache_clear()
    local_from_world.cache_clear()
    return rows


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',action='store_true')
    args=parser.parse_args()
    inputs=['scripts/sections.py','scripts/snap_motion.py','configs/dimensions.json','configs/mechanisms.json',
            'manifests/assets.json','scripts/assembly_review.py','scripts/insertions.py',
            'scripts/actuators.py','scripts/head_display.py','scripts/hinges.py','scripts/retainers.py','scripts/saddle.py','scripts/carriage.py',
            'scripts/helmet_links.py','scripts/cradle.py','scripts/placements.py','scripts/lift_off.py',
            'scripts/installation.py','scripts/dimensions.py','references/data/engineering/assembly/Steps.csv']
    if not args.draft:
        inputs+=['references/data/engineering/assembly/Travel.csv','references/data/engineering/assembly/Retention.csv']
    data=dict(inputs={name:hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
                      for name in inputs},draft=args.draft,mm_per_bu=resolve().mm_per_bu,
              modes={mode:make(mode,read_table('Steps')) for mode in MODEL['modes']})
    path=ROOT/'cache/Sections.json' if args.draft else OUT/'Sections.json'
    path.write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',
                    encoding='utf-8',newline='\n')
    print(sum(map(len,data['modes'].values())),'sections,',path.stat().st_size,'bytes')


if __name__=='__main__':
    main()
