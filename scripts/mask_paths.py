"""Certified subsets of T04 from the assembled, neutral head.

Sweep the mask alone, then test the fitted face before the roof assembly.
Also retain the earlier alternate with the removable V-fin pulled clear. Keep the withdrawn pieces in the collision scene
at the end of their normal stroke. Never remove the inner frame to pass.
"""
import json
import sys
from pathlib import Path
from dataclasses import replace
from solid_mesh import np, solid
from mask_face import K10, K11, FRONT, OUT
from motion_check import CACHE, certify, digest, checked_scan
from assembly_review import assemble, routes
from installation import read_table


def prove(mode):
    doc = checked_scan(mode)
    tag = 'crest local -Y'
    groups, _ = assemble(mode, [r for r in read_table('Steps') if r['mode'] == mode], doc)
    from head_display import paths as fitted
    paths = {r[1]: r for r in routes(mode, groups) if r[1] in K10+K11+[tag]}
    demo=list(fitted(mode,groups,[0],lambda x:[0,x],face_first=True))
    paths.update((r[1],r) for r in demo)
    parts = {}
    for row in doc['parts']:
        if row['installed']:
            k = row['id']
            with np.load(CACHE/mode/(k+'.npz')) as f:
                parts[k] = solid(f['xyz'], f['triangles'])
    if paths[tag][3] != FRONT or paths[tag][-1].release:
        raise ValueError('Check the V-fin withdrawal first')
    if mode == 'Combined' and not {'Frame_07','Frame_08','Frame_14'} <= parts.keys():
        raise ValueError('Missing head geometry')

    measured = {}
    def sequence(name, order):
        placed = parts.copy()
        poses = {}
        result = []
        for label in order:
            step, _, unit, moving, _, samples, op = paths[label]
            travel = max(samples)
            # Only the moving set and its joint are reused. In particular,
            # ignore the lower jaw fixture of the original assembly step.
            if moving & poses.keys() or op.release or op.setup or getattr(op,'initial',()):
                raise ValueError('Review the assumed rigid path for '+label)
            # Only fixtures for stationary pieces are replaced, using the full
            # set of actual end poses accumulated above.
            op = replace(op, stationary=(), fixtures=())
            fixed = {k:v for k,v in placed.items() if k not in moving}
            counters = {}
            for k in sorted(moving):
                candidate = placed[k]
                xyz = candidate.to_mesh64().vert_properties[:, :3].copy()
                # The start is clear by induction from the reopened scan.
                counters[k] = dict(certify(k, candidate, xyz, fixed, op, 0., travel))
                placed[k] = op(candidate, travel)
                poses[k] = (label,travel)
            result.append(dict(path=label, step=step, travel=travel, units=unit,
                               moving=sorted(moving), obstacles=len(fixed), bounds=counters))
            print(mode, name, label, counters, flush=True)
        # Reverse in the exact opposite order. Each segment has the same
        # neighbours and traverses the same certified interval in reverse.
        residual = 0.
        for stage in reversed(result):
            op = paths[stage['path']][-1]
            for k in stage['moving']:
                home = op(placed[k], -stage['travel'])
                err = np.max(np.abs(home.to_mesh64().vert_properties[:,:3]
                                    -parts[k].to_mesh64().vert_properties[:,:3]))
                residual = max(residual, float(err))
        if residual > 1.e-8:
            raise ValueError('Home position mismatch')
        measured[name] = dict(outbound=result, return_error_BU=residual,
                              reverse=[item['path'] for item in reversed(result)])

    sequence('jaw_only', ['chin hinge'])
    sequence('face_first',[r[1] for r in demo])
    sequence('crest_parked', [tag]+K10+K11)
    if checked_scan(mode) != doc:
        raise RuntimeError('Scan changed')
    return dict(mode=mode, masters_sha256=doc['parts_sha256'], scene_sha256=doc['sha256'],
                installed=len(parts), script_sha256=digest(Path(__file__)), sequences=measured,
                full_cheek_path_with_crest_parked=True)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    for mode in (sys.argv[1:] or ['Armor', 'Combined']):
        if mode not in ('Armor','Combined'):
            raise SystemExit('Expected Armor or Combined')
        report = prove(mode)
        (OUT/(mode+'Paths.json')).write_text(json.dumps(report, indent=2, allow_nan=False)+'\n',
                                             encoding='utf8')
