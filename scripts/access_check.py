"""Prove that the groups meeting between shots can reach that setup.

A clear end pose alone is insufficient. A part can be inside a slot with no
way through the surrounding wall. At each change of fixture, keep stock on
the bench until its next use. Separate each departing group and approach with
each arriving one, with the rest of the fixture still present. Either find a
separating plane or check a straight sweep through to complete separation.

The split order is the withdrawal order. For staging, follow the rows in
reverse and negate their vectors. Free transport *between* the work surfaces,
finger access, material strains and forces are outside this geometric test.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import numpy as np

from guide_ranges import interval_check
from handoffs import snapshot, unpack, EYE, EPS
from installation import ids
from motion_check import CACHE, RESERVE, gap_box
from solid_mesh import solid

# The manuals start with four groups already fitted. Test their assembly
# separately from loose pieces, including the removable flight sight.
PACKETS = {
    'shell': ids('A01_Arm_L A01_Arm_R A01_C A01_D A01_Frame A01_L A01_R'),
    'crown': ids('A02_A A02_A_R A02_B A02_C'),
    'base': ids('F03_A F03_B F03_C F03_Link_L F03_Link_R F03_Neck'),
    'seat': ids('C02_A C02_H C02_B C02_C C02_D C02_E C02_F C02_G')
}
# Each F07/F08 side arrives at the head with its surround already on.
# An independent axial insertion proof is required for *each* incoming pair.
SURROUNDS = {'Frame_07':-1.,'Frame_08':1.}
AXES = np.vstack((np.eye(3),-np.eye(3)))
FREE = .05  # Extra space past the separating plane, in drawing units.


def fixtures(steps):
    for step in steps:
        for i,shot in enumerate(step['actions'],1):
            yield step['id']+'.'+str(i),snapshot(shot,'start'),snapshot(shot,'stop'),shot
        end={k:unpack(step['pose'][k]) if k in step['pose'] else EYE for k in step['done']}
        yield step['id']+'.end',end,end,None


def rigid_sets(keys,previous,current):
    groups=[]
    transforms=[]
    for key in sorted(keys):
        change=current[key]@np.linalg.inv(previous[key])
        for group,ref in zip(groups,transforms):
            if np.linalg.norm(change-ref)<EPS:
                group.add(key)
                break
        else:
            transforms.append(change)
            groups.append({key})
    return groups


def changes(shots,packets):
    """Partition each former work surface by the next rigid changes of pose."""
    tables={}
    seen=set()
    for view,start,end,_ in shots:
        origin={k:table for table,layout in tables.items() for k in layout}
        if seen!=set(origin):
            raise ValueError(('Missing stock',view))
        uses=defaultdict(set)
        for key in sorted(start):
            uses[origin.get(key)].add(key)
        incoming=[]
        for source,keys in uses.items():
            if source is None:
                for members in packets:
                    if members & keys:
                        if not members<=keys:
                            raise ValueError(('Incomplete packed group',view,members-keys))
                        incoming.append(members)
                        keys=keys-members
                incoming.extend([{k} for k in sorted(keys)])
                continue
            previous=tables.pop(source)
            rest=previous.keys()-keys
            group=rigid_sets(keys,previous,start)
            incoming.extend(group)
            if rest:
                tables[source]={k:previous[k] for k in rest}
                group.append(rest)
            if len(group)>1:
                yield 'depart',source,view,previous,group
        if len(incoming)>1:
            yield 'stage',view,view,start,incoming
        if set(start)!=set(end):
            raise ValueError(('Part appeared in mid-motion',view))
        tables[view]=end
        seen.update(end)


@lru_cache(maxsize=170)
def body(mode,key):
    folder='Cockpit' if key=='Cockpit_02_E' else mode
    with np.load(CACHE/folder/(key+'.npz')) as data:
        return solid(data['xyz'],data['triangles'])


def clearance(boxes,moving,fixed):
    a=np.array([boxes[k] for k in moving])
    b=np.array([boxes[k] for k in fixed])
    pos=a[:,:3].min(axis=0)-b[:,3:].max(axis=0)
    neg=b[:,:3].min(axis=0)-a[:,3:].max(axis=0)
    gaps=np.concatenate([pos,neg])
    i=np.argmax(gaps)
    return float(gaps[i]),AXES[i]


def outside(boxes,moving,fixed,d):
    low=min(np.where(d>=0,boxes[k][:3],boxes[k][3:])@d for k in moving)
    high=max(np.where(d>=0,boxes[k][3:],boxes[k][:3])@d for k in fixed)
    return max(float(high-low)+FREE,0.)


def proof(label,items,boxes,moving,fixed,d):
    length=outside(boxes,moving,fixed,d)
    shift=d*length
    sweeps={k:np.r_[np.array(boxes[k][:3])+np.minimum(0,shift),
                    np.array(boxes[k][3:])+np.maximum(0,shift)] for k in moving}
    pairs={(u,v) for u in moving for v in fixed if gap_box(sweeps[u],boxes[v])<=2*RESERVE}
    if not pairs:
        return length,0,Counter()
    curves={k:(length,lambda t,k=k:items[k].translate(shift*t)) for k in moving}
    curves.update({k:(0.,lambda t,k=k:items[k]) for k in fixed})
    # Both endpoints are known. The one on screen is checked by guide_check,
    # the far end has a separating plane. Bound the entire segment between.
    return length,len(pairs),interval_check(label,curves,pairs)


def direction(view,side,shot,moving,fixed,boxes,prep):
    # A second, perpendicular move is necessary for two types of part.
    # Keep these vectors consistent with both languages of the instructions.
    if not prep and view in ('M26.3','A03.3'):
        if side!='stage' or moving!=ids('A19 A20 A21'):
            raise ValueError(('Check cheek approach',view))
        return AXES[5]
    if moving==ids('C02_F'):
        return AXES[4]
    if shot:
        for run in shot['runs']:
            if 'center' in run:
                continue
            keys=set(run['moving'])
            if keys & moving and keys & fixed:
                continue
            sign=(1 if keys & moving else -1)*(1 if side=='stage' else -1)
            v=np.array(run['axis'])*np.sign(run['start']-run['stop'])*sign
            return v/np.linalg.norm(v)
    return min(AXES,key=lambda d:outside(boxes,moving,fixed,d))


def release(label,items,boxes,moving,fixed,first,shots):
    """Prove a withdrawal for one loose piece surrounded by other loose pieces.

    The manuals prescribe no initial layout for post-print preparation. Here
    try the departure axis of its own insertion, then the six axial routes.
    Never substitute a different direction for a prescribed manual stroke.
    """
    def candidates():
        yield first
        if not shots:
            return
        for shot in shots:
            for run in shot['runs']:
                if 'center' not in run and moving.intersection(run['moving']):
                    axis=np.array(run['axis'])*np.sign(run['start']-run['stop'])
                    yield axis/np.linalg.norm(axis)
        yield from sorted(AXES,key=lambda d:outside(boxes,moving,fixed,d))
    attempted=set()
    blocked=[]
    for d in candidates():
        if not np.isfinite(d).all() or abs(np.linalg.norm(d)-1.)>1.e-9:
            raise ValueError(('Invalid withdrawal vector',label))
        key=tuple(d.round(10))
        if key in attempted:
            continue
        attempted.add(key)
        try:
            return d,proof(label,items,boxes,moving,fixed,d)
        except ValueError as err:
            details=err.args[0]
            if not isinstance(details,tuple) or details[0]!=label:
                raise
            blocked.append((key,details))
    raise ValueError(('No clear approach',label,moving,blocked))


def fit_surrounds(mode, shots):
    """Isolate a half BEFORE bringing the assembled pair up to the face."""
    for index,(frame,sign) in enumerate(SURROUNDS.items(),1):
        rim=frame+'_Rim'
        view,posed=next((name,s) for name,s,_,_ in shots if frame in s)
        if rim not in posed or not np.allclose(posed[rim],posed[frame],atol=2.e-8,rtol=0.):
            raise ValueError((view,'surround must arrive seated',frame))
        items={k:body(mode,k) for k in (frame,rim)}
        if not (items[frame]^items[rim]).is_empty():
            raise ValueError('surround crosses frame at rest')
        boxes={k:obj.bounding_box() for k,obj in items.items()}
        d=np.array([sign,0.,0.])
        gap,_=clearance(boxes,{rim},{frame})
        length,pairs,stats=proof(mode+' '+rim,items,boxes,{rim},{frame},d)
        yield dict(mode=mode,chapter='surround',change=index,side='stage',view=view,
                   next_use=view,withdrawal=1,groups=2,moving=rim,fixed=frame,
                   outward=' '.join(format(t,'.12g') for t in d),
                   offset_BU=format(length,'.12g'),axis_gap_BU=format(gap,'.12g'),
                   close_pairs=pairs,intervals=stats['intervals'],queries=stats['queries'],reserve_BU=RESERVE)


def check(mode,steps,*,prep=False):
    packets=[] if prep else [
        group-ids('C02_F') if mode=='Combined' else group for group in PACKETS.values()]
    shots=list(fixtures(steps))
    actions={k:a for k,_,_,a in shots}
    rows=[]
    if not prep and mode in ('Frame','Combined'):
        packets.extend({k,k+'_Rim'} for k in SURROUNDS)
        rows.extend(fit_surrounds(mode,shots))
    for change,(side,view,at,poses,groups) in enumerate(changes(shots,packets),1):
        items={k:body(mode,k).transform(t[:3]) if not np.array_equal(t,EYE)
               else body(mode,k) for k,t in poses.items()}
        boxes={k:obj.bounding_box() for k,obj in items.items()}
        all_parts=set(poses)
        total=len(groups)-1
        for rank in range(1,total+1):
            def order(keys):
                return clearance(boxes,keys,all_parts-keys)[0],-len(keys),sorted(keys)
            moving=max(groups,key=order)
            fixed=all_parts-moving
            gap,axis=clearance(boxes,moving,fixed)
            if not prep and view in ('C07.1','C08.1') and (gap<FREE or side!='stage'):
                raise ValueError(('Duct yoke still in the slot at the first frame',view,gap))
            d=axis if gap>2*RESERVE else direction(view,side,actions[view],moving,fixed,boxes,prep)
            label=' '.join((mode,side,view,at))
            possible=steps[0]['actions'] if prep and gap<=2*RESERVE else None
            d,(length,pairs,stats)=release(label,items,boxes,moving,fixed,d,possible)
            rows.append(dict(mode=mode,chapter=steps[0]['id'] if prep else 'manual',
                             change=change,side=side,view=view,next_use=at,withdrawal=rank,
                             groups=total+1,moving=' '.join(sorted(moving)),fixed=' '.join(sorted(fixed)),
                             outward=' '.join(format(t,'.12g') for t in d),
                             offset_BU=format(length,'.12g'),axis_gap_BU=format(gap,'.12g'),
                             close_pairs=pairs,intervals=stats['intervals'],queries=stats['queries'],
                             reserve_BU=RESERVE))
            groups.remove(moving)
            all_parts-=moving
    return rows
