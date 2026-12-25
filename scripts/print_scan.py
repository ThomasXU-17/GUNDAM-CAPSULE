"""Blender side of the print audit. Read the four files without saving any changes."""
import json
from itertools import combinations
import hashlib
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'cache/print_audit'
WELD = 1e-6


def defects(bm):
    return {
        'open_edges': sum(e.is_boundary for e in bm.edges),
        'wire_edges': sum(e.is_wire for e in bm.edges),
        'overused_edges': sum(len(e.link_faces) > 2 for e in bm.edges),
        'nonmanifold_vertices': sum(not v.is_manifold for v in bm.verts),
        'flipped_edges': sum(e.is_manifold and not e.is_contiguous for e in bm.edges),
    }


def scan(ob, folder):
    assert ob.type == 'MESH' and not ob.modifiers, ob.name
    key = ob['part_id']
    data = ob.data
    data.calc_loop_triangles()
    xyz = np.empty((len(data.vertices), 3), np.float32)
    tris = np.empty((len(data.loop_triangles), 3), np.int32)
    data.vertices.foreach_get('co', xyz.ravel())
    data.loop_triangles.foreach_get('vertices', tris.ravel())
    world = np.asarray(ob.matrix_world, dtype=np.float64)
    coords = xyz @ world[:3, :3].T + world[:3, 3]
    assert np.isfinite(coords).all()
    bm = bmesh.new()
    bm.from_mesh(data)
    raw = defects(bm)
    # Repeated coordinates on the extruded decals can look like actual holes.
    # Weld only a disposable copy. All exported triangles remain untouched.
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=WELD)
    welded = defects(bm)
    bm.free()

    # Report only triangle pairs sharing NO vertex. This is a surface test,
    # not a test of solid overlap. Containment is handled in print_audit.py.
    triangles = tris.tolist()
    tree = BVHTree.FromPolygons(coords.tolist(), triangles, all_triangles=True, epsilon=0)
    hits = set()
    for a, b in tree.overlap(tree):
        if a != b and not any(v in triangles[b] for v in triangles[a]):
            hits.add((min(a, b), max(a, b)))
    np.savez(folder / (key + '.npz'), xyz=coords, local_xyz=xyz, triangles=tris,
             crossings=np.asarray(sorted(hits), dtype=np.int32).reshape(-1, 2))
    info = dict(id=key, name=ob.name, geometry_id=ob.get('geometry_id',key), installed=not ob.hide_render,
                vertices=len(xyz), triangles=len(tris), **raw,
                welded_open=welded['open_edges'], welded_overused=welded['overused_edges'],
                welded_flipped=welded['flipped_edges'])
    return info, coords.min(axis=0), coords.max(axis=0), tree


def main(*, checkpoints=ROOT / 'checkpoints', cache=CACHE):
    cfg = json.loads((ROOT / 'configs/model.json').read_text(encoding='utf-8-sig'))
    for mode in cfg['modes']:
        folder = cache / mode
        folder.mkdir(parents=True, exist_ok=True)
        path = checkpoints / f'{mode}.blend'
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
        scene = bpy.context.scene
        assert scene.name == mode
        bpy.context.view_layer.update()
        parts = sorted((ob for ob in scene.objects if 'part_id' in ob), key=lambda ob: ob['part_id'])
        assert len(parts) == len({ob['part_id'] for ob in parts}) == cfg['part_counts'][mode]
        lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
        rows, trees = [], {}
        for ob in parts:
            info, low, high, tree = scan(ob, folder)
            rows.append(info)
            if info['installed']:
                lo, hi = np.minimum(lo, low), np.maximum(hi, high)
                trees[info['id']] = tree
        surfaces = [(a, b) for a, b in combinations(trees, 2) if trees[a].overlap(trees[b])]
        trees.clear()
        library=checkpoints.parent/'assets/Parts.blend'
        parts_hash=hashlib.sha256(library.read_bytes()).hexdigest() if library.is_file() else None
        if parts_hash and scene.get('PartsLibrarySHA256')!=parts_hash:
            raise ValueError(f'Mismatched part library in {mode}')
        result = dict(mode=mode, sha256=sha, parts_sha256=parts_hash, blender=bpy.app.version_string, weld=WELD,
                      bounds=(hi-lo).tolist(), units=scene.unit_settings.system,
                      mm_per_bu=scene.get('MMPerBU'), parts=rows, surfaces=surfaces,
                      arrays_sha256={r['id']: hashlib.sha256((folder/(r['id']+'.npz')).read_bytes()).hexdigest()
                                     for r in rows})
        (folder / 'scan.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(mode, 'parts', len(rows), 'bounds', hi-lo,
              'open', sum(r['open_edges'] > 0 for r in rows), 'welded open',
              sum(r['welded_open'] > 0 for r in rows), flush=True)


if __name__ == '__main__':
    main()
