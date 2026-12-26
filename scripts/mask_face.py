"""T04 play checks on saved, assembled solids. Run python -B scripts/mask_face.py.
Only cache/a26/face is written. A complete report can include failed motions.
Use --strict to reject a measured blocker. Sampling is not an interval proof.
"""
import argparse
import ctypes
import gc
import json
import math
import os
import sys
from functools import lru_cache

sys.dont_write_bytecode = True
os.environ.update(OMP_NUM_THREADS='1', MKL_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1')
if os.name == 'nt':
    kernel = ctypes.windll.kernel32
    kernel.GetCurrentProcess.restype = ctypes.c_void_p
    handle = ctypes.c_void_p(kernel.GetCurrentProcess())
    proc, machine = ctypes.c_size_t(), ctypes.c_size_t()
    if (not kernel.GetProcessAffinityMask(handle, ctypes.byref(proc), ctypes.byref(machine))
            or not kernel.SetProcessAffinityMask(handle, ctypes.c_size_t(proc.value & -proc.value))):
        raise ctypes.WinError()
elif hasattr(os, 'sched_getaffinity'):
    os.sched_setaffinity(0, {min(os.sched_getaffinity(0))})

from motion_check import CACHE, RESERVE, ROOT, certify, checked_scan, digest, gap_box
from solid_mesh import np, solid
from assembly_review import assemble, routes
from installation import read_table
from mask_check import geometry
import placements

OUT = ROOT / 'cache/a26/face'
K10 = ['rear panel', 'side swing L', 'side swing R']
K11 = ['cheek L', 'cheek R', 'chin hinge']
FOCUS = set(('Armor_01_L Armor_01_R Armor_02_A Armor_02_A_R Armor_06_L Armor_06_R '
             'Armor_13 Armor_17 Armor_18 Armor_19 Armor_20 Armor_21 Armor_26 '
             'Frame_07 Frame_08 Frame_14 Frame_15 Cockpit_05 Cockpit_06').split())
COLLAR = {f'Armor_{i}' for i in range(27,35)}
FRONT = {f'Armor_{i}' for i in range(12,17)}
CONTACT = 1.e-8


def check(mode):
    doc = checked_scan(mode)
    scale = doc['mm_per_bu']
    head = placements.head(mode)
    keys = {r['id'] for r in doc['parts'] if r['installed']}
    rows = [r for r in read_table('Steps') if r['mode'] == mode]
    groups, _ = assemble(mode, rows, doc)
    paths = {p[1]: p for p in routes(mode, groups) if p[1] in K10+K11+['crest local -Y']}
    pull = paths.pop('crest local -Y')
    track = {k: label for label in K10+K11 for k in paths[label][3]}
    assert set(track).isdisjoint({'Armor_17', 'Armor_06_L', 'Armor_06_R', 'Armor_26'})
    limits = {k: max(p[5]) for k,p in paths.items()}
    safety = geometry(mode)
    boxes = {}
    for key in keys:
        with np.load(CACHE/mode/(key+'.npz')) as data:
            pts = data['xyz']
            boxes[key] = (*pts.min(axis=0), *pts.max(axis=0))

    @lru_cache(None)
    def body(key, angle=0):
        if angle:
            return paths[track[key]][-1](body(key), angle)
        with np.load(CACHE/mode/(key+'.npz')) as data:
            return solid(data['xyz'], data['triangles'])

    def first_contact(key, other, fixed, lo, hi):
        # The gap threshold brackets the first detected hit, not a physical stop.
        op = paths[track[key]][-1]
        stock = body(key)
        sense = 1 if hi > lo else -1
        while abs(hi-lo) > 1.e-5:
            mid = (lo+hi)/2
            if op(stock, mid).min_gap(fixed, RESERVE*10) <= CONTACT:
                hi = mid
            else:
                lo = mid
        angle = min(limits[track[key]], max(0.,hi+sense*.003))
        overlap = op(stock, angle) ^ fixed
        hit = dict(moving=key, fixed=other, bracket_deg=[lo,hi],
                   probe_deg=angle, volume_BU3=overlap.volume())
        if not overlap.is_empty():
            xyz = np.mean(np.reshape(overlap.bounding_box(), (2,3)), axis=0)
            hit.update(overlap_bbox_center_world_BU=xyz.tolist(),
                       overlap_bbox_center_head_BU=((xyz-head[:3,3]) @ head[:3,:3]).tolist())
        return hit

    def reverse_contact(key, other, fixed, angles):
        op = paths[track[key]][-1]
        for angle in reversed(angles):
            if op(body(key), angle).min_gap(fixed, RESERVE*10) <= CONTACT:
                if angle == angles[-1]:
                    return dict(blocked_at_start_deg=angle)
                return first_contact(key,other,fixed,prev,angle)
            prev = angle
        raise RuntimeError('Could not reproduce the collision on return')

    def crest_exit():
        # Check extraction of the assembled crest against the whole model,
        # including the torso omitted from the original A09 and M35 motions.
        step, name, unit, moving, _, samples, op = pull
        if moving != FRONT or op.release or op.initial or unit != 'BU':
            raise ValueError('Recheck crest release law')
        dist = max(samples)
        out = dict(step=step, path=name, parts=sorted(moving), direction=op.direction,
                   stroke_BU=dist, obstacles=len(keys-moving), intervals={})
        for key in sorted(moving):
            stock = body(key)
            end = op(stock,dist)
            box = (*np.minimum(boxes[key][:3],end.bounding_box()[:3]),
                   *np.maximum(boxes[key][3:],end.bounding_box()[3:]))
            fixed = {k:body(k) for k in keys-moving if gap_box(box,boxes[k])<=RESERVE}
            xyz = stock.to_mesh64().vert_properties[:,:3].copy()
            try:
                out['intervals'][key] = dict(certify(key, stock, xyz, fixed, op, 0., dist))
            except ValueError as exc:
                out.update(certified=False,reason=str(exc))
                return out
        out.update(certified=True)
        return out

    # Reuse a pair only when both motion and obstacle pose are identical.
    # Never inherit the assembly step's smaller obstacle set or its jaw pose.
    memo = {}
    def sweep(label, pose, omitted):
        step, _, _, moving, _, _, op = paths[label]
        limit = limits[label]
        angles = sorted({0., .25, .5, 1., limit, *range(2, int(limit), 2)})
        others = sorted(keys - moving - omitted)
        stationary = {k:pose.get(track.get(k),0) for k in others}
        hits, focus, worst = [], {}, None
        for key in sorted(moving):
            refs = {k:(key,k,stationary[k]) for k in others}
            todo = [k for k in others if refs[k] not in memo]
            if todo:
                bounds = {k:body(k,stationary[k]).bounding_box() if stationary[k] else boxes[k]
                          for k in todo}
                for k in todo:
                    memo[refs[k]] = dict(gap_BU=math.inf, hit=None)
                prev = 0.
                for angle in angles:
                    mover = op(body(key),angle)
                    box = mover.bounding_box()
                    for k in todo:
                        rec = memo[refs[k]]
                        if rec['hit'] and angle != limit:
                            continue
                        gap = gap_box(box, bounds[k])
                        exact = False
                        cap = .008 if k in FOCUS else .002
                        if label in K11:
                            if k in {'Armor_17','Armor_26'} and label != 'chin hinge':
                                cap = .08
                            if k in COLLAR or k in {'Cockpit_05','Cockpit_06'}:
                                cap = .4
                        cap = min(cap,rec['gap_BU']+RESERVE)
                        if gap <= cap:
                            dist = mover.min_gap(body(k,stationary[k]),cap)
                            exact = dist < cap
                            gap = dist if exact else max(gap,cap)
                        if gap < rec['gap_BU']:
                            rec.update(gap_BU=float(gap), deg=angle, bound=not exact)
                        if gap <= CONTACT and not rec['hit']:
                            rec['hit'] = first_contact(key,k,body(k,stationary[k]),prev,angle)
                            rec['hit']['reverse'] = reverse_contact(key,k,body(k,stationary[k]),angles)
                        if angle == limit:
                            rec['end_contact'] = bool(gap <= CONTACT)
                    prev = angle

            for k in others:
                rec = memo[refs[k]]
                if rec['hit']:
                    hits.append(dict(rec['hit'],end_contact=rec['end_contact']))
                g = dict(moving=key,fixed=k,mm=rec['gap_BU']*scale,deg=rec['deg'],
                         lower_bound=rec['bound'])
                if worst is None or g['mm'] < worst['mm']:
                    worst = g
                tag = 'collar A27-34' if k in COLLAR else k
                if (k in FOCUS or k in COLLAR) and (tag not in focus or g['mm'] < focus[tag]['mm']):
                    focus[tag] = g
        hits.sort(key=lambda h:h['bracket_deg'][1])
        out = dict(label=label, axes_from=step, prior=dict(pose), moving=sorted(moving),
                   stationary_count=len(others), limit_deg=limit, samples_deg=angles,
                   first_hits_by_pair=hits, sampled_worst=worst, sampled_focus=focus)
        if hits:
            # Round down to .01 degree and test the entire short prefix plus return.
            a = math.floor(hits[0]['bracket_deg'][0]*100)/100
            if 0 < a <= 1:
                checks = {}
                for key in moving:
                    mesh = body(key)
                    pts = mesh.to_mesh64().vert_properties[:,:3].copy()
                    radius = op.speed(pts)*a + RESERVE
                    fixed = {k:body(k,stationary[k]) for k in others if stationary[k]
                             or gap_box(boxes[key],boxes[k]) <= radius}
                    checks[key] = dict(certify(key, mesh, pts, fixed, op, 0., a))
                out.update(prefix_certified_deg=a, prefix_counters=checks)
        return out

    results = {}
    def run(name, labels, omitted=frozenset(), initial=None):
        pose = dict(initial or {})
        steps = []
        blocked = []
        for label in labels:
            stage = sweep(label, pose, omitted)
            stage['assumes_previous_blockers_cleared'] = list(blocked)
            if stage['first_hits_by_pair']:
                blocked.append(label)
            steps.append(stage)
            pose[label] = limits[label]
        # A deterministic rigid rotation retraces precisely the sampled poses,
        # with all other parts restored to their pre-stage states in reverse.
        reverse = []
        for stage in reversed(steps):
            label = stage['label']
            op = paths[label][-1]
            angle = pose.pop(label)
            if pose != stage['prior']:
                raise ValueError('Return fixtures changed')
            err = max(abs(op.matrix(-a) @ op.matrix(a) - np.eye(4)).max()
                      for a in reversed(stage['samples_deg']))
            if err > 1.e-10:
                raise ValueError('Unstable inverse')
            reverse.append(dict(label=label, from_deg=angle, to_deg=0., max_matrix_error=err,
                                same_contacts_reversed=bool(stage['first_hits_by_pair'])))
        results[name] = dict(omitted=sorted(omitted), assumed_initial=initial or {},
                             status='blocked' if blocked else 'clear_at_samples_only',
                             blocked=blocked, outward=steps, reverse=reverse)
        print(mode,name,blocked,flush=True)

    for label in K10+K11:
        run('solo '+label,[label])
    run('finished sequence',K10+K11)
    run('jaw first, sides closed',[K11[2],*K11[:2]])
    run('sides parked',K11,initial={k:limits[k] for k in K10})
    run('front group removed',K10+K11, FRONT)
    relief = FRONT | (keys & {'Frame_07','Frame_08'})
    run('local relief',K10+K11,relief)
    run('local relief jaw first',K10+[K11[2],*K11[:2]],relief)
    pull_check = crest_exit()
    if checked_scan(mode) != doc:
        raise RuntimeError('Input scan changed during measurement')
    eye = safety['locks']['latched']
    body.cache_clear()
    return dict(mode=mode,scan_sha256=digest(CACHE/mode/'scan.json'),checkpoint_sha256=doc['sha256'],
                parts_sha256=doc['parts_sha256'], post_mesh_sha256=safety['local_mesh_sha256'],
                mm_per_BU=scale, installed=len(keys), angles_deg=limits,
                references=dict(T04='A02-A06 A17 / M25-M27 M31-M32 M36',
                                K10='V1 6258 6318 6735',K11='V1 6348 6378 6408 / V2 11340 13966'),
                notes=[
                  'Saved neutral head, original pitch retained. Crown and sensor stay seated.',
                  'A18 mask and red chin form one solid. Eye assembly and A26 stay seated.',
                  'Modeled angles, not measured video limits. Independent single-axis poses.',
                  'A hit brackets the earliest sampled onset. Witness is the overlap AABB center at +0.003 deg.',
                  'Beyond a blocker the sweep is hypothetical. Parked initial poses need not be reachable.',
                  'Crest exit checked separately. Front group parked off scene during relief trials.',
                  'Omitting F07/08 is diagnostic only. No neck support implied.',
                  'Lower bounds use box separation or capped mesh gaps. All minima refer to samples.',
                  'Only short certified prefixes bound whole intervals. The inverse reuses identical poses.',
                  'No load, springback, elastic deformation, fit tolerance or physical latch strength measured.'],
                numeric_reserve_BU=RESERVE, contact_threshold_BU=CONTACT,
                optics=dict(eye_post_mm=safety['gaps_BU']['Armor_17']*scale,lock_probe=eye),
                crest_release=pull_check,
                runs=results)


def relief_envelopes(report):
    """Pair-only CSG at the first measured interference and through 70 degrees."""
    mode = 'Combined'
    doc = checked_scan(mode)
    sha = digest(CACHE/mode/'scan.json')
    if sha != report['scan_sha256'] or report['mode'] != mode:
        raise RuntimeError('Repeat the Combined play checks before the envelope scan')
    rows = [r for r in read_table('Steps') if r['mode']==mode]
    groups, _ = assemble(mode, rows, doc)
    paths = {p[1]:p for p in routes(mode, groups)}
    head = placements.head(mode)
    mm = doc['mm_per_bu']
    results = {}
    def mesh(key):
        with np.load(CACHE/mode/(key+'.npz')) as data:
            return solid(data['xyz'], data['triangles'])

    for stage in report['runs']['sides parked']['outward']:
        label = stage['label']
        if label not in ('cheek L','cheek R'):
            continue
        key, = stage['moving']
        target = 'Frame_08' if label == 'cheek L' else 'Frame_07'
        stock, blocker = mesh(key), mesh(target)
        op = paths[label][-1]
        probes = [h['probe_deg'] for h in stage['first_hits_by_pair'] if h['fixed']==target]
        stop = stage['limit_deg']
        samples = []
        for angle in sorted({0.,.1,.15,.16,.2,.25,.5,*probes,*range(1,int(stop)+1),stop}):
            overlap = op(stock,angle) ^ blocker
            sample = dict(deg=angle,volume_mm3=0.)
            if not overlap.is_empty():
                points = overlap.to_mesh64().vert_properties[:,:3]
                xyz = (points-head[:3,3]) @ head[:3,:3]
                sample.update(volume_mm3=overlap.volume()*mm**3,
                              low_BU=xyz.min(axis=0).tolist(), high_BU=xyz.max(axis=0).tolist())
            samples.append(sample)
        positive = [s for s in samples if s['volume_mm3']>0]
        pair = dict(moving=key,fixed=target,samples=samples)
        if positive:
            low = np.min([s['low_BU'] for s in positive],axis=0)
            high = np.max([s['high_BU'] for s in positive],axis=0)
            pair.update(first_positive=positive[0], peak_sample=max(positive,key=lambda s:s['volume_mm3']),
                        low_BU=low.tolist(), high_BU=high.tolist(), sampled_extent_mm=((high-low)*mm).tolist())
        results[label] = pair
        print(label,'peak mm3',pair.get('peak_sample',{}).get('volume_mm3'),flush=True)
    if checked_scan(mode) != doc:
        raise RuntimeError('Input changed during the overlap scan')
    return dict(mode=mode, scan_sha256=sha, mm_per_BU=mm, pairs=results,
                notes=['Isolated pairs only. Assume both side shells have moved away.',
                       'Coordinates in the neutral head frame before tilt. Axes +X left, -Y front, +Z up.',
                       'Extents bound sampled intersections, not a continuous sweep or intended material removal.',
                       'No allowance for manufacturing tolerances, structural wall thickness or snap travel.'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=['Armor','Combined'])
    parser.add_argument('--strict',action='store_true')
    parser.add_argument('--envelope-only',action='store_true',
                        help='Reuse a current Combined report for the F07/F08 pair diagnostics')
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True,parents=True)
    if args.envelope_only and (args.mode or args.strict):
        parser.error('--envelope-only uses the saved Combined report and cannot grade travel')
    blocked = False
    for mode in ([] if args.envelope_only else [args.mode] if args.mode else ['Armor','Combined']):
        report = check(mode)
        (OUT/(mode+'.json')).write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8')
        blocked |= any(r['blocked'] for k,r in report['runs'].items()
                       if k.startswith('solo ') or k=='finished sequence')
        gc.collect()
    if args.mode != 'Armor':
        saved = json.loads((OUT/'Combined.json').read_text(encoding='utf-8'))
        envelope = relief_envelopes(saved)
        (OUT/'CombinedOverlap.json').write_text(json.dumps(envelope,indent=2,allow_nan=False)+'\n',
                                                 encoding='utf-8')
    if args.strict and blocked:
        raise SystemExit('Blocked finished travel; see cache/a26/face')
