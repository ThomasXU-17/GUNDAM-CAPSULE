"""T03 design-space test. The forehead window here is a temporary volume.

The lower casting of the real A02_C cannot follow the presumed rotation.
Test how much of its existing envelope could turn without changing A26,
either bearing, the V-fin base, or the sensor in its parked position.
This does not create a hinge, change the master or prove the roof can open.
"""
import json
from itertools import product

from solid_mesh import ROOT, Manifold, np, solid
from assembly_review import Joint
from motion_check import checked_scan, certify, gap_box, CACHE, RESERVE
from dimensions import resolve
from hinges import CROWN
from placements import head

PIVOT = (0., -1.312, 2.80)  # Axis of the existing silver boss. Motion inferred.
TURN = Joint(PIVOT, (1., 0., 0.))
STOP = 50.  # Design probe, not a limit from the video.
FRONT = 'Armor_02_C'
ROOF = 'Armor_02_B'
POST = 'Armor_26'
BEARINGS = ('Armor_02_A', 'Armor_02_A_R')


def measure(mode):
    checked_scan(mode)
    datum = np.linalg.inv(head(mode))
    scale = resolve()
    members = json.loads((ROOT / 'manifests' / (mode+'.json')).read_bytes())

    def geometry(key):
        with np.load(CACHE / mode / (key+'.npz')) as a:
            return a['xyz'] @ datum[:3, :3].T + datum[:3, 3], a['triangles']

    stock = solid(*geometry(FRONT))
    window = stock.trim_by_plane((0, 0, 1), 3.01) ^ Manifold.cube((.46, 6., 8.), True)
    if window.is_empty() or len(window.decompose()) != 1:
        raise ValueError('Window is no longer a single volume')
    vertices = window.to_mesh64().vert_properties[:, :3].copy()
    samples = [TURN(window, float(a)) for a in np.linspace(0., STOP, 21)]
    # Carve clearance only on this in-memory mock-up. Discard detached
    # offcuts and explicitly report them. The test below bounds the arc
    # independently of the sampling used to generate this relief.
    hull = Manifold.batch_hull(samples)
    cutter = Manifold.batch_hull([hull.translate(v) for v in product((-.003, .003), repeat=3)])
    base, *offcuts = sorted((stock-cutter).decompose(), key=lambda v: -v.volume())
    fixed = {'trial_base': base}
    focus = {POST, *BEARINGS, 'Armor_14', ROOF}
    if mode == 'Combined':
        focus.add('Frame_13')
    # The ball enclosing all moving points is invariant under this rotation.
    radius = np.linalg.norm(vertices-PIVOT, axis=1).max()
    box = (*np.subtract(PIVOT, radius), *np.add(PIVOT, radius))
    for row in members:
        key = row['id']
        if not row['installed'] or key == FRONT:
            continue
        v, f = geometry(key)
        if key in focus or gap_box(box, (*v.min(axis=0), *v.max(axis=0))) <= RESERVE:
            fixed[key] = solid(v, f)
    if not focus <= fixed.keys():
        raise ValueError('Missing forehead neighbour')
    result = {}
    for label in ('closed', 'hypothetically_open'):
        if label == 'hypothetically_open':
            fixed[ROOF] = Joint(CROWN, (-1., 0., 0.))(fixed[ROOF], 90.)
        # Only the moving window is tested here. Static lid conflicts on
        # its own opening path are tested separately by mask_roof.py.
        if any(not (window ^ obj).is_empty() for obj in fixed.values()):
            raise ValueError('Invalid starting pose for the window')
        proof = certify(FRONT, window, vertices, fixed, TURN, 0., STOP)
        gaps = {}
        for key in sorted(focus | {'trial_base'}):
            values = [s.min_gap(fixed[key], 1.) for s in samples]
            if min(values) <= RESERVE:
                raise ValueError('Window intersects '+key)
            gaps[key] = dict(min_mm=scale.mm(min(values)), at_deg=values.index(min(values))*STOP/20,
                             capped_at_mm=scale.mm(1.))
        result[label] = dict(intervals=proof['intervals'], queries=proof['queries'],
                             samples=len(samples), sampled_gaps=gaps)
    returned = TURN(samples[-1], -STOP).to_mesh64().vert_properties[:, :3]
    residual = float(np.max(np.abs(returned-vertices)))
    if residual > 1.e-8:
        raise ValueError('Window did not return to its initial pose')
    return dict(lid_states=result, cycle_residual_BU=residual,
                temporary_window_BU3=window.volume(), temporary_base_BU3=base.volume(),
                detached_cutoffs_BU3=[s.volume() for s in offcuts])


if __name__ == '__main__':
    trial = dict(kind='temporary clearance only', pivot_BU=PIVOT, rotation_deg=STOP,
                 mm_per_bu=resolve().mm_per_bu, sensor='parked',
                 modes={mode: measure(mode) for mode in ('Armor', 'Combined')})
    output = ROOT/'cache/a26/window/Window.json'
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(json.dumps(trial, indent=2, allow_nan=False)+'\n', encoding='utf8')
    print('T03 window sweep clear on temporary solids only', output)
