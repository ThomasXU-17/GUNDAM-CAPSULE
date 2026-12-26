"""Build numbered Blender checkpoints. Usage in README."""
import bpy,sys,json,argparse,math
from mathutils import Vector, Quaternion
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'scripts'))
import workspace
import dimensions
import geometry as g, camera, lighting, render, part_library

def load(file):return json.loads((ROOT/'configs'/file).read_text(encoding='utf-8-sig'))
cfg=load('model.json')
rc=load('render.json')

def measure(name, spec):
    """Report the installed envelope in the requested scale without writing a file."""
    import numpy as np
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'checkpoints'/(name+'.blend')),
                             load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    for obj in bpy.context.scene.objects:
        if 'part_id' not in obj or obj.hide_render:
            continue
        xyz = np.empty((len(obj.data.vertices),3), np.float32)
        obj.data.vertices.foreach_get('co', xyz.ravel())
        matrix = np.asarray(obj.matrix_world)
        points = xyz @ matrix[:3, :3].T + matrix[:3, 3]
        lo = np.minimum(lo, points.min(axis=0))
        hi = np.maximum(hi, points.max(axis=0))
    if not np.all(np.isfinite(hi-lo)):
        raise ValueError(f'Cannot measure {name}')
    print(f'{name} XYZ (mm):', *np.round(spec.mm(hi-lo), 3), flush=True)


def build(name,quick=False,rear=False,*,spec=None,output=ROOT):
    spec = spec or dimensions.resolve()
    if quick and output==ROOT and not part_library.ready(ROOT):
        output=ROOT/'cache/inspection'
    part_library.prepare(output)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name=name
    combined=name=='Combined'
    spec.configure_scene(scene)
    scene['Product']=cfg['product']
    scene['AssemblyMode']=name
    library=part_library.place(name,scene,output)
    bpy.context.view_layer.update()
    for k,maxnum in cfg['number_ranges'].items():
        if not combined and name!=k:continue
        actual={o['manual_number'] for o in g.OBJECTS if o['capsule']==k}
        expected=set(range(1,maxnum+1))-set(cfg['combined_omit'][k] if combined else [])
        assert actual==expected,(k,actual^expected)
    print('Built',name,len(g.OBJECTS),'pieces',flush=True)
    for obj in g.OBJECTS:
        obj['assembly_xyz']=list(obj.location)
        obj['assembly_rot']=list(obj.rotation_euler)
        obj['assembly_scale']=list(obj.scale)
        assert obj.data.polygons and len(obj.name)<63
    render.setup(scene,900 if quick else rc['height'],6 if quick else rc['samples'],rc['width_ratios'][name])
    direction=rc['views'][name] if not rear else (-.78,1.43,.56)
    center,span=camera.frame(scene,g.OBJECTS,direction,1.115)
    lighting.setup(scene,center,span)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.overlay.show_overlays=False
            sp.shading.type='SOLID'
            sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO'
            sp.shading.show_cavity=True
            sp.shading.cavity_type='WORLD'
            sp.region_3d.view_distance=span*.97
            sp.region_3d.view_location=center
            sp.region_3d.view_rotation=scene.camera.rotation_euler.to_quaternion()
            sp.region_3d.view_perspective='ORTHO'
    if quick:
        (ROOT/'cache').mkdir(exist_ok=True)
        render.still(scene,ROOT/'cache'/(name+('_rear' if rear else '')+'.png'))
        return
    for sub in ['checkpoints','renders','manifests']:
        (output/sub).mkdir(exist_ok=True,parents=True)
    import neck_rig
    masters=json.loads((output/'manifests/Parts.json').read_text(encoding='utf-8'))['meshes']
    neck_rig.install(scene,g.OBJECTS,masters)
    workspace.prepare()
    scene.render.filepath='//../renders/'+name+'.png'
    info=[]
    for o in sorted(g.OBJECTS,key=lambda obj:obj.name):
        info.append(dict(id=o['part_id'],name=o.name,capsule=o['capsule'],number=o['manual_number'],
                 geometry_id=o['geometry_id'],instance=o['instance'],installed=not o.hide_render,rotation_xyz=[round(v,6) for v in o.rotation_euler],
                 origin=[round(v,5) for v in o.location],
                 dimensions=[round(v,5) for v in o.dimensions],faces=len(o.data.polygons)))
    (output/'manifests'/(name+'.json')).write_text(json.dumps(info,indent=2),encoding='utf-8',newline='\n')
    bpy.context.preferences.filepaths.save_version=0
    out=output/'checkpoints'/(name+'.blend')
    # Resolve absolutely while placing in the unsaved scene. Persist a portable
    # sibling link relative to checkpoints, including in isolated print runs.
    # Blender's File Browser and library paths occupy fixed buffers. A shorter
    # RNA assignment can leave the previous absolute path after the NUL.
    # Fill with relative segments before writing the two portable paths.
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params is not None:
                    space.params.directory=b'//'+b'./'*490
                    space.params.directory=b'//'
    library.filepath='//'+'./'*490+'../assets/Parts.blend'
    library.filepath='//../assets/Parts.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--mode',choices=cfg['modes'],help='Build one assembly. Default builds all four.')
    action=parser.add_mutually_exclusive_group()
    action.add_argument('--quick',action='store_true',help='Only render a test image in cache.')
    action.add_argument('--measure',action='store_true',help='Read existing checkpoints. Only print nominal XYZ in mm.')
    size=parser.add_mutually_exclusive_group()
    size.add_argument('--size',help='Named size factor in dimensions.json')
    size.add_argument('--height-mm',type=float,help='Override nominal Combined height in mm')
    parser.add_argument('--process',help='Manufacturing profile. Does not change meshes.')
    parser.add_argument('--rear',action='store_true')
    parser.add_argument('--rebuild-parts',action='store_true',
                        help='Regenerate the common masters and all dependent checkpoints.')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    try:
        spec=dimensions.resolve(args.size,args.process,args.height_mm)
    except (KeyError,ValueError) as error:
        parser.error(str(error))
    variant=any(x is not None for x in (args.size,args.process,args.height_mm))
    output=ROOT/'build'/'sizes'/spec.size/spec.process if variant else ROOT
    print(f'{spec.size} / {spec.process}: {spec.mm_per_bu:.8f} mm/BU, '
          f'nominal Combined height {spec.reference_height_mm:.3f} mm',flush=True)
    modes=[args.mode] if args.mode else cfg['modes']
    if not args.measure:
        if args.quick:
            # A draft must not rewrite the committed library.
            output=ROOT/'cache/inspection'
        changed=part_library.prepare(output,force=args.rebuild_parts)
        if changed and not args.quick and any((output/'checkpoints').glob('*.blend')):
            # All existing scenes must still match the same library, even
            # if only one view was requested when a master changed.
            modes=cfg['modes']
    for mode in modes:
        if args.measure:
            measure(mode,spec)
        else:
            build(mode,args.quick,args.rear,spec=spec,output=output)
