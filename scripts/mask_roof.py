"""T03 / K07–08. Diagnose the display motions around the Armor 26 bearing.

Run python -B scripts/mask_roof.py after the full Blender verify.py scan.
Coordinates in the report are local to the untilted head, in BU. Only the
moving pair is tested at each step. A blocked first step does not make a
later virtual pose physically reachable. No checkpoint or report is edited.
"""
import csv
import json
import os
from math import radians

if __name__ == '__main__':
    for variable in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'):
        os.environ[variable] = '1'

from solid_mesh import ROOT, Manifold, np, solid
from motion_check import CACHE, checked_scan, digest, gap_box, RESERVE
from placements import at, head, translate, turn
from hinges import CROWN
from guide_ranges import interval_check, frozen

OUT = ROOT / 'cache/a26/roof'
POST, LEFT, RIGHT = BEARINGS = ('Armor_26', 'Armor_02_A', 'Armor_02_A_R')
LID, CAP, SENSOR = 'Armor_02_B', 'Armor_02_C', 'Frame_13'
FOREHEAD = (0., -1.312, 2.80)  # armor_head.crown forward lugs, hypothesized axis
OPEN, PRESS, RISE, PULL = 90., 45., .30, .30
EPS = 1.e-9


def lid(q):
    return at(CROWN, CROWN, turn(0, -radians(q)))


def tilt(q):
    return at(FOREHEAD, FOREHEAD, turn(0, radians(q)))


def pull(q):
    return translate(y=-q)


def raise_sensor(q):
    return translate(z=q)


def moved(obj, pose):
    return obj.transform(pose[:3])


def read_scene(mode):
    data = checked_scan(mode)
    t = head(mode)
    shapes = {}
    for entry in data['parts']:
        if entry['installed']:
            k = entry['id']
            with np.load(CACHE / mode / (k + '.npz')) as z:
                v = (z['xyz'] - t[:3, 3]) @ t[:3, :3]
                shapes[k] = solid(v, z['triangles'])
    return shapes, dict(mm_per_BU=data['mm_per_bu'], scene_sha256=data['sha256'],
                        parts_sha256=data['parts_sha256'], installed=len(shapes),
                        head_to_world=t.tolist(), sensor_installed=SENSOR in shapes)


def separation(a, b, cap):
    """A capped gap is a lower bound only. Detect complete containment too."""
    u, v = a.bounding_box(), b.bounding_box()
    if gap_box(u, v) >= cap:
        return cap
    gap = a.min_gap(b, cap)
    if not np.isfinite(gap):
        raise ValueError('Non-finite separation')
    def encloses(i, j):
        return all(i[k] <= j[k] and i[k+3] >= j[k+3] for k in range(3))
    if gap <= EPS or ((encloses(u, v) or encloses(v, u)) and not (a ^ b).is_empty()):
        return 0.
    return gap


def measured(a, b, upper=None):
    """Only request a long-range distance if it could improve a minimum."""
    if upper is not None:
        return separation(a, b, max(.002, upper + EPS))
    for cap in (.002, .012, .08, .45, 1.5, 5.):
        distance = separation(a, b, cap)
        if distance < cap:
            return distance
    raise ValueError('Unexpected separation exceeding head envelope')


def transition(moving, fixed, k, bracket, stop):
    """Refine the first sampled clear/hit transition, not a continuous proof."""
    lo, hi = bracket
    if lo != hi:
        while (hi - lo) > stop * 1.e-7:
            mid = (lo + hi)/2
            if separation(moving(mid), fixed[k], .0001) == 0.:
                hi = mid
            else:
                lo = mid
    # A separate, slightly deeper witness avoids a vanishing intersection
    # being rounded away by the Boolean kernel at first surface contact.
    q = min(bracket[1], hi + stop * 1.e-5)
    hit = moving(q) ^ fixed[k]
    return dict(obstacle=k, bracket=[lo, hi], witness=q,
                overlap_BU3=hit.volume(),
                overlap_box_BU=None if hit.is_empty() else hit.bounding_box())


