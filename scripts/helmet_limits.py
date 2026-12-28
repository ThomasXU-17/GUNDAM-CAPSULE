# SPDX-License-Identifier: GPL-3.0-or-later
"""Conservative settings for partially opened shells and roof in Combined.

For each interval check both independent coordinates, including the arms.
A separate overtravel at its LEFT edge must actually penetrate. The first
joint can go beyond the left edge, so the example is not a general limit.
See Sweep.csv and Sequence.csv for the other pairs, Travel.csv for the
installed start and the guide's separate, full-range movements.
"""
import argparse
from functools import lru_cache

from head_display import operations
from helmet_retest import fmt, save
from helmet_sweep import rectangles
from motion_check import RESERVE
from revision_checks import scan, shape


# Opening at the start of the band, conservative cheek and lift trials.
# These are test inputs chosen from the mesh probes, never photo angles.
BANDS=((0,.02,.22),(1,3,.24),(2,6,.26),(4,12,.30),(6,19,.35),
       (8,26,.40),(10,38,.44),(12,47,.50),(14,67,.55),
       (15,79,.58),(16,90,.60))


def prove(leader,follower):
    mode='Combined'
    setup={name:(keys,op,stop) for name,keys,op,stop in operations(mode)}
    group,p,top=setup[leader]
    (other,),q,end=setup[follower]
    unit='deg' if hasattr(q,'center') else 'BU'
    mm=scan(mode)['mm_per_bu']
    b,bv=shape(mode,other)
    for i,(start,angle,lift) in enumerate(BANDS):
        stop=BANDS[i+1][0] if i+1<len(BANDS) else top
        high=angle if unit=='deg' else lift
        if not (0<=start<stop<=top and 0<high<=end):
            raise ValueError((start,stop,high,end))
        @lru_cache(32)
        def follow(v):
            return q(b,v*high)
        lower=float('inf')
        boxes=queries=0
        walls={}
        for key in sorted(group):
            a,av=shape(mode,key)
            @lru_cache(32)
            def opened(u):
                return p(a,start+u*(stop-start))
            wall=walls[key]=opened(0.)
            if not (wall^b).is_empty() or wall.min_gap(b,.001)<=RESERVE:
                raise ValueError(('invalid start',key,other,start))
            check=rectangles(key,other,lambda u,v:(opened(u),follow(v)),
                             (p.speed(av)*(stop-start)*1.0000001,q.speed(bv)*high*1.0000001))
            lower=min(lower,check['certified_lower_BU'])
            boxes+=check['boxes']
            queries+=check['probes']
            opened.cache_clear()
        follow.cache_clear()
        low=hit=part=trial=overlap=''
        if high<end:
            # The far endpoint of this extra step is a negative control
            # at the minimum opening, not an extrapolated safe setting.
            lo=high
            hi=min(end,high+(1. if unit=='deg' else .01))
            trial=fmt(hi)
            def gap(value):
                obj=q(b,value)
                return min((obj.min_gap(w,.001),k) for k,w in walls.items())
            dist,part=gap(hi)
            volume=(walls[part]^q(b,hi)).volume()*mm**3
            if not (volume>0. and gap(lo)[0]>RESERVE>=dist):
                raise ValueError(('invalid overtravel',leader,start,hi,volume,dist))
            for _ in range(21):
                mid=(lo+hi)*.5
                if gap(mid)[0]>RESERVE:
                    lo=mid
                else:
                    hi=mid
            if not (gap(lo)[0]>RESERVE>=gap(hi)[0] and gap(hi)[1]==part):
                raise ValueError(('inconsistent boundary',leader,start,lo,hi))
            low,hit,overlap=map(fmt,(lo,hi,volume))
        print(leader,start,stop,high,unit,boxes,fmt(lower),hit,flush=True)
        yield dict(mode=mode,first=' '.join(sorted(group)),second=other,from_deg=start,
                   to_deg=stop,usable_to=high,unit=unit,rectangles=boxes,queries=queries,
                   reserve_BU=RESERVE,lower_bound_BU=fmt(lower),control_part=part,
                   clear_at_from=low,stop_at_from=hit,trial_at_from=trial,overlap_mm3=overlap)


def runs():
    for side in ('L','R'):
        yield from prove('side swing '+side,'cheek '+side)
    yield from prove('crown hinge','sensor rise')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    save('Openings.csv',list(runs()),args.write)
