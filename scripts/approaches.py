"""Extend local fitting operations to an unobstructed starting or ending pose.

Every extra stroke here has already passed access_check.check. Keep its
direction, distance, workbench and grouping. If that proof moved the larger
fixture instead of the part, translate the other group by the opposite vector.
This differs by a common translation, so all relative positions are preserved.
"""
from collections import Counter
import numpy as np

from handoffs import EYE, snapshot
from installation import show_pose


def labels(key,inward):
    """The extra straight leg, and optional shorter wording for the joint."""
    if key in ('A03.3','M26.3'):
        return (['从下方托起整副颊架','Lift the complete cheek yoke from below'],
                ['将颊架垂直向下移出','Lower the yoke clear of the helmet'],
                ['对准面柱后槽推入','Slide into the rear slot on the face post'],
                ['沿后槽抽开颊架','Slide the yoke out of the rear slot'])
    if key in ('C01.2','M07.4'):
        forward=(['从正面送到头盔上方','Bring the sight in from the front, above the helmet'],
                 ['向前取出瞄准镜','Withdraw the sight towards the front'],
                 ['向下装回头侧','Lower the sight beside the helmet'],
                 ['向上提起瞄准镜','Lift the sight clear of the helmet'])
        return forward if inward else (forward[1],forward[0],forward[3],forward[2])
    if key=='F01.2':
        return (['连同球座向上提离两臂','Lift the centre and socket clear of both arms'],
                ['把中座放回两臂之间','Lower the centre between the arms'],None,None)
    entry=['从外侧沿箭头移到对接位置','Follow the arrow to the start of the fit']
    exit_=['沿同一方向移到完全分离','Continue in the same direction until clear']
    return (entry,exit_,None,None) if inward else (exit_,entry,None,None)


def extend(rows,books):
    """Only add a leg where the two groups have overlapping XYZ bounds."""
    extensions={m:{} for m in books}
    sources={s['id']+'.'+str(i):a for book in books.values() for s in book['steps']
             for i,a in enumerate(s['actions'],1)}
    tests=Counter()
    for r in rows:
        if r['chapter']!='manual' or float(r['axis_gap_BU'])>=0:
            continue
        mode=r['mode']
        key=r['view']
        a=sources[key]
        if key in extensions[mode] or len(a['runs'])!=1:
            raise ValueError(('Multiple or ambiguous approach directions',key))
        run=a['runs'][0]
        active=set(run['moving'])
        fixed=set(a['shown'])-active
        direction=np.fromstring(r['outward'],sep=' ')
        length=float(r['offset_BU'])
        p,q=[set(r[k].split()) for k in ('moving','fixed')]
        if (p,q)==(fixed,active):
            direction=-direction
        elif (p,q)!=(active,fixed):
            raise ValueError(('Recheck approach groups',key))
        if not (np.isfinite(length) and length>0 and
                abs(np.linalg.norm(direction)-1.)<1.e-9 and r['withdrawal']==1):
            raise ValueError(('Invalid approach',key))
        inward=r['side']=='stage'
        if key not in ('A03.3','M26.3','C01.2','M07.4','F01.2'):
            outward=(run['start']-run['stop'])*(1 if inward else -1)
            axis=np.array(run['axis'],dtype=float)*np.sign(outward)
            axis/=np.linalg.norm(axis)
            if 'center' in run or not np.allclose(axis,direction,atol=1.e-9,rtol=0):
                raise ValueError(('Turn needs its own instructions',key))
            tests['straight']+=1
        else:
            tests['turn']+=1
        near=snapshot(a,'start' if inward else 'stop')
        first,second,local,back=labels(key,inward)
        leg=dict(label=first,reverse=second,shown=a['shown'],pose=show_pose(near),
                 view=a['view'],mates=[],runs=[dict(source=key.split('.')[0],path='clearance '+key,
                 moving=run['moving'],unit='BU',axis=direction.tolist(),
                 start=length if inward else 0.,stop=0. if inward else length)])
        if a.get('focus'):
            leg['focus']=a['focus']
        # Check actual serialized matrices at the seam and the end in space.
        far=snapshot(leg,'start' if inward else 'stop')
        join=snapshot(leg,'stop' if inward else 'start')
        for k,t in near.items():
            delta=EYE.copy()
            if k in active:
                delta[:3,3]=length*direction
            if (not np.allclose(t,join[k],rtol=0,atol=2.e-8)
                    or not np.allclose(delta@t,far[k],rtol=0,atol=2.e-8)):
                raise ValueError(('Discontinuous approach',key,k))
        item=dict(before=inward,leg=leg)
        if local:
            item.update(label=local,reverse=back)
        extensions[mode][key]=item
    print('Full approaches',tests,flush=True)
    return extensions
