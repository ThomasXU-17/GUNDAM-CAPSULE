"""Extend the motion check to the actual moving pairs in the guide.

Reuse a Travel row only for the same law, range, rest meshes, compression,
setup and fixture. For transferred, parked or simultaneous parts the viewer
can contain pairs with no such row. Check these intervals directly. Also
cover the squeeze/release phase against every other visible part, including
members of the same moving assembly. Static cases and step results are
tested separately in guide_check.
"""
from collections import Counter, defaultdict
from itertools import combinations
from math import isfinite

import numpy as np

from assembly_review import Joint, Slide, releases
from installation import EYE, axis_data, transform
from motion_check import RESERVE, SEARCH, gap_box
from solid_mesh import arrays, solid


def interval_check(label, curves, pairs):
    """Enclose relative motion by the sum of two maximum point speeds.

    Independent variable t is in [0,1]. Both easing laws in the viewer are
    monotone, so they visit the same positions. The caller has checked the
    end configurations for containment.
    """
    counts = Counter()
    by_body = defaultdict(list)
    for a, b in sorted(pairs):
        if curves[a][0] < curves[b][0]:
            a, b = b, a
        by_body[a].append(b)
    for a, targets in by_body.items():
        v, curve = curves[a]
        stack = [(0., 1., targets)]
        while stack:
            lo, hi, group = stack.pop()
            counts['intervals'] += 1
            mid = (hi+lo)*.5
            item = curve(mid)
            box = item.bounding_box()
            remain = []
            for b in group:
                w, other = curves[b]
                bound = (v+w)*(hi-lo)*.5
                if not isfinite(bound) or bound < 0:
                    raise ValueError('Invalid relative speed '+label)
                threshold = RESERVE + bound
                obj = other(mid)
                if gap_box(box, obj.bounding_box()) > threshold:
                    continue
                if threshold <= SEARCH:
                    counts['queries'] += 1
                    distance = item.min_gap(obj, threshold + 2*RESERVE)
                    if not isfinite(distance):
                        raise ArithmeticError(label+' has a non-finite gap')
                    if distance > threshold:
                        continue
                    if distance <= RESERVE or bound < 1.e-9:
                        raise ValueError((label, a, b, lo, hi, distance, (item ^ obj).volume()))
                remain.append(b)
            if remain:
                stack.extend(((lo, mid, remain), (mid, hi, remain)))
    return counts


def registered(mode, path, run, poses, compressed):
    """Return the members for which an interval proof already exists."""
    step, name, unit, moving, fixed, offsets, op = path
    # For example M07 and M08 use C steps in another datum.
    if step[0] != dict(Armor='A',Frame='F',Cockpit='C',Combined='M')[mode]:
        return set(), set()
    if (step!=run['source'] or unit!=run['unit'] or name!=run['path'] or
            not set(run['moving'])<=moving or
            min(run['start'],run['stop']) < min(offsets) or
            max(run['start'],run['stop']) > max(offsets)+1.e-10):
        raise ValueError('Invalid motion range '+name)
    for key, value in axis_data(op).items():
        if not np.array_equal(run[key],value):
            raise ValueError('Law differs from checked path '+name)
    applied = defaultdict(list)
    for j in releases(op):
        applied[j.male].append(j)
    setup = {}
    if isinstance(op,(Joint,Slide)):
        for keys, motion, value in op.setup:
            for k in keys:
                setup[k] = transform(motion,value) @ setup.get(k,EYE)
        if isinstance(op,Slide) and op.initial:
            for k in moving:
                setup[k] = transform(*op.initial) @ setup.get(k,EYE)
        for keys, motion, value in ((op.stationary,) if op.stationary else ()) + op.fixtures:
            for k in keys:
                setup[k] = transform(motion,value) @ setup.get(k,EYE)
    def matches(k):
        # Serialized 3x4 poses are rounded to 11 fractional digits. Even at
        # 20 BU this discrepancy is several orders below the numeric reserve.
        return (applied.get(k,[])==compressed.get(k,[]) and
                np.allclose(setup.get(k,EYE),poses.get(k,EYE),rtol=0.,atol=2.e-10))
    return ({k for k in run['moving'] if matches(k)},
            {k for k in fixed if matches(k)})


def frozen(item):
    return 0., lambda t:item


def press_curve(item,joints,pose):
    """The browser adds independent spring offsets before rigid transforms."""
    xyz, faces, tags = arrays(item)
    delta = np.zeros_like(xyz)
    for joint in joints:
        r, o = joint.world[:3,:3], joint.world[:3,3]
        local = (xyz-o) @ r
        offset = (joint.shape.deflect(local)-local) @ r.T
        if np.any(np.any(offset,axis=1) & np.any(delta,axis=1)):
            raise ValueError('Spring vertex ranges overlap')
        delta += offset
    speed = float(np.linalg.norm(delta,axis=1).max())
    if not 0 < speed < np.inf:
        raise ValueError('Spring does not move')
    def at(t):
        part = solid(xyz+t*delta,faces,tags)
        return part.transform(pose[:3]) if pose is not EYE else part
    return speed, at


