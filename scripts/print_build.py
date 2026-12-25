"""Rebuild and audit an isolated print trial. Optional STLs are for slicing tests only."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import struct
import subprocess
import tempfile

from dimensions import resolve

ROOT = Path(__file__).resolve().parents[1]
DEFECTS = ('open_edges', 'wire_edges', 'overused_edges', 'nonmanifold_vertices',
           'flipped_edges', 'self_hits', 'excluded_islands', 'reversed_islands')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sources():
    # Include uncommitted edits. A Git revision alone cannot identify a local repair.
    paths = [*ROOT.glob('configs/*.json'), *ROOT.glob('scripts/*.py'),
             ROOT / 'scripts/print_report.html']
    return {p.relative_to(ROOT).as_posix(): digest(p.read_bytes()) for p in sorted(paths)}


def blockers(row):
    reasons = [key for key in DEFECTS if row[key]]
    if not row['installed']:
        reasons.append('not_installed')
    if row['islands'] != 1:
        reasons.append('multiple_surfaces')
    if row['separate_groups'] != 1:
        reasons.append('separate_groups')
    if not math.isfinite(row['solid_volume']) or row['solid_volume'] <= 0:
        reasons.append('no_solid')
    return reasons


def trial_stl(body, mm_per_bu):
    """Serialize one complete union. Recheck actual float32 coordinates after rounding."""
    from print_audit import np, ManifoldError
    from solid_check import check_mesh
    if body is None or len(body.decompose()) != 1:
        raise ValueError('not_one_shell')
    mesh = body.to_mesh64()
    points = np.asarray(mesh.vert_properties[:, :3]) * mm_per_bu
    faces = points[mesh.tri_verts].astype('<f4')
    if not len(faces) or not np.isfinite(faces).all():
        raise ValueError('invalid_coordinates')
    # STL has no vertex indices. Exact coincidence in the serialized file matters.
    xyz, indices = np.unique(faces.reshape(-1, 3), axis=0, return_inverse=True)
    tris = indices.reshape(-1, 3).astype(np.int64)
    try:
        solid = check_mesh('trial STL', xyz.astype(np.float64), tris, round_world=False)
        if (len(solid.decompose()) != 1 or solid.num_tri() != len(faces)
                or not math.isclose(solid.volume(), body.volume() * mm_per_bu**3, rel_tol=1e-4)):
            raise ValueError('roundtrip_failed')
    except ManifoldError as exc:
        raise ValueError('nonmanifold_stl') from exc
    a, b, c = faces.astype(np.float64).transpose(1, 0, 2)
    normal = np.cross(b - a, c - a)
    length = np.linalg.norm(normal, axis=1)
    if not np.all(length > 0):
        raise ValueError('zero_area_triangle')
    records = np.zeros(len(faces), dtype=[('normal', '<f4', 3), ('vertices', '<f4', (3, 3)),
                                          ('attributes', '<u2')])
    records['vertices'] = faces
    records['normal'] = normal / length[:, None]
    data = struct.pack('<80sI', b'RX-78-2 trial only | coordinates in mm', len(faces)) + records.tobytes()
    return data, np.ptp(xyz.astype(np.float64), axis=0).tolist()


def candidate(row, folder, spec, output, export):
    import print_audit as audit
    key = row['id']
    result = {'id': key, 'blockers': blockers(row), 'stl': None,
              'interferences': row['interferences']}
    if result['blockers']:
        return result
    with audit.np.load(folder / (key + '.npz')) as z:
        info, shells = audit.inspect_arrays(z['xyz'], z['triangles'], z['crossings'])
    # The overlap report may omit bad islands. Never use a partial solid for an STL.
    if info['excluded_islands'] or len(shells) != row['islands']:
        result['blockers'].append('incomplete_geometry')
        return result
    try:
        data, extents = trial_stl(audit.union(shells), spec.mm_per_bu)
    except ValueError as exc:
        result['blockers'].append(str(exc))
        return result
    result['world_xyz_mm'] = extents
    if export:
        name = key + '.trial.stl'
        (output / name).write_bytes(data)
        result['stl'] = {'file': name, 'sha256': digest(data)}
    return result


def build(args, blender, spec):
    import print_audit as audit
    inputs = sources()
    request = dict(size=args.size, height_mm=args.height_mm, process=args.process)
    base = ROOT / 'build/print'
    base.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        work = Path(tmp)
        (work / 'request.json').write_text(json.dumps(request), encoding='utf-8')
        subprocess.run([blender, '--background', '--factory-startup', '--disable-autoexec',
                        '--python-exit-code', '1', '--python', 'scripts/print_stage.py', '--', tmp],
                       cwd=ROOT, check=True)
        checkpoints, cache = work / 'checkpoints', work / 'scan'
        standalone = {}
        modes = read(ROOT / 'configs/model.json')['modes']
        docs = {m: audit.audit(m, standalone, checkpoints=checkpoints, cache=cache) for m in modes}
        for doc in docs.values():
            if not math.isclose(doc['mm_per_bu'], spec.mm_per_bu, rel_tol=1e-6):
                raise RuntimeError('Unexpected scene scale')
        doc = docs[args.mode]
        rows = {row['id']: row for row in doc['parts']}
        output = work / 'result'
        audit.publish(list(docs.values()), checkpoints=checkpoints, out=output)
        parts = [candidate(rows[key], cache / args.mode, spec, output, args.stl) for key in args.parts]
        interfaces = {}
        for name, config in spec.interfaces.items():
            if args.mode not in config.get('modes', modes):
                continue
            pairs = [p for p in config['pairs'] if set(p).intersection(args.parts)]
            if pairs:
                interfaces[name] = dict(pairs=pairs, parameters_mm=spec.parameters_mm(name))
        report = {
            'use': 'inspection and trial slicing only', 'physical_verification': 'untested',
            'compensation_applied': False, 'stl_requested': args.stl,
            'mode': args.mode, 'size': spec.size, 'process': spec.process, 'anchor': spec.anchor,
            'mm_per_bu': spec.mm_per_bu, 'nominal_height_mm': spec.reference_height_mm,
            'parameters_mm': spec.parameters_mm(), 'interfaces': interfaces,
            'parts': parts, 'library_sha256': doc.get('parts_sha256'),
            'checkpoint_sha256': {m: docs[m]['sha256'] for m in modes},
            'source_sha256': inputs, 'blender': doc['blender'], 'python': platform.python_version(),
            'packages': {name: version(name) for name in ('numpy', 'scipy', 'manifold3d', 'libigl')},
        }
        after = sources()
        if after != inputs:
            changed = sorted(p for p in inputs.keys() | after.keys() if inputs.get(p) != after.get(p))
            raise RuntimeError('Source files changed during the build. Retry with stable inputs: '
                               + ', '.join(changed))
        (output / 'report.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n',
                                             encoding='utf-8')
        # Publish a complete run at once. Never overwrite a prior trial or a viewer release.
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        target = base / f'{args.mode}-{stamp}'
        output.rename(target)
    print('Trial report:', (target / 'report.json').relative_to(ROOT))
    print('No process compensation applied. Check fit, walls and trial measurements separately.')
    for item in parts:
        print(item['id'], 'volume overlaps:', item['interferences'],
              item['blockers'] or item['stl'] or 'geometry checked; no STL requested')
    return 3 if any(p['blockers'] for p in parts) else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', required=True, choices=read(ROOT / 'configs/model.json')['modes'])
    parser.add_argument('--parts', nargs='+', required=True, help='Exact part IDs in the selected assembly')
    size = parser.add_mutually_exclusive_group()
    size.add_argument('--size')
    size.add_argument('--height-mm', type=float)
    parser.add_argument('--process', required=True, help='Profile in configs/manufacturing.json')
    parser.add_argument('--stl', action='store_true', help='Write eligible trial meshes in mm, never production assets')
    parser.add_argument('--blender', default=os.getenv('BLENDER') or shutil.which('blender')
                        or 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe')
    args = parser.parse_args()
    known = {p['id'] for p in read(ROOT / 'manifests' / (args.mode + '.json'))}
    if len(set(args.parts)) != len(args.parts):
        parser.error('Each part ID must appear once')
    for key in args.parts:
        if key not in known or not re.fullmatch('[A-Za-z0-9_]+', key):
            parser.error(f'Unknown part in {args.mode}: {key}')
    try:
        spec = resolve(args.size, args.process, args.height_mm)
    except (KeyError, ValueError) as exc:
        parser.error(str(exc))
    if not shutil.which(args.blender):
        parser.error('Set BLENDER or supply --blender with the path to Blender')
    return build(args, args.blender, spec)


if __name__ == '__main__':
    raise SystemExit(main())
