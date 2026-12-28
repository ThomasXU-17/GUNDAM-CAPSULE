# SPDX-License-Identifier: GPL-3.0-or-later
"""Diagnostic synchronization on reopened solids. No mechanical coupling.

Normalize the leading action (shell or roof) to t in [0,1]. Compare the
second action at min(r*t,1) with the sequential guide. Test the shell arm
as well as its panel. Other pairs are covered by Sweep, Sequence and Travel.
"""
import argparse
from math import isfinite

from head_display import operations
from helmet_retest import fmt, save
from motion_check import RESERVE
from revision_checks import shape, scan


def interval(gap,speed,stop):
    # Distance between two sets cannot change faster than the sum of their
    # maximum point speeds, including across the follower's hard stop.
    stack=[(0.,stop)]
    lower=float('inf')
    boxes=0
    while stack:
        lo,hi=stack.pop()
        t=(lo+hi)*.5
        loss=speed*(hi-lo)*.5
        boxes+=1
        # Large search radii would enumerate distant triangle pairs.
        # Subdivide until the clearance query is local to the two skins.
        if loss>.025:
            stack.extend([(lo,t),(t,hi)])
            continue
        d=gap(t,loss+.002)
        if not isfinite(d) or d<=RESERVE or loss<1.e-10:
            raise ValueError(('unresolved',t,d,loss))
        if d>loss+RESERVE:
            lower=min(lower,d-loss)
        else:
            stack.extend([(lo,t),(t,hi)])
    return boxes,lower


def timed_pair(mode,first,second,factor,expect_block):
    parts={k:(op,limit) for _,group,op,limit in operations(mode) for k in group}
    p,x=parts[first]
    q,y=parts[second]
    a,av=shape(mode,first)
    b,bv=shape(mode,second)
    speed=(p.speed(av)*x+q.speed(bv)*y*factor)*1.0000001
    # Work in the frame of the shell. This rigid transformation preserves
    # every point-pair distance in the common world frame used for speed.
    def relative(t):
        return p(q(b,y*min(t*factor,1.)),-x*t)
    def gap(t,limit):
        return a.min_gap(relative(t),limit)
    if gap(0.,.01)<=RESERVE or not (a^b).is_empty():
        raise ValueError(('bad start',first,second))
    lo=hi=lead=follow=overlap=witness=''
    stop=1.
    if expect_block:
        # Locate a positive-volume witness before the follower's stop.
        left=0.
        for i in range(1,129):
            right=i/(128*factor)
            if gap(right,.002)<=RESERVE:
                break
            left=right
        else:
            raise ValueError(('check negative control',mode,first,factor))
        witness=fmt(right)
        volume=(a^relative(right)).volume()*scan(mode)['mm_per_bu']**3
        if volume<=1.e-9:
            raise ValueError(('no volume witness',mode,first,factor,volume))
        overlap=fmt(volume)
        for _ in range(20):
            mid=(left+right)/2
            if gap(mid,.002)>RESERVE:
                left=mid
            else:
                right=mid
        if not gap(left,.002)>RESERVE>=gap(right,.002):
            raise ValueError('unstable threshold')
        lo,hi=fmt(left),fmt(right)
        lead,follow=fmt(x*right),fmt(y*right*factor)
        stop=left-1.e-6
        if stop<=0.:
            raise ValueError('no clear prefix')
    boxes,bound=interval(gap,speed,stop)
    print(mode,first,second,factor,boxes,fmt(bound),lead,follow,flush=True)
    return dict(mode=mode,first=first,second=second,first_deg=x,
                second_limit=y,unit='deg' if hasattr(q,'center') else 'BU',
                rate=factor,certified_to=fmt(stop),intervals=boxes,
                reserve_BU=RESERVE,lower_bound_BU=fmt(bound),low=lo,high=hi,
                first_at_high_deg=lead,second_at_high=follow,
                probe_fraction=witness,overlap_mm3=overlap)


def tests():
    for mode in ('Combined','Armor'):
        for side,key in (('L','Armor_20'),('R','Armor_19')):
            for rate in (1,2,4):
                yield timed_pair(mode,'Armor_01_Arm_'+side,key,rate,False)
                yield timed_pair(mode,'Armor_01_'+side,key,rate,rate==4)
        if mode=='Combined':
            for rate in (1,2,4,8):
                yield timed_pair(mode,'Armor_02_B','Frame_13',rate,rate==8)
        shape.cache_clear()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    save('Timing.csv',list(tests()),args.write)
