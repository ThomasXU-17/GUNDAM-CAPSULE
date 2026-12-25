"""Reopen checkpoints and verify numbered objects, material slots and assembly membership."""
import bpy, json, sys, math, hashlib
from pathlib import Path
from mathutils.bvhtree import BVHTree
ROOT=Path(__file__).resolve().parent.parent
cfg=json.loads((ROOT/'configs/model.json').read_text())

def check_contact(objects):
    active=[o for o in objects.values() if not o.hide_render]
    trees=[BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],
         [list(p.vertices) for p in o.data.polygons],epsilon=.002) for o in active]
    groups=[{n} for n in range(len(active))]
    for n,t in enumerate(trees):
        for k,r in enumerate(trees[:n]):
            if k not in groups[n] and t.overlap(r):
                joined=groups[n]|groups[k]
                for j in joined:groups[j]=joined
    assert len(groups[0])==len(active),len(groups[0])

def test_assembly(objects):
    text=bpy.data.texts['assembly.py']
    assert text.as_string().strip()==(ROOT/'scripts/assembly.py').read_text(encoding='utf-8-sig').strip()
    ns={'__name__':'manual_test'}
    exec(compile(text.as_string(),'assembly.py','exec'),ns)
    ns['register']()
    act=[o for o in objects.values() if not o.hide_render]
    orig=[o.location.copy() for o in act]
    bpy.ops.object.select_all(action='DESELECT')
    act[0].select_set(True)
    bpy.context.view_layer.objects.active=act[0]
    assert bpy.ops.rx78.arrange_parts(action='EXPAND')=={'FINISHED'}
    assert any((o.location-v).length>.1 for o,v in zip(act,orig))
    assert bpy.ops.rx78.arrange_parts(action='SELECTED')=={'FINISHED'}
    assert (act[0].location-orig[0]).length<1e-5
    assert bpy.ops.rx78.arrange_parts(action='RESET')=={'FINISHED'}
    assert all((o.location-v).length<1e-5 for o,v in zip(act,orig))
    for name in ('RX78_PT_parts','RX78_OT_arrange'):
        bpy.utils.unregister_class(ns[name])

report=[]
groups={}
for stage,kit in enumerate(cfg['stages'],1):
    filename=f'v{stage:03d}_{kit}'
    path=ROOT/'checkpoints'/(filename+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True)
    scene=bpy.context.scene
    assert scene.camera is not None and scene.name==filename
    data=json.loads((ROOT/'manifests'/(filename+'.json')).read_text())
    objects={ob['part_id']:ob for ob in scene.objects if 'part_id' in ob}
    assert len(objects)==len(data)==len({ob.data.as_pointer() for ob in objects.values()})
    assert all(ob.hide_render==(kit=='Cockpit' and k=='Cockpit_02_F') for k,ob in objects.items())
    assert all(ob['manual_number']==int(k.split('_')[1]) for k,ob in objects.items())
    for record in data:
        ob=objects[record['id']]
        assert record['name']==ob.name and len(ob.data.polygons)==record['faces']>0
        assert all(math.isfinite(x) for x in ob.dimensions) and min(ob.dimensions)>0
        assert ob.data.materials and all(ob.data.materials)
        assert ob.data.validate(verbose=False)==False,ob.name
    if stage in (4,5,6):
        groups[kit]=set(objects)
    if stage==7:
        omissions={f'{k}_{n:02d}' for k,nn in cfg['combined_omit'].items() for n in nn}
        expected={a for ids in groups.values() for a in ids if a[:a.rfind('_')] not in omissions and a not in omissions}
        expected.discard('Cockpit_02_E')
        assert expected==set(objects),expected^set(objects)
    if stage>=4:check_contact(objects)
    test_assembly(objects)
    summary={'scene':filename,'pieces':len(objects),'installed':sum(not ob.hide_render for ob in objects.values()),
        'faces':sum(len(ob.data.polygons) for ob in objects.values()),
        'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    print(summary,flush=True)
    report.append(summary)
(ROOT/'manifests/assets.json').write_text(json.dumps(report,indent=2)+'\n')
print('OK - all checkpoint files, meshes and combined IDs verified')
