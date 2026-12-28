"""Write a single Blender mesh library, then place linked meshes as local objects."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import tempfile
import python_host

import bpy
from mathutils import Matrix
import numpy as np

import geometry as g
import materials
import placements
import part_blanks

ROOT = Path(__file__).resolve().parents[1]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


SOURCE_FILES = ('configs/model.json','configs/mechanisms.json','configs/appearance.json') + tuple('scripts/'+name+'.py' for name in (
    'armor_head', 'armor_body', 'cannon_rim', 'nape_register', 'cabin_register', 'shoulder_register', 'collar_register', 'frame', 'cockpit', 'head_joints', 'helmet_links', 'geometry', 'materials',
    'surfaces', 'placements', 'seats', 'retainers', 'carriage', 'lift_off', 'saddle', 'hinges', 'actuators', 'neck', 'neck_mill', 'mask_spine', 'part_blanks', 'part_library', 'solid_mesh', 'solid_build', 'appearance', 'end_profiles', 'pilot_fit', 'cranial', 'temple', 'aerial', 'optical_spine', 'front_lugs', 'helmet_clearance', 'fitted_forms'))


def source_key():
    h = hashlib.sha256()
    for name in SOURCE_FILES:
        h.update(name.encode())
        h.update((ROOT/name).read_text(encoding='utf-8-sig').encode('utf-8'))
    return h.hexdigest()


def ready(output):
    index = output/'manifests/Parts.json'
    model = output/'assets/Parts.blend'
    if index.is_file() and model.is_file():
        info = json.loads(index.read_text(encoding='utf-8'))
        return info.get('source_sha256')==source_key() and info['sha256']==sha256(model)
    return False


def prepare(output, *, force=False):
    """Build in scratch first. An unchanged library can be reused as-is."""
    if not force and ready(output):
        return False
    base = ROOT/'cache/solids'
    base.mkdir(parents=True,exist_ok=True)
    stamp = source_key()
    with tempfile.TemporaryDirectory(dir=base) as scratch:
        stage = Path(scratch)
        if output!=ROOT and not force and ready(ROOT):
            # Isolated trials use a local snapshot of the same checked-in masters.
            # Scale lives exclusively on the scene, never on a mesh or object.
            for name in ('assets/Parts.blend','manifests/Parts.json'):
                (stage/name).parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/name, stage/name)
        else:
            raw, fitted = stage/'drawing', stage/'finished'
            part_blanks.collect(raw)
            python_host.run('solid_build.py', raw, fitted)
            write_library(stage, raw, fitted)
            shutil.copyfile(fitted/'machining.json', base/'machining.json')
        if source_key()!=stamp:
            raise RuntimeError('Model sources changed during build. Please rebuild.')
        for name in ('assets/Parts.blend','manifests/Parts.json'):
            (output/name).parent.mkdir(parents=True,exist_ok=True)
            os.replace(stage/name, output/name)
    return True


def mesh_digest(mesh):
    """Hash actual indexed float32 geometry and paint slots, not just bounds."""
    v = np.empty((len(mesh.vertices),3), '<f4')
    f = np.empty((len(mesh.polygons),3), '<i4')
    paint = np.empty(len(f), '<i4')
    mesh.vertices.foreach_get('co', v.ravel())
    if len(mesh.loops) != 3*len(f):
        raise ValueError(mesh.name + ' is not triangulated')
    mesh.loops.foreach_get('vertex_index', f.ravel())
    mesh.polygons.foreach_get('material_index', paint)
    h = hashlib.sha256()
    for item in (v,f,paint):
        h.update(item.tobytes())
    h.update(json.dumps([m.name for m in mesh.materials]).encode('utf-8'))
    return h.hexdigest()


def mesh_from_solid(key, v, f, t, palette):
    mesh=bpy.data.meshes.new(key)
    mesh.vertices.add(len(v))
    mesh.vertices.foreach_set('co', np.ascontiguousarray(v, dtype=np.float32).ravel())
    mesh.loops.add(f.size)
    mesh.loops.foreach_set('vertex_index', np.ascontiguousarray(f, dtype=np.int32).ravel())
    mesh.polygons.add(len(f))
    mesh.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32))
    for name in palette:
        mesh.materials.append(materials.get(name))
    # Tag zero belongs to the receiver's freshly milled surfaces.
    if min(t)<0 or max(t)>len(palette):
        raise ValueError(f'{key} unknown material tag {min(t)} ... {max(t)}')
    mesh.polygons.foreach_set('material_index', np.maximum(0,t-1).astype(np.int32))
    mesh.update(calc_edges=True)
    if mesh.validate(verbose=False):
        raise ValueError('Invalid mesh '+key)
    mesh.shade_smooth()
    mesh.set_sharp_from_angle(angle=math.radians(33))
    mesh.update()
    mesh['geometry_id']=key
    return mesh


def write_library(output, raw, fitted):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    plans=json.loads((ROOT/'configs/appearance.json').read_text(encoding='utf-8-sig'))
    path=output/'assets/Parts.blend'
    path.parent.mkdir(parents=True, exist_ok=True)
    index=output/'manifests/Parts.json'
    index.parent.mkdir(parents=True, exist_ok=True)
    groups={k:p.stem[6:] for p in raw.glob('group_*.json')
            for k in json.loads(p.read_text(encoding='utf-8'))}
    info={}
    meshes=set()
    for key,group in sorted(groups.items()):
        with np.load(raw/(key+'.npz')) as ar:
            item = str(ar['name'])
            palette = materials.finish_palette(ar['palette'].tolist(), plans[key])
        with np.load(fitted/(key+'.npz')) as ar:
            origin=ar['pivot']
            mesh=mesh_from_solid(key, ar['v']-origin, ar['f'], ar['t'], palette)
        meshes.add(mesh)
        info[key] = dict(item=item, group=group, pivot=origin.tolist(),
                         vertices=len(mesh.vertices), faces=len(mesh.polygons),
                         sha256=mesh_digest(mesh))
    bpy.data.libraries.write(str(path), meshes, fake_user=True, compress=True)
    record={'library': 'assets/Parts.blend', 'sha256': sha256(path),
            'source_sha256':source_key(), 'meshes':info,
            'shared_instances':placements.REPEATS, 'subparts':placements.SUBPARTS}
    index.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(f'Wrote {len(meshes)} linked meshes to {path}',flush=True)
    return record


def collection(name, parent):
    coll = bpy.data.collections.new(name)
    parent.children.link(coll)
    return coll


def section(part_id, group, mode):
    capsule, number, *_ = part_id.split('_')
    n=int(number)
    if capsule == 'Armor':
        return group
    if capsule == 'Frame':
        return 'Head' if n in (2,4,5,*range(7,15)) else 'Support'
    if not placements.installed(part_id, mode):
        return 'Spare gunsight'
    if n in (2,9):
        return 'Station'
    if n in (1,13,19,23,24):
        return 'Display'
    return 'Airframe'


def place(mode, scene, output):
    path=output/'assets/Parts.blend'
    index=json.loads((output/'manifests/Parts.json').read_text(encoding='utf-8'))
    if index['sha256'] != sha256(path):
        raise ValueError('The part library is not the one recorded in Parts.json')
    records=index['meshes']
    poses=placements.layouts({k:v['group'] for k,v in records.items()})[mode]
    masters=sorted({placements.canonical(k) for k in poses})
    with bpy.data.libraries.load(str(path),link=True) as (src,dst):
        if set(src.meshes)!=set(records):
            raise ValueError('Missing or unrecorded masters in the part library')
        dst.meshes=masters
    data={mesh.name:mesh for mesh in dst.meshes}
    g.OBJECTS.clear()
    parents, groups={},{}
    for part_id, pose in poses.items():
        capsule,num,*suffix=part_id.split('_')
        code=('Armor','Frame','Cockpit').index(capsule)+1
        key=placements.canonical(part_id)
        entry=records[key]
        name=entry['item']
        group=section(part_id,entry['group'],mode)
        if capsule not in parents:
            parents[capsule]=collection(f'{code:02d}  {capsule}',scene.collection)
        if (capsule,group) not in groups:
            groups[capsule,group]=collection(f'{capsule} | {group}',parents[capsule])
        ob=bpy.data.objects.new(part_id+'_'+name,data[key])
        groups[capsule,group].objects.link(ob)
        ob.location=placements.point(pose,entry['pivot'])
        ob.rotation_euler=Matrix(pose[:3,:3]).to_euler('XYZ')
        ob['part_id']=part_id
        ob['geometry_id']=key
        ob['item']=name
        ob['manual_number']=int(num)
        ob['instance']='_'.join(suffix)
        ob['capsule']=capsule
        ob['manual_ref']=f'CAPSULE.{code:02d} / {num}'
        if not placements.installed(part_id, mode):
            ob.hide_render=True
            ob.hide_set(True)
        g.OBJECTS.append(ob)
    scene['PartsLibrarySHA256']=index['sha256']
    return next(iter(data.values())).library
