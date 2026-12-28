# SPDX-License-Identifier: GPL-3.0-or-later
"""Check the two crests on the reopened Frame and Combined meshes (p. 6, 29, 37).

python -B scripts/crest_check.py --baseline cache/review_v0311/old [--write]
The other snapshot needs the same four print scans as logic_delta.py.
"""
import argparse
from hashlib import sha256
import json
from math import cos, radians, sin
from pathlib import Path

from logic_delta import MODES, read_library
from motion_check import checked_scan
from placements import head, frame
from solid_mesh import ROOT, np, solid

OUT = ROOT/'references/data/engineering/revision0311'
PAIRS = (('Frame_10', 'Armor_15', -1), ('Frame_11', 'Armor_16', 1))
INNER = {r[0] for r in PAIRS}
CAMERAS = {'front': (0., 0.), 'head': (0., -9.5),
           'oblique': (62.33, 2.76), 'opposite': (-62.33, 2.76)}


def read(path):
    return json.loads(path.read_bytes())


def provenance(root):
    parts = read(root/'manifests/Parts.json')
    scenes = read(root/'manifests/assets.json')
    ref = {s['scene']: s['sha256'] for s in scenes}
    if set(ref) != set(MODES) or any(s['parts_sha256'] != parts['sha256'] for s in scenes):
        raise ValueError('Mixed checkpoint versions')
    for mode, digest in ref.items():
        if digest != sha256((root/'checkpoints'/f'{mode}.blend').read_bytes()).hexdigest():
            raise ValueError('Stale scene '+mode)
    prep = root/'references/data/engineering/assembly/Preparation.json'
    return dict(library=parts['sha256'], scenes=ref,
                preparation=sha256(prep.read_bytes().replace(b'\r\n', b'\n')).hexdigest())


def mesh(root, mode, name):
    with np.load(root/'cache/print_audit'/mode/(name+'.npz')) as z:
        return solid(z['xyz'], z['triangles'])


def projection(azimuth, elevation):
    a, e = radians(azimuth), radians(elevation)
    return np.array([[cos(a), sin(a), 0, 0],
                     [-sin(e)*sin(a), sin(e)*cos(a), cos(e), 0],
                     [cos(e)*sin(a), -cos(e)*cos(a), sin(e), 0]])


def silhouette(inner, outer):
    """Only compare corresponding fins. Never mask the result with the helmet."""
    result = {}
    for view, angles in CAMERAS.items():
        camera = projection(*angles)
        black = inner.transform(camera).project()
        white = outer.transform(camera).project()
        remainder = black-white
        # Cover distance in image-plane BU, including any separated second point.
        lo, hi = 0., 1.5
        if remainder.is_empty():
            hi = 0.
        else:
            for _ in range(17):
                mid = (lo+hi)*.5
                if (black-white.offset(mid, quality=48)).is_empty():
                    hi = mid
                else:
                    lo = mid
        result[view] = dict(uncovered_percent=round(100*remainder.area()/black.area(), 4),
                            cover_radius_BU=round(hi, 6))
    return result


def dimensions(root, key, mate, sign):
    # The roots key into different sockets. Inspect exposed spans separately.
    ihead = np.linalg.inv(head('Combined'))[:3]
    black = mesh(root, 'Combined', key)
    white = mesh(root, 'Combined', mate)
    b = black.transform(ihead)
    w = white.transform(ihead)
    def outer(body):
        return body.trim_by_plane((sign, 0., 0.), .46)

    def tip(body):
        x0, _, _, x1, _, z = body.bounding_box()
        return [round(x0 if sign < 0 else x1, 6), round(z, 6)]
    at_rest = silhouette(outer(black), white)
    # Sample M35 along the local -Y insertion line. This is a service
    # displacement, not an inferred travel stop or a second seated pose.
    axis = -head('Combined')[:3, 1]
    moved = white.translate(axis*.62)
    away = silhouette(outer(black), moved)
    return dict(inner=key, outer=mate, inner_tip_xz_BU=tip(b), outer_tip_xz_BU=tip(w),
                rest=at_rest, withdrawn_062=away['oblique'],
                paired_gap_BU=round(b.min_gap(w, .1), 9),
                blade_gap_BU=round(outer(b).min_gap(outer(w), .1), 9))


def foot(root, mode, name, sign):
    # Preserve the old shoulder and both bosses. Compare in the F09 datum
    # rather than the new bounding-box centres stored as object origins.
    angle = radians(22 if sign < 0 else 19)
    axis = np.array([sign*cos(angle), 0., sin(angle)])
    origin = np.array([sign*.220, -1.4525, 2.015])
    body = mesh(root, mode, name).transform(np.linalg.inv(frame(mode)[name])[:3])
    return body.trim_by_plane(-axis, -axis@origin-.153)


