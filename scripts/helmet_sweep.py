# SPDX-License-Identifier: GPL-3.0-or-later
"""Can the lid and face be played in either order? What about neck pitch?

Travel.csv certifies the ordered opening and its reverse. These additional
rectangle tests vary two coordinates independently. For two different
hinges we check every angle pair between the stops. For the neck we carry
each moving piece on the pitching head and solve the four actuators anew.

Use after verify.py. Neck.csv and Travel.csv remain necessary for the
unchanged pairs. This is a geometry test, not a test of latch strength.
"""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import radians, isfinite
import argparse

from head_display import operations
from helmet_retest import save, fmt
from motion_check import RESERVE, gap_box, checked_scan, CACHE
from solid_mesh import np, solid
from neck import LIMITS, mount
import neck_check


def rectangles(a,b,pose,rates):
    """Prove separation from the midpoint over each parameter rectangle.

    Each rate bounds the motion of a pair in BU per normalized coordinate.
    Split along the larger remaining uncertainty. At every accepted node
    the maximum separation loss is smaller than the measured clearance
    minus RESERVE. Volume at the common origin is checked by verify.py.
    """
    todo=[(0.,1.,0.,1.)]
    x,y=rates
    if not (0<x<float('inf') and 0<y<float('inf')):
        raise ValueError((a,b,rates))
    result=Counter()
    lower=float('inf')
    while todo:
        u0,u1,v0,v1=todo.pop()
        u=(u0+u1)*.5
        v=(v0+v1)*.5
        i,j=pose(u,v)
        dx=x*(u1-u0)*.5
        dy=y*(v1-v0)*.5
        loss=dx+dy
        result['boxes']+=1
        gap=gap_box(i.bounding_box(),j.bounding_box())
        if gap<=loss+RESERVE and loss<.18:
            result['probes']+=1
            # A capped minimum is a lower bound. Make the cap strictly
            # greater than the required clearance before accepting it.
            gap=i.min_gap(j,loss+.003)
            if not isfinite(gap) or gap<=RESERVE:
                raise ValueError((a,b,u,v,gap,(i^j).volume()))
        if gap>loss+RESERVE:
            lower=min(lower,gap-loss)
        elif loss<1.e-9:
            raise ValueError(('unresolved',a,b,u,v))
        elif dx>=dy:
            todo.extend(((u0,u,v0,v1),(u,u1,v0,v1)))
        else:
            todo.extend(((u0,u1,v0,v),(u0,u1,v,v1)))
    result['certified_lower_BU']=lower
    return result


def curves(mode,parts):
    result={}
    def single(k,op,limit):
        body,v=parts(k)
        @lru_cache(12)
        def at(t):
            return op(body,t*limit)
        return at,op.speed(v)*limit*1.0000001
    for label,keys,op,limit in operations(mode):
        result[label]={k:single(k,op,limit) for k in sorted(keys)}
    return result


def evidence(mode,test,a,b,cases):
    rows=list(cases)
    record=dict(mode=mode,test=test,first=a,second=b,pairs=len(rows),
                rectangles=sum(r['boxes'] for r in rows),queries=sum(r['probes'] for r in rows),
                lower_bound_BU=fmt(min(r['certified_lower_BU'] for r in rows)),reserve_BU=RESERVE)
    print(mode,test,a,b,record['pairs'],record['rectangles'],record['lower_bound_BU'],flush=True)
    return record


def independent(mode):
    scan=checked_scan(mode)
    def parts(key):
        with np.load(CACHE/mode/(key+'.npz')) as z:
            return solid(z['xyz'],z['triangles']),z['xyz']
    laws=curves(mode,parts)
    if any(k not in scan['arrays_sha256'] for part in laws.values() for k in part):
        raise ValueError('Missing installed part')
    top=['crown hinge','forehead tilt']+(['sensor rise'] if mode=='Combined' else [])
    face=['rear panel','side swing L','side swing R','cheek L','cheek R','chin hinge']
    def cross(a,b):
        for (ka,(p,v)),(kb,(q,w)) in product(laws[a].items(),laws[b].items()):
            yield rectangles(ka,kb,lambda t,u:(p(t),q(u)),(v,w))
    for a,b in product(top,face):
        yield evidence(mode,'roof and face',a,b,cross(a,b))
    # Compare opposite banks independently. The side in front of its
    # own cheek must swing first and is deliberately NOT tested here.
    for a,b in product(['side swing L','cheek L'],['side swing R','cheek R']):
        yield evidence(mode,'left and right',a,b,cross(a,b))
    for b in face[:-1]:
        yield evidence(mode,'chin', 'chin hinge',b,cross('chin hinge',b))


def pitch():
    mode='Combined'
    _,head,geom,_=neck_check.geometry(mode)
    rig=mount(mode)
    lo,hi=LIMITS
    change=radians(hi-lo)
    other=set(geom)-head-{'Frame_15'}
    speed=neck_check.speed(rig,head,geom,radians(max(abs(lo),abs(hi))))
    @lru_cache(None)
    def parts(k):
        return solid(*geom[k]),geom[k][0]
    @lru_cache(32)
    def poses(v):
        return rig.poses(lo+(hi-lo)*v)
    def pitch_pairs(k,p,v):
        # The radial distance from the neck axis at any opening position
        # cannot exceed its starting radius plus the opening arc length.
        radius=speed[k]+v
        if k not in head:
            raise ValueError(k)
        @lru_cache(36)
        def moving(t,u):
            return p(t).transform(poses(u)['Frame_15'][:3])
        for j in sorted(other):
            obj=parts(j)[0]
            @lru_cache(16)
            def stationary(u):
                return obj.transform(poses(u)[j][:3]) if speed[j] else obj
            yield rectangles(k,j,lambda t,u:(moving(t,u),stationary(u)),
                             (v,change*(radius+speed[j])))
    for label,group in curves(mode,parts).items():
        for k,(p,v) in group.items():
            yield evidence(mode,'pitch',label,k,pitch_pairs(k,p,v))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    result=list(independent('Armor'))+list(independent('Combined'))+list(pitch())
    save('Sweep.csv',result,args.write)
