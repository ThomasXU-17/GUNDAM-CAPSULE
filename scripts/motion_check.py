"""Bound the whole travel of the rigid paths defined in assembly_review.

The pose at t=0 is checked with CSG. A triangle whose point speeds are
bounded by v moves at most v*h from an interval midpoint over half-width h.
If the minimum separation at the midpoint is larger than v*h plus the
numerical reserve, there can be no first contact anywhere on that interval.
Otherwise split and test both halves. Never accept an unresolved interval.
"""
from collections import Counter
from functools import lru_cache
import hashlib
import json
import math
import time
import csv

from assembly_review import OUT, ROOT, Hinge, Slide, assemble, obstacles, routes, write_table
from print_audit import CACHE
from solid_mesh import np, solid
from placements import MODEL

RESERVE = 1.e-6  # BU, guards numerical results, not a process tolerance.
SEARCH = .008   # Do not run a large triangle proximity query across the whole scene.


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def checked_scan(mode):
    folder = CACHE / mode
    proof = read(CACHE / 'solids.json')[mode]
    if (proof['sha256'] != digest(ROOT/'checkpoints'/(mode+'.blend'))
            or proof['parts_sha256'] != digest(ROOT/'assets/Parts.blend')
            or proof['scan_sha256'] != digest(folder/'scan.json')):
        raise RuntimeError(f'{mode}: run verify.py before the interval check')
    doc = read(folder/'scan.json')
    if any(digest(folder/(key+'.npz')) != h for key,h in doc['arrays_sha256'].items()):
        raise RuntimeError(f'{mode}: stale data. Run verify.py.')
    if proof['summary']['volume_overlaps'] or proof['summary']['surface_crossings']:
        raise ValueError(f'{mode}: invalid starting pose')
    return dict(doc, pairs=[], surface_only=[])


def gap_box(a, b):
    return max(0., a[0]-b[3], b[0]-a[3], a[1]-b[4], b[1]-a[4], a[2]-b[5], b[2]-a[5])


def certify(key, moving, points, fixed, motion, low, high):
    """Check a moving closed body against all the fixed bodies in this step."""
    if not isinstance(motion, (Hinge, Slide)) or not (low == 0 and high > low):
        raise ValueError('Unexpected motion law')
    velocity = motion.speed(points)
    if not 0 < velocity < math.inf:
        raise ValueError('Invalid point speed')
    targets = {k:b.bounding_box() for k,b in fixed.items()}
    counters = Counter()
    # At zero, the upright insertion may already have a fixed rotation.
    # Check containment explicitly so a positive surface distance is sufficient.
    if isinstance(motion, Slide) and (motion.initial or motion.stationary):
        start = motion(moving, 0.)
        for k,box in targets.items():
            if gap_box(start.bounding_box(), box) <= 0. and not (start ^ fixed[k]).is_empty():
                raise ValueError(f'{key} already intersects {k} after pre-rotation')
    stack = [(low, high, list(fixed))]
    while stack:
        left, right, active = stack.pop()
        mid = (left + right) * .5
        span = velocity * (right-left) * .5
        need = span + RESERVE
        counters['intervals'] += 1
        body = motion(moving, mid)
        box = body.bounding_box()
        pending = []
        for other in active:
            if gap_box(box, targets[other]) > need:
                continue
            if need <= SEARCH:
                counters['queries'] += 1
                distance = body.min_gap(fixed[other], need + 2*RESERVE)
                if not math.isfinite(distance):
                    raise ArithmeticError('Non-finite separation')
                if distance > need:
                    continue
                if distance <= RESERVE or span < 1.e-9:
                    vol = (body ^ fixed[other]).volume()
                    raise ValueError(f'{key} vs {other}: unresolved [{left:.12g}, {right:.12g}], '
                                     f'gap {distance:.8g} BU, overlap {vol:.8g} BU^3')
            pending.append(other)
        if pending:
            stack.append((mid, right, pending))
            stack.append((left, mid, pending))
    return counters


def parameters(motion):
    """World axis or direction, pivot and any prior rotation in the saved datum."""
    def vec(items):
        return ' '.join(format(x,'.12g') for x in items)
    def axis(hinge):
        return vec(hinge.sign if i==hinge.axis else 0 for i in range(3))
    start=''
    if isinstance(motion,Hinge):
        return dict(direction=axis(motion),pivot_BU=vec(motion.center),pre_rotation=start)
    if motion.initial and motion.stationary:
        raise ValueError('Use a separate step for simultaneous pre-rotations')
    if motion.initial:
        hinge,angle=motion.initial
        start='moving'
    if motion.stationary:
        keys,hinge,angle=motion.stationary
        start=' '.join(sorted(keys))
    if start:
        start+=f' | axis {axis(hinge)} | pivot BU {vec(hinge.center)} | deg {angle:.12g}'
    return dict(direction=vec(motion.direction),pivot_BU='',pre_rotation=start)


def check_mode(mode, steps):
    groups,_ = assemble(mode, steps, checked_scan(mode))

    @lru_cache(maxsize=None)
    def mesh(key):
        with np.load(CACHE / mode / (key+'.npz')) as data:
            xyz=data['xyz']
            return solid(xyz, data['triangles']), xyz

    for step, path, unit, moving, fixed, offsets, motion in routes(mode, groups):
        if not moving or not fixed or moving & fixed or not (moving | fixed) <= groups[step]:
            raise ValueError((mode,step,path))
        then = time.monotonic()
        targets = obstacles(fixed,motion,lambda k:mesh(k)[0])
        counts = Counter()
        low, high = min(offsets), max(offsets)
        for key in sorted(moving):
            body, xyz = mesh(key)
            counts.update(certify(key, body, xyz, targets, motion, low, high))
        print(mode, step, path, counts, f'{time.monotonic()-then:.2f}s', flush=True)
        yield dict(mode=mode, step=step, path=path, unit=unit, minimum=low,
                   maximum=format(high, '.12g'), moving_count=len(moving), fixed_count=len(fixed),
                   pairs=len(moving)*len(fixed), intervals=counts['intervals'], queries=counts['queries'],
                   reserve_BU=RESERVE, covered=True,
                   moving=' '.join(sorted(moving)), fixed=' '.join(sorted(fixed)), **parameters(motion))
    mesh.cache_clear()


def main():
    with (OUT / 'Steps.csv').open(encoding='utf-8-sig', newline='') as stream:
        steps = list(csv.DictReader(stream))
    summary = [r for m in MODEL['modes']
               for r in check_mode(m, [s for s in steps if s['mode']==m])]
    write_table('Travel.csv',summary)
    print('Checked',len(summary),'motion ranges in',sum(row['intervals'] for row in summary),'intervals')


if __name__=='__main__':
    main()
