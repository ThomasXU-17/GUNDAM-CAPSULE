"""Reopen checkpoints and verify numbered objects, material slots and assembly membership."""
import bpy, json, math, hashlib, re, struct, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'scripts'))
from dimensions import resolve
from release_version import RELEASE_TAG
import placements
from part_library import mesh_digest, source_key
spec=resolve()
cfg=json.loads((ROOT/'configs/model.json').read_text())

def test_assembly(objects):
    text=bpy.data.texts['assembly.py']
    assert text.as_string().strip()==(ROOT/'scripts/assembly.py').read_text(encoding='utf-8-sig').strip()
    ns={'__name__':'manual_test'}
    exec(compile(text.as_string(),'assembly.py','exec'),ns)
    ns['register']()
    act=[o for o in objects.values() if not o.hide_render]
    orig=[o.matrix_world.copy() for o in act]
    def restored(o,matrix):
        return max(abs(a-b) for r,s in zip(o.matrix_world,matrix) for a,b in zip(r,s))<1.e-5
    bpy.ops.object.select_all(action='DESELECT')
    act[0].select_set(True)
    bpy.context.view_layer.objects.active=act[0]
    pitch=ns['pitch_control'](bpy.context.scene)
    if pitch is not None:
        pitch['Pitch (deg)']=-4.5
        pitch.update_tag()
        bpy.context.view_layer.update()
        saddle=objects['Frame_15']
        assert not restored(saddle,orig[act.index(saddle)])
    assert bpy.ops.rx78.arrange_parts(action='EXPAND')=={'FINISHED'}
    if pitch is not None:
        assert pitch['Pitch (deg)']==0.
        assert all(o.delta_location.length<1.e-6 and max(map(abs,o.delta_rotation_euler))<1.e-6
                   for o in act)
    assert any((o.location-m.translation).length>.1 for o,m in zip(act,orig))
    act[0].rotation_euler.rotate_axis('Z',.45)
    act[0].scale*=1.12
    assert bpy.ops.rx78.arrange_parts(action='SELECTED')=={'FINISHED'}
    assert restored(act[0],orig[0])
    assert bpy.ops.rx78.arrange_parts(action='RESET')=={'FINISHED'}
    assert all(restored(o,m) for o,m in zip(act,orig))
    for name in ('RX78_PT_parts','RX78_OT_arrange'):
        bpy.utils.unregister_class(ns[name])

def check_layout():
    modes=set(cfg['modes'])
    assert modes=={'Armor','Frame','Cockpit','Combined'}
    for directory,suffix in [('checkpoints','blend'),('manifests','json')]:
        obsolete=[p.name for p in (ROOT/directory).glob('*.'+suffix)
                  if re.match(r'v_?[0-9]+(?:\.[0-9]+)*[_-]',p.stem,re.IGNORECASE)]
        assert not obsolete,obsolete
    previews=ROOT/'previews'
    if not previews.exists():
        return
    for folder in previews.iterdir():
        if folder.name.startswith('.') or folder.name=='Thumbs.db':
            continue
        assert folder.is_dir() and RELEASE_TAG.fullmatch(folder.name),folder
        files=[p for p in folder.iterdir() if not p.name.startswith('.') and p.name!='Thumbs.db']
        assert {p.name for p in files}=={name+'.png' for name in modes},folder
        sizes=set()
        for path in files:
            with path.open('rb') as f:
                header=f.read(24)
                assert header[:8]==b'\x89PNG\r\n\x1a\n',path
                sizes.add(struct.unpack('>II',header[16:24]))
        assert len(sizes)==1 and min(next(iter(sizes)))>0,sizes
        print('Release',folder.name,'four plates at',sizes.pop(),flush=True)

