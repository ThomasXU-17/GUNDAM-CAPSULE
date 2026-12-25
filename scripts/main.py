"""Build numbered Blender checkpoints. Usage in README."""
import bpy,sys,json,argparse
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'scripts'))
import workspace
import geometry as g, camera, lighting, render, armor_body, armor_head, cockpit, frame

def load(file):return json.loads((ROOT/'configs'/file).read_text(encoding='utf-8-sig'))
cfg=load('model.json')
rc=load('render.json')

def collection(name,parent):
    c=bpy.data.collections.new(name)
    parent.children.link(c)
    return c

def build(stage,quick=False,rear=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    edition=cfg['stages'][stage-1]
    name=f'v{stage:03d}_{edition}'
    scene.name=name
    combined=edition=='Combined'
    refined=stage>3
    scene['ScaleNote']='Reference proportions only. No measured dimensions.'
    scene['Product']=cfg['product']
    scene['Revision']=stage
    scene.unit_settings.system='NONE'
    g.OBJECTS.clear()
    if combined or edition=='Armor':
        armor=collection('01  Armor',scene.collection)
        g.begin('Armor',collection('Armor | Support',armor))
        armor_body.build(combined,refined)
        g.begin('Armor',collection('Armor | Helmet',armor),(0,0,cfg['head_bottom'][edition]))
        armor_head.build(combined,refined)
        g.finish()
    if combined or edition=='Frame':
        inner=collection('02  Frame',scene.collection)
        head=collection('Frame | Head',inner)
        rest=collection('Frame | Support',inner)
        g.begin('Frame',rest)
        frame.build(combined,refined)
        g.finish()
        for o in list(rest.objects):
            if o['manual_number'] in (2,4,5,*range(7,15)):
                rest.objects.unlink(o)
                head.objects.link(o)
                o.location.z+=cfg['head_bottom'][edition]
    if combined or edition=='Cockpit':
        air=collection('03  Cockpit',scene.collection)
        main=collection('Cockpit | Airframe',air)
        g.begin('Cockpit',main)
        cockpit.build(combined,refined)
        g.finish()
        for category,numbers in [('Station',[2,9]),('Display',[1,13,19,23,24])]:
            group=collection('Cockpit | '+category,air)
            for o in list(main.objects):
                if o['manual_number'] in numbers:
                    main.objects.unlink(o);group.objects.link(o)
        if not combined:
            spare=collection('Cockpit | Spare gunsight',air)
            g.begin('Cockpit',spare)
            cockpit.spare()
            g.finish()
            for o in spare.objects:
                o.hide_render=True;o.hide_set(True)
    bpy.context.view_layer.update()
    for k,maxnum in cfg['number_ranges'].items():
        if not combined and edition!=k:continue
        actual={o['manual_number'] for o in g.OBJECTS if o['capsule']==k}
        expected=set(range(1,maxnum+1))-set(cfg['combined_omit'][k] if combined else [])
        assert actual==expected,(k,actual^expected)
    print('Built',name,len(g.OBJECTS),'pieces',flush=True)
    for obj in g.OBJECTS:
        obj['assembly_xyz']=list(obj.location)
        obj['assembly_rot']=list(obj.rotation_euler)
        obj['assembly_scale']=list(obj.scale)
        assert obj.data.polygons and len(obj.name)<63
    render.setup(scene,900 if quick else rc['height'],6 if quick else rc['samples'],rc['width_ratios'][edition])
    direction=rc['views'][edition] if not rear else (-.78,1.43,.56)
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
    for sub in ['checkpoints','renders','cache','manifests','previews','build','exports']:
        (ROOT/sub).mkdir(exist_ok=True)
    if quick:
        render.still(scene,ROOT/'cache'/(name+('_rear' if rear else '')+'.png'))
        return
    workspace.prepare()
    scene.render.filepath='//../renders/'+name+'.png'
    info=[]
    for o in sorted(g.OBJECTS,key=lambda obj:obj.name):
        info.append(dict(id=o['part_id'],name=o.name,capsule=o['capsule'],number=o['manual_number'],
                 instance=o['instance'],installed=not o.hide_render,origin=[round(v,5) for v in o.location],
                 dimensions=[round(v,5) for v in o.dimensions],faces=len(o.data.polygons)))
    (ROOT/'manifests'/(name+'.json')).write_text(json.dumps(info,indent=2),encoding='utf-8')
    bpy.context.preferences.filepaths.save_version=0
    out=ROOT/'checkpoints'/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True,relative_remap=False)
    render.still(scene,ROOT/'previews'/(name+'.png'))
    if combined:
        scene.camera.rotation_euler=Vector((-.9,1.41,.45)).to_track_quat('Z','Y').to_euler()
        scene.camera.location=center+Vector((-.9,1.41,.45)).normalized()*span*3
        scene.camera.data.ortho_scale*=1.05
        render.still(scene,ROOT/'previews'/(name+'_Rear.png'))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--stage',type=int,choices=range(1,8),default=7)
    parser.add_argument('--quick',action='store_true')
    parser.add_argument('--rear',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    build(args.stage,args.quick,args.rear)