def withdrawal():
    """T04/T16. Leave the full kit in place, including the stowed face."""
    from assembly_review import assemble, routes
    from installation import read_table
    from motion_check import RESERVE, certify

    mode = 'Combined'
    doc = checked_scan(mode)
    steps = [r for r in read_table('Steps') if r['mode'] == mode]
    groups, _ = assemble(mode, steps, doc)
    path, = [r for r in routes(mode, groups) if r[1] == 'crest local -Y']
    step, _, _, moving, _, offsets, op = path
    if (step != 'M35' or moving != {f'Armor_{i}' for i in range(12, 17)}
            or op.release or op.fixtures or op.setup or op.initial or op.stationary):
        raise ValueError('Revisit the M35 key path')
    parts = {r['id']: mesh(ROOT, mode, r['id']) for r in doc['parts'] if r['installed']}
    fixed = {k: b for k, b in parts.items() if k not in moving}
    travel = max(offsets)
    counts = {}
    residual = 0.
    for key in sorted(moving):
        body = parts[key]
        xyz = body.to_mesh64().vert_properties[:, :3].copy()
        counts[key] = dict(certify(key, body, xyz, fixed, op, 0., travel))
        home = op(op(body, travel), -travel).to_mesh64().vert_properties[:, :3]
        residual = max(residual, float(np.max(np.abs(home-xyz))))
    if residual > 1.e-8:
        raise ValueError('Failed to reseat A12–16')
    key_gaps = []
    for shift in (0., .06, .15, .62, travel):
        key = op(parts['Armor_12'], shift)
        key_gaps.append(dict(shift_BU=shift, **{
            k: round(key.min_gap(parts[k], 3.), 8) for k in ('Frame_09', 'Frame_12')}))
    return dict(travel_BU=travel, stationary=len(fixed), reserve_BU=RESERVE, counts=counts,
                return_error_BU=residual, key_gaps_BU=key_gaps)


def check(baseline):
    old, _, _, scale = read_library(baseline, None)
    new, _, _, current = read_library(ROOT, None)
    changes = {k for k in new if old.get(k) != new[k]}
    if changes != INNER or old.keys() != new.keys() or scale != current:
        raise ValueError(('Unreviewed master or scale change', changes))
    for mode in MODES:
        checked_scan(mode)
        def rows(root):
            return {r['id']: r for r in read(root/'manifests'/(mode+'.json'))}
        a, b = rows(baseline), rows(ROOT)
        affected = INNER if mode in ('Frame', 'Combined') else set()
        if a.keys() != b.keys() or {k for k in a if a[k] != b[k]} != affected:
            raise ValueError('Unexpected instances in '+mode)

    results = []
    for key, mate, sign in PAIRS:
        before = dimensions(baseline, key, mate, sign)
        after = dimensions(ROOT, key, mate, sign)
        for view in CAMERAS:
            limit = .001 if view in ('front', 'head') else .065
            if after['rest'][view]['cover_radius_BU'] > limit:
                raise ValueError((key, view, after['rest'][view]))
        if (after['withdrawn_062']['uncovered_percent'] < 80 or
                min(after['paired_gap_BU'], after['blade_gap_BU']) < .0001):
            raise ValueError(('Unseated separation or installed clearance', key))
        seats = {}
        for mode in ('Frame', 'Combined'):
            a, b = [foot(root, mode, key, sign) for root in (baseline, ROOT)]
            diff = (a-b).volume()+(b-a).volume()
            gap = mesh(ROOT, mode, key).min_gap(mesh(ROOT, mode, 'Frame_09'), .01)
            if abs(diff) > 1.e-7 or not .0001 < gap < .002:
                raise ValueError((mode, key, diff, gap))
            seats[mode] = dict(foot_change_BU3=round(diff, 11), seat_gap_BU=round(gap, 9))
        results.append(dict(before=before, after=after, seats=seats))
    return dict(baseline=provenance(baseline), current=provenance(ROOT), mm_per_BU=scale,
                withdrawal=withdrawal(),
                versions=['v0.3.10', 'v0.3.11'], cameras=CAMERAS, blades=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    data = check(args.baseline)
    path = OUT/'Fit.json'
    if args.write:
        path.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n', encoding='utf8', newline='\n')
    elif read(path) != json.loads(json.dumps(data)):
        raise ValueError('Recheck the crest measurements')
    for case in data['blades']:
        a = case['after']
        print(a['inner'], a['outer'], a['rest'], a['paired_gap_BU'], a['blade_gap_BU'])


if __name__ == '__main__':
    main()