def sweep(scene, key, matrix, stop, step, unit, *, focus=BEARINGS):
    """Sample the whole assembly, refining onset and recording local minima."""
    body = scene[key]
    fixed = {k:v for k,v in scene.items() if k != key}
    watch = [k for k in focus if k in fixed]
    def moving(q):
        return moved(body, matrix(q))
    small = (.025,.05,.1,.15,.2,.25,.5,1.) if unit == 'deg' else (
        .00025,.00050,.00065,.00075,.001,.002,.005,.010)
    grid = sorted(set(np.linspace(0., stop, round(stop/step)+1).tolist()) | set(small))
    minima, first, samples = {}, {}, []
    previous = 0.
    for q in grid:
        item = moving(q)
        hits = []
        for k, other in fixed.items():
            old = minima.get(k)
            # All obstacles are searched for contact. Protected parts also
            # receive an uncensored minimum even if far outside the near band.
            limit = old[0] if old else None
            gap = measured(item, other, limit) if k in watch else separation(item, other, .002)
            if gap == 0:
                hits.append(k)
                first.setdefault(k, [previous, q])
            if (k in watch or gap < .002) and (old is None or gap < old[0]):
                minima[k] = [gap, q]
        samples.append([q, hits])
        previous = q
    initial = min((b[1] for b in first.values()), default=None)
    onsets = [transition(moving, fixed, k, bracket, stop)
              for k, bracket in first.items() if k in watch or bracket[1] == initial]
    onsets.sort(key=lambda rec: rec['bracket'][1])
    # Each independent transform reverses exactly, so the same sampled
    # poses and obstructions are visited in reverse, including the endpoints.
    backward = next(([q, ks] for q,ks in reversed(samples) if ks), None)
    relative = matrix(stop) @ np.linalg.inv(matrix(0))
    v = np.asarray(body.to_mesh64().vert_properties[:, :3])
    inv = np.linalg.inv(relative)
    start = v @ matrix(0)[:3,:3].T + matrix(0)[:3,3]
    end = v @ matrix(stop)[:3,:3].T + matrix(stop)[:3,3]
    error = np.linalg.norm(end @ inv[:3,:3].T + inv[:3,3] - start, axis=1).max()
    print(key, stop, unit, 'first', onsets[0] if onsets else None, flush=True)
    return dict(moving=key, unit=unit, range=[0., stop], first_refined=onsets,
                near_minimum_BU_and_pose=minima, first_sample_brackets=first,
                return_first_sample=backward, reverse_transform_error_BU=float(error),
                sampled_pairs_clear=not first, poses_and_hits=samples)


def block(x, y, z):
    return Manifold.cube((2*x, y[1]-y[0], z[1]-z[0])).translate((-x, y[0], z[0]))


def lid_relief(scene):
    """Counterfactual reliefs under the two lug tracks and the rear lamp.

    Rectangles only localize the problem for the next modeling pass. They
    do not preserve the look or guarantee thickness, restraint or retention.
    """
    bands = ((1.470,1.690), (1.840,2.260))
    slots = block(.381, *bands) - block(.280, *bands)
    rear = (slots + block(.381, (1.650,1.690), (1.850,2.025))
            + block(.381, (1.575,1.690), (2.200,2.260)))
    side = block(.381, (1.44,1.60), (2.02,2.52))
    result = {}
    for k, tool in [('Armor_03',side),('Armor_04',side),('Armor_01_C',rear)]:
        relieved = scene[k] - tool
        low, q = min((measured(moved(scene[LID], lid(i)), relieved, .008),i)
                     for i in range(91))
        result[k] = dict(loss_percent=100*(1-relieved.volume()/scene[k].volume()),
                         single_body=len(relieved.decompose()) == 1,
                         minimum_BU=min(low,.008), censored=low>=.008, at_deg=q,
                         removed_bounds_BU=(scene[k] ^ tool).bounding_box())
    return dict(only_modified_neighbors=result, step_deg=1., range_deg=[0,90],
                note='Temporary relief witness. Other interfaces and strength not retested.')


def reclose(scene):
    """Compare return to the design datum with F13 deliberately left proud.

    M24 p.25 shows the back of the sensor sitting high. A uniform high
    position here isolates the consequence, not the hidden cause.
    """
    shell = scene[LID]
    v = np.asarray(shell.to_mesh64().vert_properties)[:, :3]
    lip = v[np.argmin(np.linalg.norm(v-[0.,-1.19,3.583],axis=1))]
    result = dict(lip_datum_BU=lip.tolist(), cap_seam_at_rest_BU=measured(shell,scene[CAP]),
                  cover_to_sensor_trials=[])
    if SENSOR not in scene:
        return result
    for rise in (0., .030, RISE):
        target = moved(scene[SENSOR], raise_sensor(rise))
        def closing(travel):
            return moved(shell, lid(OPEN-travel))
        trial = dict(rise_BU=rise, closed_gap_BU=measured(shell,target),
                     closed_overlap_BU3=(shell ^ target).volume())
        for travel in range(1,91):
            if separation(closing(travel),target,.002) == 0:
                contact = transition(closing, {SENSOR:target}, SENSOR,
                                     (travel-1.,float(travel)), OPEN)
                angle = OPEN-contact['bracket'][1]
                t = lid(angle)
                trial.update(contact_from_open_deg=contact, residual_lid_angle_deg=angle,
                             lip_lift_BU=float((t[:3,:3]@lip+t[:3,3]-lip)[2]))
                break
        else:
            trial.update(residual_lid_angle_deg=0., lip_lift_BU=0.)
        result['cover_to_sensor_trials'].append(trial)
    return result


