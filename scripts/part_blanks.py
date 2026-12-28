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
        def gauges():
            frame.cradle(2.40,True,fixture=True)
            for casing,s in ((19,1),(20,-1)):
                frame.barrel_blank(casing,1.479,s,True,fixture=True)
            for s in (-1,1):
                frame.side_case(s,True,fixture=True)
        collect_gauges(folder,'Frame',gauges,5)
    if not sections or 'Armor' in sections or 'Support' in sections:
        def support():
            armor_body._shoulder_rails(-4.12,True,fixture=True)
            armor_body._link_pair(0,True,fixture=True)
        collect_gauges(folder,'Armor',support,6)


    if not sections or 'Armor' in sections or 'Helmet' in sections:
        def helmet():
            armor_head.yoke(fixture=True)
            armor_head.face(fixture=True)
            armor_head.rear_carrier(fixture=True)
        collect_gauges(folder,'Armor',helmet,4)
    if not sections or 'Cockpit' in sections or 'Airframe' in sections:
        def airframe():
            cockpit.aft_bulkhead(fixture=True)
            cockpit.return_elbow(fixture=True)
            cockpit.seat_blank(cockpit.Pose((0,-1.089,2.17)),True,fixture=True)
            for s,_ in cockpit.SIDES:
                cockpit.intake(s,fixture=True)
                cockpit.vane(s,fixture=True)
                cockpit.side_link(s,fixture=True)
            cockpit.landing(fixture=True)
        collect_gauges(folder,'Cockpit',airframe,10)


def collect_gauges(folder,capsule,draw,count):
    """Keep tooling out of the parts inventory and out of all four scenes."""
    fixtures=folder/'fixtures'
    fixtures.mkdir(exist_ok=True)
    g.begin(capsule,bpy.context.scene.collection)
    start=len(g.OBJECTS)
    draw()
    g.finish()
    assert len(g.OBJECTS)-start==count
    for gauge in g.OBJECTS[start:]:
        assert gauge['part_id'].endswith('_Gauge')
        read_mesh(gauge,'Fixture',fixtures)
        bpy.data.objects.remove(gauge,do_unlink=True)
    del g.OBJECTS[start:]


if __name__ == '__main__':
    args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    collect(ROOT/'cache/blanks', args)
