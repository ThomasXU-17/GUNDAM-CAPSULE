"""Blender side of the offline viewer build. Never save back to a checkpoint."""
import hashlib
import json
from pathlib import Path
import sys

import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import camera
import render


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8-sig'))


def export(kit, dest, direction):
    mode = kit['scene']
    path = ROOT / 'checkpoints' / f'{mode}.blend'
    if hashlib.sha256(path.read_bytes()).hexdigest() != kit['sha256']:
        raise ValueError(f'{mode}: checkpoint changed. Run scripts/verify.py.')
    if kit.get('parts_sha256') and hashlib.sha256((ROOT / 'assets/Parts.blend').read_bytes()).hexdigest() != kit['parts_sha256']:
        raise ValueError(f'{mode}: incorrect shared library')
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    if scene.name != mode:
        raise ValueError(f'Unexpected scene {scene.name} in {path}')

    records = read(f'manifests/{mode}.json')
    expected = {row['id']: row['name'] for row in records if row['installed']}
    parts = [o for o in scene.objects if 'part_id' in o and not o.hide_render]
    if (len(parts) != len(expected) or len(parts) != kit['installed']
            or {o['part_id']: o.name for o in parts} != expected):
        raise ValueError(f'{mode}: part list and installed geometry differ')
    if kit.get('parts_sha256'):
        ids = {row['id']: row['geometry_id'] for row in records}
        if any(not o.data.library or o['geometry_id'] != ids[o['part_id']] or
               o.data.name != o['geometry_id'] for o in parts):
            raise ValueError(f'{mode}: master mesh differs from manifest')
    bpy.ops.object.select_all(action='DESELECT')
    for part in parts:
        part.select_set(True)
    result = bpy.ops.export_scene.gltf(
        filepath=str(dest / f'{mode}.glb'), export_format='GLB',
        use_selection=True, export_yup=True, export_extras=True,
        export_cameras=False, export_lights=False, export_animations=False,
        export_skins=False, export_morph=False,
    )
    if 'FINISHED' not in result:
        raise RuntimeError(f'{mode}: glTF export failed')

    # A transparent Cycles thumbnail using the checkpoint's original studio.
    bpy.data.objects['StudioFloor'].hide_render = True
    render.setup(scene, 360, 12, 1.3)
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.film_transparent = True
    camera.frame(scene, parts, direction, 1.025)
    render.still(scene, dest / f'{mode}.png')


if __name__ == '__main__':
    dest = Path(sys.argv[sys.argv.index('--') + 1])
    dest.mkdir(parents=True, exist_ok=True)
    views = read('configs/render.json')['views']
    for kit in read('manifests/assets.json'):
        export(kit, dest, views[kit['scene']])
    print('Exported installed parts and thumbnails', flush=True)