def test_insert(scene):
    """Temporary central slider from scanned F13. Keep the side pins fixed."""
    original = scene[SENSOR]
    # Limit width at the inner faces of the paired 0.161-radius bearings.
    # Keep a narrow, single-sided running gap. No latch or spring is assumed.
    span = (-1.14, 1.10)
    cap = original ^ block(.115, span, (2.603, 3.20))
    stem = block(.066, (-.127,.038), (2.130, 2.700))
    socket = block(.069, (-.130,.041), (2.120, 2.655))
    fixed = original - block(.118, span, (2.600, 3.60)) - socket
    mover = cap + stem
    if any(len(p.decompose()) != 1 or p.volume() <= 0 for p in (mover, fixed)):
        raise ValueError('The temporary split no longer has two single solids')
    # Verify a complete surrounding land along the retained length, not
    # simply the intersection of the Z ranges of the post and socket.
    land = block(.072, (-.133,.044), (2.130+RISE, 2.600)) - socket
    uncovered = (land - fixed).volume()
    # Entire stroke enclosed by this upper prism and a prismatic post.
    upper = block(.115, span, (2.603, 3.20+RISE))
    column = block(.066, (-.127,.038), (2.130, 2.700+RISE))
    envelope = upper + column
    near = {}
    for k, other in scene.items():
        obj = fixed if k == SENSOR else other
        gap = separation(envelope, obj, .012)
        if k in BEARINGS or gap < .012:
            near['socket' if k == SENSOR else k] = measured(envelope, obj)
    probe = {**scene, SENSOR:mover, 'temporary_socket':fixed}
    trial = sweep(probe, SENSOR, raise_sensor, RISE, .03, 'BU',
                  focus=(*BEARINGS,'temporary_socket'))
    result = dict(upper_box_BU=upper.bounding_box(), stem_sweep_BU=column.bounding_box(),
                  socket_box_BU=socket.bounding_box(), near_sweep_gaps_BU=near,
                  moving_volume_BU3=mover.volume(), fixed_volume_BU3=fixed.volume(),
                  guide_length_raised_BU=2.600-2.130-RISE, uncovered_land_BU3=uncovered,
                  envelope_clear=min(near.values()) > RESERVE and abs(uncovered)<1.e-10,
                  trial=trial)
    if LEFT in scene:
        # Find the inner X limit for a full rectangular corridor at these Y,Z.
        clip = block(.5, span, (2.603, 3.20+RISE))
        result['arch_inner_x_BU'] = [(scene[LEFT] ^ clip).bounding_box()[0],
                                     (scene[RIGHT] ^ clip).bounding_box()[3]]
        closed_lid = moved(scene[LID], np.linalg.inv(lid(OPEN)))
        result['closed_lid_gap_lowered_BU'] = measured(closed_lid, mover)
        result['closed_lid_gap_raised_BU'] = measured(closed_lid, moved(mover,raise_sensor(RISE)))
    return result


def cap_candidate(opened):
    # A removable cap shifted along the assembly axis, then rotated about
    # a *translated* lug. This is a clearance trial, not a captured hinge.
    slide = sweep(opened, CAP, pull, PULL, .015, 'BU')
    shifted = lambda q: pull(PULL) @ tilt(q)
    press = sweep(opened, CAP, shifted, PRESS, 2.5, 'deg')
    proof = {}
    if all(not set(row['first_sample_brackets']).intersection(BEARINGS)
           for row in (slide, press)):
        v = opened[CAP].to_mesh64().vert_properties[:, :3]
        radius = np.linalg.norm((v - FOREHEAD)[:,1:], axis=1).max()
        for name, mat, stop, speed in [('slide', pull, PULL, PULL),
                                      ('press', shifted, PRESS, radians(PRESS)*radius)]:
            curves = {k:frozen(opened[k]) for k in BEARINGS}
            curves[CAP] = speed, lambda t:moved(opened[CAP], mat(stop*t))
            proof[name] = dict(interval_check(name, curves, [(CAP,k) for k in BEARINGS]))
    return dict(slide=slide, press=press, interval_checks_only_against_bearings=proof)