check_layout()
library_path=ROOT/'assets/Parts.blend'
index=json.loads((ROOT/'manifests/Parts.json').read_text(encoding='utf-8'))
assert index['sha256']==hashlib.sha256(library_path.read_bytes()).hexdigest()
assert index['source_sha256']==source_key(),'Rebuild the shared library for these sources'
assert index['shared_instances']==placements.REPEATS
assert index['subparts']==placements.SUBPARTS
masters=index['meshes']
layouts=placements.layouts({k:v['group'] for k,v in masters.items()})
seen=set()
report=[]
groups={}
for kit in cfg['modes']:
    filename=kit
    path=ROOT/'checkpoints'/(filename+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=True)
    scene=bpy.context.scene
    assert scene.camera is not None and scene.name==scene['AssemblyMode']==filename
    # Existing unitless checkpoints remain readable until the next model rebuild.
    if 'MMPerBU' in scene or scene.unit_settings.system!='NONE':
        spec.validate_scene(scene)
        assert math.isclose(scene['MMPerBU'],spec.mm_per_bu,rel_tol=1e-6)
        assert scene['SizePreset']==spec.size and scene['ProcessProfile']==spec.process
        assert scene['ScaleAnchor']==spec.anchor
        assert json.loads(scene['ProcessParametersMM'])==spec.allowances
    data=json.loads((ROOT/'manifests'/(filename+'.json')).read_text())
    objects={ob['part_id']:ob for ob in scene.objects if 'part_id' in ob}
    assert {item['id'] for item in data}==set(objects)
    assert set(objects)==set(layouts[kit]) and len(objects)==len(data)
    assert scene['PartsLibrarySHA256']==index['sha256']
    expected_meshes={placements.canonical(k) for k in objects}
    assert len(expected_meshes)==len({ob.data.as_pointer() for ob in objects.values()})
    assert len({ob.as_pointer() for ob in objects.values()})==len(data)
    assert len(objects)==sum('part_id' in o for o in scene.objects)
    assert len(objects)==cfg['part_counts'][kit]
    assert all(ob.hide_render==(kit=='Cockpit' and k=='Cockpit_02_F') for k,ob in objects.items())
    assert all(ob['manual_number']==int(k.split('_')[1]) for k,ob in objects.items())
    for record in data:
        ob=objects[record['id']]
        key=record['id']
        canonical=placements.canonical(key)
        assert canonical==record['geometry_id']==ob['geometry_id']==ob.data['geometry_id']==ob.data.name
        seen.add(canonical)
        entry=masters[canonical]
        assert ob.data.library and ob.data.library.filepath.replace(chr(92),'/')=='//../assets/Parts.blend', (key,ob.data.library.filepath if ob.data.library else None)
        assert Path(bpy.path.abspath(ob.data.library.filepath)).resolve()==library_path.resolve()
        assert not ob.modifiers and not ob.constraints and not ob.parent and ob.data.shape_keys is None
        assert all(abs(v-1)<1.e-7 for v in ob.scale),key
        assert len(ob.data.vertices)==entry['vertices'] and len(ob.data.polygons)==entry['faces']
        assert mesh_digest(ob.data)==entry['sha256'],(kit,key,'geometry changed')
        pose=layouts[kit][key]
        origin=placements.point(pose,entry['pivot'])
        assert max(abs(a-b) for a,b in zip(origin,ob.location))<1.e-5,(kit,key)
        assert max(abs(ob.matrix_world[i][j]-pose[i,j]) for i in range(3) for j in range(3))<1.e-5,(kit,key)
        assert record['installed']==(not ob.hide_render)
        assert record['number']==ob['manual_number']
        assert record['capsule']==ob['capsule'] and record['instance']==ob['instance']
        for key,values in [('origin',ob.location),('rotation_xyz',ob.rotation_euler),('dimensions',ob.dimensions)]:
            assert all(abs(a-b)<1.e-5 for a,b in zip(record[key],values)),(ob.name,key)
        assert record['name']==ob.name and len(ob.data.polygons)==record['faces']>0
        assert all(math.isfinite(x) for x in ob.dimensions) and min(ob.dimensions)>0
        assert ob.data.materials and all(ob.data.materials)
        assert ob.data.validate(verbose=False)==False,ob.name
    if kit!='Combined':
        groups[kit]=set(objects)
        assert {ob['manual_number'] for ob in objects.values()}==set(range(1,cfg['number_ranges'][kit]+1))
    else:
        omissions={f'{k}_{n:02d}' for k,nn in cfg['combined_omit'].items() for n in nn}
        expected={a for ids in groups.values() for a in ids if a[:a.rfind('_')] not in omissions and a not in omissions}
        expected.discard('Cockpit_02_E')
        assert expected==set(objects),expected^set(objects)
    import neck_rig
    neck_rig.verify(scene,objects,masters)
    test_assembly(objects)
    summary={'scene':filename,'pieces':len(objects),'installed':sum(not ob.hide_render for ob in objects.values()),
        'faces':sum(len(ob.data.polygons) for ob in objects.values()),
        'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
        'parts_sha256':index['sha256']}
    print(summary,flush=True)
    report.append(summary)
assert seen==set(masters),set(masters)^seen
print('Shared geometry library verified',len(seen),'masters')
if '--links-only' in sys.argv:
    # Recheck driver evaluation and relative links without regenerating scans.
    frozen=json.loads((ROOT/'manifests/assets.json').read_text(encoding='utf8'))
    assert report==[{k:v for k,v in r.items() if k!='geometry'} for r in frozen]
    print('OK - read-only checkpoint, master and assembly control checks (no solid rescan)')
else:
    # A BVH overlap is not proof of connection. Reopen from disk without the UI,
    # check every triangle and measure distances between solids allowing small gaps.
    import print_scan, python_host
    print_scan.main()
    python_host.run('solid_check.py')
    results=json.loads((print_scan.CACHE/'solids.json').read_text(encoding='utf-8'))
    for row in report:
        row['geometry']=results[row['scene']]['summary']
    (ROOT/'manifests/assets.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n')
    print('OK - all checkpoint files, meshes and combined IDs verified')
