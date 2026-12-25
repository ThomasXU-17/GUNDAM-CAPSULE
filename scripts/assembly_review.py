"""Map the print audit to the manual's subassemblies and sample rigid motions.

Run print_scan.py in Blender first. Only the three generated CSVs in
references/assembly and the ignored print_audit cache are written.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import csv
import json
import math

import print_audit as audit
from print_audit import np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'references/assembly'


def write_table(filename, rows):
    with (OUT / filename).open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def assemble(mode, steps, doc):
    """Each step consumes its inputs. A pair belongs to their first common assembly."""
    active, groups, introduced, together = {}, {}, {}, {}
    for row in steps:
        step = row['step']
        if step in groups:
            raise ValueError(f'Duplicate step {step}')
        group = set()
        for previous in row['join'].split():
            group.update(active.pop(previous))
        for part in row['parts'].split():
            if part in introduced:
                raise ValueError(f'Duplicate part {part} at {step}')
            introduced[part] = step
            group.add(part)
        if not group:
            raise ValueError(f'Empty assembly at {step}')
        groups[step] = active[step] = group
        for pair in combinations(sorted(group), 2):
            together.setdefault(pair, row)
    manifest = json.loads((ROOT / 'manifests' / f'{mode}.json').read_text(encoding='utf-8-sig'))
    expected = {p['id'] for p in manifest if p['installed']}
    scanned = {p['id'] for p in doc['parts'] if p['installed']}
    if len(active) != 1 or expected != scanned or expected != set(introduced):
        raise ValueError((mode, active.keys(), expected ^ scanned, expected ^ set(introduced)))
    contacts = []
    for pair in doc['pairs'] + [dict(a=a, b=b) for a, b in doc['surface_only']]:
        a, b = pair['a'], pair['b']
        stage = together[tuple(sorted((a, b)))]
        solid = 'intersection' in pair
        contacts.append(dict(mode=mode, step=stage['step'], pages=stage['pages'],
                             label=stage['label'], status='volume' if solid else 'surface_review',
                             a=a, b=b, step_a=introduced[a], step_b=introduced[b],
                             intersection_BU3=format(pair['intersection'], '.10g') if solid else '',
                             pct_smaller=format(pair['pct_smaller'], '.10g') if solid else ''))
    order = {s['step']: i for i, s in enumerate(steps)}
    contacts.sort(key=lambda p: order[p['step']])
    print(mode, len(expected), 'installed;', Counter(p['status'] for p in contacts), flush=True)
    return groups, contacts


def routes(mode, g):
    """Offsets from the saved pose. Angles and distances are probes, not specified travel."""
    vertical = [1.5, 1, .75, .6, .5, .4, .3, .25, .2, .15, .1, .05, .02, 0]
    def shift(v):
        return lambda m, t: m.translate(tuple(t * x for x in v))

    def swing(m, center, degrees):
        return m.translate(tuple(-x for x in center)).rotate((degrees, 0, 0)).translate(center)

    if mode in ('Armor', 'Frame', 'Combined'):
        step, head, body = {'Armor': ('A17', 'A09', 'A16'), 'Frame': ('F12', 'F11', 'F06'),
                            'Combined': ('M36', 'M35', 'M23')}[mode]
        yield step, 'head +Z', 'BU', g[head], g[body], vertical, shift((0, 0, 1))
    if mode == 'Cockpit':
        # Estimate the upright pose by aligning the wheel axle and the top block.
        angle = math.degrees(math.atan2(.513, 1.24 - .305))
        def upright(m, a):
            return swing(m, (0, .48, .52 + .305), a)
        yield 'C12', 'upright +Z', 'BU', g['C11'], g['C10'], [.4, .2, .1, .05, .02, 0], (
            lambda m, t: upright(m, angle).translate((0, 0, t)))
        yield 'C12', 'tilt +RX', 'deg', g['C11'], g['C10'], [angle, 25, 20, 15, 10, 5, 0], upright
        yield 'C13', 'airframe +Z', 'BU', g['C09'], g['C12'], vertical, shift((0, 0, 1))
    if mode != 'Combined':
        return
    yield 'M08', 'seat -Y', 'BU', g['M07'], g['M08'] - g['M07'], (
        0, .05, .1, .15, .2, .3, .4, .5, .6), shift((0, -1, 0))
    # hatch() rotates the local X pin at (0,.048,.025) by -90 degrees about X.
    # Side covers are still open. Omit them and keep only the center front panel.
    def door(m, angle):
        return swing(m, (0, -2.839 + .025, 4.425 - .048), -angle)

    center = g['M12'] | {'Armor_28', 'Armor_34'}
    yield 'M14', 'door -RX', 'deg', {'Cockpit_17'}, center, range(90, -1, -5), door
    for side, sign in [('L', 1), ('R', -1)]:
        pair = {f'Armor_07_{side}', f'Frame_01_{side}'}
        yield 'M23', f'shoulder {side} outward', 'BU', pair, g['M21'], (
            1.5, 1.2, 1, .85, .7, .55, .4, .3, .2, .1, .05, 0), shift((sign, 0, 0))
    settings = json.loads((ROOT / 'configs/model.json').read_text(encoding='utf-8-sig'))
    pitch = math.radians(settings['head_pitch_deg'][mode])
    yield 'M35', 'crest local -Y', 'BU', g['M34'], g['M33'], vertical, (
        shift((0, -math.cos(pitch), -math.sin(pitch))))


def sample(mode, groups, doc):
    volumes = {p['id']: p['solid_volume'] for p in doc['parts']}
    solids = {}

    def body(key):
        if key not in solids:
            with np.load(audit.CACHE / mode / (key + '.npz')) as z:
                _, components = audit.inspect_arrays(z['xyz'], z['triangles'], z['crossings'])
            solid = audit.union(components)
            if solid is None or not math.isclose(solid.volume(), volumes[key], abs_tol=1.e-9):
                raise ValueError(f'Invalid solid for {mode} {key}')
            solids[key] = solid
        return solids[key]

    rows = []
    for step, name, unit, moving, fixed, offsets, transform in routes(mode, groups):
        if not moving or not fixed or moving & fixed or not (moving | fixed) <= groups[step]:
            raise ValueError((mode, step, name))
        bounds = {b: body(b).bounding_box() for b in sorted(fixed)}
        for offset in offsets:
            hits = []
            for a in sorted(moving):
                moved = transform(body(a), offset)
                box = moved.bounding_box()
                for b, target in bounds.items():
                    if any(box[d+3] <= target[d] or target[d+3] <= box[d] for d in range(3)):
                        continue
                    volume = audit.collision(moved, body(b))
                    if volume > audit.VOLUME:
                        hits.append((volume, a, b))
            hits.sort(reverse=True)
            if offset == 0 and name != 'upright +Z':
                expected = {frozenset([p['a'], p['b']]) for p in doc['pairs']
                            if (p['a'] in moving and p['b'] in fixed)
                            or (p['b'] in moving and p['a'] in fixed)}
                actual = {frozenset([a, b]) for v, a, b in hits}
                if expected != actual:
                    raise ValueError((mode, name, 'final pose', expected ^ actual))
            rows.append(dict(mode=mode, step=step, path=name, offset=format(offset, '.8g'),
                             unit=unit, moving_count=len(moving), fixed_count=len(fixed),
                             hit_count=len(hits), max_pair_BU3=format(hits[0][0], '.10g') if hits else '0',
                             moving_fixed_BU3=' | '.join(f'{a}/{b} {v:.9g}' for v, a, b in hits)))
    return rows


def separation(mode, groups):
    """Witness directions for suspected missing connections, using even open islands.

    A positive projected distance proves separation. A zero lower bound is
    inconclusive. Oblique axes were selected from the baseline convex hulls.
    """
    checks = {
        'Armor': [
            ('A16', 'Armor_32', 'Armor_07_R', (0, 1, 0)),
            ('A16', 'Armor_33', 'Armor_07_L', (0, 1, 0)),
        ],
        'Combined': [
            ('M04', 'Armor_24', 'Cockpit_22_R', (0, 0, 1)),
            ('M04', 'Armor_25', 'Cockpit_22_L', (0, 0, 1)),
            ('M08', 'Cockpit_02_C', 'Cockpit_14', (0, 1, 0)),
            ('M08', 'Cockpit_02_D', 'Cockpit_14', (0, 1, 0)),
            ('M25', 'Armor_01_D', 'Armor_02_A', (0, 0, 1)),
            ('M30', 'Armor_09', 'Frame_07', (.1053, .6112, -.7845)),
            ('M30', 'Armor_10', 'Frame_08', (-.1053, .6112, -.7845)),
        ],
    }
    for step, a, b, axis in checks.get(mode, []):
        if not {a, b} <= groups[step]:
            raise ValueError((mode, step, a, b))
        normal = np.array(axis) / np.linalg.norm(axis)
        with np.load(audit.CACHE / mode / (a + '.npz')) as z:
            high = (z['xyz'] @ normal).max()
        with np.load(audit.CACHE / mode / (b + '.npz')) as z:
            low = (z['xyz'] @ normal).min()
        yield dict(mode=mode, step=step, a=a, b=b, axis=' '.join(map(str, axis)),
                   max_a_BU=format(high, '.10g'), min_b_BU=format(low, '.10g'),
                   lower_bound_BU=format(max(0, low - high), '.10g'))


def main():
    with (OUT / 'Steps.csv').open(encoding='utf-8-sig', newline='') as stream:
        steps = list(csv.DictReader(stream))
    modes = json.loads((ROOT / 'configs/model.json').read_text(encoding='utf-8-sig'))['modes']
    if set(modes) != {s['mode'] for s in steps}:
        raise ValueError('Unexpected or missing assembly in Steps.csv')
    pairs, paths, gaps, standalone = [], [], [], {}
    for mode in modes:
        doc = audit.audit(mode, standalone)
        groups, contacts = assemble(mode, [s for s in steps if s['mode'] == mode], doc)
        pairs.extend(contacts)
        paths.extend(sample(mode, groups, doc))
        gaps.extend(separation(mode, groups))
    write_table('PairsByStep.csv', pairs)
    write_table('Paths.csv', paths)
    write_table('Gaps.csv', gaps)
    print(len(steps), 'steps,', len(pairs), 'records,', len(paths), 'samples,', len(gaps), 'gap tests')


if __name__ == '__main__':
    main()