def mode_report(mode):
    objects, info = read_scene(mode)
    out = dict(scene=info)
    if LID in objects:
        out['open_lid'] = sweep(objects, LID, lid, OPEN, 3., 'deg')
        out['temporary_lid_relief'] = lid_relief(objects)
        out['isolated_reclosure'] = reclose(objects)
        opened = {**objects, LID:moved(objects[LID], lid(OPEN))}
        out['press_cap'] = sweep(opened, CAP, tilt, PRESS, 2.5, 'deg')
        out['pull_then_press'] = cap_candidate(opened)
        objects = {**opened, CAP:moved(opened[CAP], tilt(PRESS))}
    if SENSOR in objects:
        out['whole_sensor'] = sweep(objects, SENSOR, raise_sensor, RISE, .015, 'BU',
                                    focus=(*BEARINGS,'Frame_07','Frame_08'))
        out['central_slider'] = test_insert(objects)
    return out


def summary(result):
    lines = ['# T03 · K07 and K08', '',
             'Diagnostic sweeps of the finished assemblies in head-local coordinates.',
             'The installed path is blocked. Later poses are virtual clearance tests.',
             'Reverse motion retraces the samples. Zero pose error does not imply a physical reset.',
             '', 'Distances are BU. First hits are refined sampled transitions.',
             'Only the pre-slid cap against the three bearing parts uses interval checks.',
             'The temporary slider has a separate conservative swept-box test.', '']
    for mode in ('Combined','Frame','Armor'):
        rec = result[mode]
        lines += ['## '+mode, '', 'F13 installed = '+str(rec['scene']['sensor_installed']),
                  '', '| Phase | First obstruction | A26 | A02_A | A02_A_R |',
                  '| --- | --- | ---: | ---: | ---: |']
        phases = []
        if 'open_lid' in rec:
            phases += [('Roof open',rec['open_lid']), ('Cap press',rec['press_cap']),
                       ('Cap slide',rec['pull_then_press']['slide']),
                       ('Press after slide',rec['pull_then_press']['press'])]
        if 'whole_sensor' in rec:
            phases += [('Whole sensor',rec['whole_sensor']),
                       ('Temporary insert',rec['central_slider']['trial'])]
        for label, row in phases:
            hit = row['first_refined']
            first = ('None sampled' if not hit else
                     f"{hit[0]['obstacle']} at {hit[0]['bracket'][1]:.8g} {row['unit']}")
            gaps = row['near_minimum_BU_and_pose']
            values = [f'{gaps[k][0]:.8f}' if k in gaps else '—' for k in BEARINGS]
            lines.append('| '+' | '.join([label, first, *values])+' |')
        lines.append('')
    return '\n'.join(lines)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with (ROOT/'references/data/observations/video/Frames.csv').open(encoding='utf-8-sig') as f:
        sources = [r['file'] for r in csv.DictReader(f) if r['card'] in ('K07','K08')]
    result = dict(test='T03 sensor and covers only', frames=sources,
                  manual=['A01 p3','F08 pp6-7','M24 pp24-25','M35-36 pp37-39'],
                  assumptions=dict(head_axes='X left, -Y forward, +Z up',
                                   roof_minus_X_BU=CROWN, cap_plus_X_BU=FOREHEAD,
                                   rise_local_Z_BU=RISE, pull_local_minus_Y_BU=PULL),
                  script_sha256=digest(ROOT/'scripts/mask_roof.py'),
                  notes=['All stages are diagnostic. A blocked pose is not reachable.',
                         'The crown uses the assembly axle. Cap pivot and stroke are hypotheses.',
                         'The return follows the exact reverse pose grid. No measured springback.',
                         'Contacts use sampled poses plus local bisection, not certified limits.',
                         'Other neighbors are listed below 0.002 BU. Protected minima are uncapped.',
                         'The slider envelope is conditional on cleared covers in Combined.'])
    for mode in ('Combined','Frame','Armor'):
        result[mode] = mode_report(mode)
        (OUT/(mode+'.json')).write_text(json.dumps(result[mode], indent=2, allow_nan=False)
                                        +'\n', encoding='utf8')
    if any(result[m]['scene']['parts_sha256'] != digest(ROOT/'assets/Parts.blend')
           for m in ('Combined','Frame','Armor')):
        raise ValueError('Shared library changed during test')
    (OUT/'T03.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n',
                                encoding='utf8')
    (OUT/'T03.md').write_text(summary(result), encoding='utf8')


if __name__ == '__main__':
    main()
