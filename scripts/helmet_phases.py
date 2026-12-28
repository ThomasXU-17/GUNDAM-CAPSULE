# SPDX-License-Identifier: GPL-3.0-or-later
"""Find safe combinations of installed head angles on the verified solids.

Separate the conditional motions from the independent ones in Sweep.csv.
The guard is a sufficient modelling condition. The narrow bracket applies
only with the second joint at its far stop, not to the whole rectangle.
"""
import argparse
from functools import lru_cache

from head_display import operations
from helmet_retest import fmt, save
from helmet_sweep import rectangles
from motion_check import RESERVE
from revision_checks import shape, scan


def meeting(mode,first,second,start=0.,control=None):
    paths={label:(sorted(keys),op,end) for label,keys,op,end in operations(mode)}
    left,p,high=paths[first]
    right,q,end=paths[second]
    if not 0.<=start<high or not hasattr(p,'center'):
        raise ValueError((first,start,high))
    mm=scan(mode)['mm_per_bu']
    for key in left:
        a,av=shape(mode,key)
        @lru_cache(20)
        def opening(t):
            return p(a,start+(high-start)*t)
        for other in right:
            b,bv=shape(mode,other)
            @lru_cache(20)
            def follower(u):
                return q(b,u*end)
            # For the restricted rectangles verify a solid, disjoint
            # starting pair as well as the entire surface sweep.
            if (not (opening(0.)^b).is_empty() or
                    opening(0.).min_gap(b,.0001)<=RESERVE):
                raise ValueError((mode,key,other,'invalid start'))
            result=rectangles(key,other,lambda t,u:(opening(t),follower(u)),
                              (p.speed(av)*(high-start)*1.0000001,
                               q.speed(bv)*end*1.0000001))
            trial=lo=hi=overlap=''
            if key==control:
                # Reverse the first joint while the second is held fully
                # deployed. Record one actual penetration, then bracket
                # the reserve crossing in the last degree before start.
                tip=follower(1.)
                trial=start-1.
                lo,hi=trial,start
                def gap(t):
                    return p(a,t).min_gap(tip,.001)
                overlap=(p(a,lo)^tip).volume()*mm**3
                if not (overlap>0 and gap(lo)<=RESERVE<gap(hi)):
                    raise ValueError((key,lo,hi,overlap))
                for _ in range(21):
                    mid=(lo+hi)/2
                    if gap(mid)>RESERVE:
                        hi=mid
                    else:
                        lo=mid
                if not gap(lo)<=RESERVE<gap(hi):
                    raise ValueError((key,lo,hi))
                lo,hi,overlap=map(fmt,(lo,hi,overlap))
            print(mode,key,other,result['boxes'],fmt(result['certified_lower_BU']),lo,hi,flush=True)
            yield dict(mode=mode,first=key,second=other,start_deg=start,stop_deg=high,
                       second_start=0.,second_stop=end,unit='deg' if hasattr(q,'center') else 'BU',
                       rectangles=result['boxes'],queries=result['probes'],reserve_BU=RESERVE,
                       lower_bound_BU=fmt(result['certified_lower_BU']),
                       trial_deg=trial,at_second_stop_mm3=overlap,fail_deg=lo,clear_deg=hi)
            follower.cache_clear()
        opening.cache_clear()


def phases():
    for mode in ('Combined','Armor'):
        for side in ('L','R'):
            yield from meeting(mode,'side swing '+side,'cheek '+side,16.,'Armor_01_'+side)
        if mode=='Combined':
            yield from meeting(mode,'crown hinge','sensor rise',16.,'Armor_02_B')
            yield from meeting(mode,'forehead tilt','sensor rise')
        yield from meeting(mode,'crown hinge','forehead tilt')
        for side in ('L','R'):
            yield from meeting(mode,'rear panel','cheek '+side)
            yield from meeting(mode,'rear panel','side swing '+side)
        shape.cache_clear()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    save('Sequence.csv',list(phases()),args.write)