def rigid_curve(item,run,law):
    a, b = run['start'], run['stop']
    xyz = item.to_mesh64().vert_properties[:,:3]
    speed = abs(b-a)*law.speed(xyz)
    def at(t):
        return law(item,a+(b-a)*t)
    return speed, at


def cover(label, mode, action, entries, ops, poses, springs, mesh, held):
    """Bound all changing pairs. 'held' includes preload and setup."""
    active = {}
    proof = {}
    for i, ((run, law), entry) in enumerate(zip(ops,entries)):
        proof[i] = registered(mode,entry,run,poses,springs)
        for k in run['moving']:
            if k in active:
                raise ValueError(label+' has two transforms on '+k)
            active[k] = i
    reused = 0
    extra = set()
    pressure = set()
    for a, b in combinations(action['shown'],2):
        if a in springs or b in springs:
            pressure.add((a,b))
        if active.get(a)==active.get(b):
            continue
        i,j = (a,b) if a in active else (b,a)
        moving, fixed = proof[active[i]]
        if j not in active and i in moving and j in fixed:
            reused += 1
        else:
            extra.add((i,j))
    totals = Counter()
    if extra:
        curves = {}
        for k in sorted({k for pair in extra for k in pair}):
            item = held(k)
            curves[k] = rigid_curve(item,*ops[active[k]]) if k in active else frozen(item)
        totals.update(interval_check(label+' motion',curves,extra))
    cycle_count,cycle_stats = 0,Counter()
    if pressure:
        # At the press and release endpoint every displacement value is zero.
        # No other object translates until the lock reaches its deflection.
        if not any(all(run[end]==0. for run,op in ops) for end in ('start','stop')):
            raise ValueError(label+' needs a shared seated end')
        curves = {k:press_curve(mesh(k),springs[k],poses.get(k,EYE)) if k in springs
                  else frozen(held(k)) for k in action['shown']}
        totals.update(interval_check(label+' release',curves,pressure))
        cycle_count,cycle_stats=check_engagement(label,action['cycle'],ops,active,pressure,curves)
    return dict(cycle_pairs=cycle_count,cycle_intervals=cycle_stats['intervals'],
                cycle_queries=cycle_stats['queries'],travel_pairs=reused,extra_pairs=len(extra),release_pairs=len(pressure),
                intervals=totals['intervals'],queries=totals['queries'])

def check_engagement(label,points,ops,active,pressure,pressing):
    """Simultaneous slider/hinge travel and tip deflection.

    At fixed displacement the presser has a linear vertex law. On a control
    segment add its maximum tip speed to the rigid speed at the largest
    radius reached by either endpoint. Independent of playback timing.
    Members swept by one rigid law only change their relative position when
    flexing. The seated pressure test covers that full [0,1] interval.
    """
    travel = max(ops[0][0]['start'],ops[0][0]['stop'])
    stops = list(points)
    if stops[-1][0] < travel:
        stops.append((travel,0.))
    if stops[-1][0]!=travel or any(max(r['start'],r['stop'])!=travel for r,op in ops):
        raise ValueError('Unmatched cycle lengths '+label)
    moving = {k:v for k,v in active.items()}
    changing = {(a,b) for a,b in pressure if moving.get(a)!=moving.get(b)}
    # Check only changing pairs. In particular, rigid fixtures on a
    # stationary catch are already covered by the seated flexure check.
    rates = {}
    for k in sorted({k for pair in changing for k in pair}):
        v,flex = pressing[k]
        op = ops[moving[k]][1] if k in moving else None
        rigid = 0.
        if op:
            caps = [flex(0.)]
            if v:
                caps.append(flex(1.))
            rigid=max(op.speed(m.to_mesh64().vert_properties[:,:3]) for m in caps)
        rates[k]=(rigid,v,op,flex)
    totals=Counter()
    def segment(a,b,q,r):
        curves={}
        def at(rigid,v,op,flex):
            # Reuse an emitted mesh throughout the constant-deflection part.
            fixed = flex(q) if not v or q==r else None
            def pose(t):
                item = fixed if fixed is not None else flex(q+(r-q)*t)
                return op(item,a+(b-a)*t) if op else item
            return rigid*abs(b-a)+v*abs(r-q),pose
        for k,params in rates.items():
            curves[k]=at(*params)
        return interval_check(label+' ramp '+str(round(a,6)),curves,changing)
    for (a,q),(b,r) in zip(stops,stops[1:]):
        totals.update(segment(a,b,q,r))
    return len(changing),totals
