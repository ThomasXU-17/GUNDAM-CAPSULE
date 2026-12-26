"""Collect the positive Blender solids in their design datum before placement."""
from pathlib import Path
import sys, json
import numpy as np
import bpy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import geometry as g
import armor_head, armor_body, cockpit, frame


def read_mesh(ob, group, folder):
    mesh = ob.data
    mesh.calc_loop_triangles()
    v = np.empty((len(mesh.vertices), 3), np.float32)
    f = np.empty((len(mesh.loop_triangles), 3), np.int32)
    paint = np.empty(len(f), np.int32)
    mesh.vertices.foreach_get('co', v.ravel())
    mesh.loop_triangles.foreach_get('vertices', f.ravel())
    mesh.loop_triangles.foreach_get('material_index', paint)
    # BMesh emits faces in an unspecified order. Rotate each triangle
    # without reversing it, then sort so rebuilds and the CSG cache agree.
    starts = f.argmin(axis=1)
    f = f[np.arange(len(f))[:,None], (starts[:,None]+np.arange(3))%3]
    order = np.lexsort((paint, f[:,2], f[:,1], f[:,0]))
    f, paint = f[order], paint[order]
    v = v.astype(float) + np.asarray(ob.location)
    np.savez(folder / (ob['part_id'] + '.npz'), v=v, f=f, paint=paint,
             palette=[m.name for m in mesh.materials], group=group, name=ob['item'])


def collect(folder, sections=None):
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g.OBJECTS.clear()
    for capsule, group, draw in [
        ('Armor', 'Support', armor_body.build),
        ('Armor', 'Helmet', armor_head.build),
        ('Frame', 'Frame', frame.build),
        ('Cockpit','Airframe', cockpit.build),
        ('Cockpit','Spare gunsight', cockpit.spare),
    ]:
        if sections and capsule not in sections and group not in sections:
            continue
        g.begin(capsule, bpy.context.scene.collection)
        start = len(g.OBJECTS)
        draw()
        g.finish()
        for obj in g.OBJECTS[start:]:
            read_mesh(obj, group, folder)
        (folder / ('group_' + group + '.json')).write_text(
            json.dumps([ob['part_id'] for ob in g.OBJECTS[start:]]), encoding='utf-8')
        print('Drawn', capsule, group, len(g.OBJECTS) - start, flush=True)


    if not sections or 'Frame' in sections:
        # Model the old cutting gauge outside the list of real components.
        fixtures=folder/'fixtures'
        fixtures.mkdir(exist_ok=True)
        g.begin('Frame',bpy.context.scene.collection)
        frame.cradle(2.40,True,fixture=True)
        g.finish()
        gauge=g.OBJECTS.pop()
        assert gauge['part_id']=='Frame_03_Gauge'
        read_mesh(gauge,'Fixture',fixtures)
        bpy.data.objects.remove(gauge,do_unlink=True)


if __name__ == '__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    collect(ROOT/'cache/blanks', args)
