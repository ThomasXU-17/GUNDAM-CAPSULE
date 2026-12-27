"""Render a labelled view of every instance, including set-aside and spare parts.

Blender -b --factory-startup -P scripts/catalog.py [-- --output cache/Parts_Index.png]
"""
import argparse, bpy, hashlib, sys, json, math, numpy as np
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'scripts'))
sys.dont_write_bytecode=True
import render

parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,default=root/'references/data/archive/docs/Parts_Index.png')
args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if args.output.suffix.lower()!='.png':
    parser.error('The parts index must be a PNG')

def read(name):
    return json.loads((root/'manifests'/f'{name}.json').read_text(encoding='utf-8-sig'))

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

masters=read('Parts')
instances={key:key for key in masters['meshes']}
instances.update(masters['shared_instances'])
audited={r['scene']:r for r in read('assets')}
if digest(root/'assets/Parts.blend')!=masters['sha256']:
    raise ValueError('Stale Parts.json')
for kit in ('Armor','Frame','Cockpit','Combined'):
    audit=audited[kit]
    if (digest(root/'checkpoints'/f'{kit}.blend')!=audit['sha256']
            or masters['sha256']!=audit['parts_sha256']):
        raise ValueError(f'Run verify.py to refresh the audit for {kit}')
combined={o['id'] for o in read('Combined') if o['installed']}
if not combined<=instances.keys() or len(combined)!=audited['Combined']['installed']:
    raise ValueError('The Combined manifest does not match the verified model')

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Parts Index'
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.36,.4,.51,1)
scene.world.node_tree.nodes['Background'].inputs[1].default_value=.7
def ink(name,rgb):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.node_tree.nodes.clear()
    shader=mat.node_tree.nodes.new('ShaderNodeEmission')
    shader.inputs[0].default_value=(*rgb,1)
    output=mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(shader.outputs[0],output.inputs[0])
    return mat
paper=ink('InkSlate',(.018,.028,.045))
white=ink('InkWhite',(1.65,1.76,1.83))
yellow=ink('InkGold',(1.8,.85,.045))
gray=ink('InkGray',(.39,.49,.64))
rule=ink('InkRule',(.079,.117,.175))
def txt(text,x,y,size,color,align='LEFT'):
    c=bpy.data.curves.new('Title','FONT')
    c.align_x=align
    c.body=text
    c.size=size
    c.materials.append(color)
    obj=bpy.data.objects.new(text,c)
    obj.location=(x,y,3.3)
    scene.collection.objects.link(obj)
    obj.visible_shadow=False
    return obj
def bar(x,y,w,h,color,z=-3.4):
    d=bpy.data.meshes.new('Divider')
    d.from_pydata([(x,y,z),(x+w,y,z),(x+w,y+h,z),(x,y+h,z)],[],[(0,1,2,3)])
    d.materials.append(color)
    o=bpy.data.objects.new('Divider',d)
    scene.collection.objects.link(o)
    o.visible_shadow=False
    o.visible_diffuse=False
    o.visible_glossy=False
    o.visible_transmission=False
labels={}
txt('RX-78-2   /   PARTS INDEX',.82,-1.14,.817,white)
total=len(instances)
txt(f"EXCEED MODEL TRINITY    /    {len(masters['meshes'])} MESHES    /    {total} PIECES",27.15,-.744,.319,gray,'RIGHT')
txt(f'{len(combined)} IN COMBINED     +     {total-len(combined)} SET ASIDE',27.15,-1.163,.28,yellow,'RIGHT')
bar(.82,-1.54,26.36,.019,rule)
y=-2.27
for index,kit in enumerate(('Armor','Frame','Cockpit'),1):
    path=root/'checkpoints'/f'{kit}.blend'
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n.startswith(kit+'_')]
    pieces=sorted(dst.objects,key=lambda o:o['part_id'])
    ids={o['part_id'] for o in pieces}
    if (len(ids)!=len(pieces) or ids.intersection(labels) or ids!={r['id'] for r in read(kit)}
            or len(ids)!=audited[kit]['pieces']):
        raise ValueError(f'Unexpected or duplicate part IDs in {kit}')
    print(kit,len(pieces))
    group=bpy.data.collections.new(kit)
    scene.collection.children.link(group)
    txt(f'0{index}',.83,y,.47,yellow)
    txt(kit.upper(),1.77,y,.48,white)
    txt(f'{len(pieces)} PARTS',27.15,y,.304,gray,'RIGHT')
    y-=.31
    for i,ob in enumerate(pieces):
        key=ob['part_id']
        source=masters['meshes'][instances[key]]
        if (ob['geometry_id']!=instances[key] or len(ob.data.vertices)!=source['vertices']
                or len(ob.data.polygons)!=source['faces']):
            raise ValueError(f'Stale geometry for {key}')
        group.objects.link(ob)
        ob.hide_render=False
        ob.hide_viewport=False
        ob.hide_set(False)
        x=.82+(i%10)*2.64
        yy=y-(i//10)*2.49
        # The thumbnail normalization is limited to this disposable scene.
        q=Vector((.9,-1.4,.75)).to_track_quat('Z','Y').inverted()
        if key.endswith('_R'):
            q=Vector((-.9,-1.4,.75)).to_track_quat('Z','Y').inverted()
        # The instrument print faces +Y, the hatch artwork faces -Z.
        # Present the working face without altering the linked master.
        if ob['part_id'] in ('Cockpit_02_B','Cockpit_09'):
            q=Vector((-.25,1.6,.32)).to_track_quat('Z','Y').inverted()
        if ob['part_id'].startswith('Cockpit_17'):
            q=Vector((.48,-.52,-1.44)).to_track_quat('Z','Y').inverted()
        if ob['part_id'] in ('Frame_07','Frame_08','Armor_01_L','Armor_01_R'):
            side=-1 if ob['part_id'] in ('Frame_07','Armor_01_R') else 1
            q=Vector((1.2*side,-1.28,.75)).to_track_quat('Z','Y').inverted()
        # Show both forks of the thin cannon surrounds and both painted
        # collar windows from the exterior, in mirrored three-quarter views.
        if key in ('Frame_07_Rim','Frame_08_Rim','Armor_29','Armor_30','Armor_32','Armor_33'):
            side=-1 if key in ('Frame_07_Rim','Armor_29','Armor_32') else 1
            q=Vector((1.5*side,-.65,.51)).to_track_quat('Z','Y').inverted()
        if key in ('Frame_10','Frame_11','Armor_26'):
            q=Vector((.22 if key!='Frame_10' else -.22,-1.6,.26)).to_track_quat('Z','Y').inverted()
        co=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
        ob.data.vertices.foreach_get('co',co)
        co=co.reshape(-1,3)@np.asarray(q.to_matrix()).T
        bb0,bb1=co.min(axis=0),co.max(axis=0)
        w,h,depth=bb1-bb0
        scale=min(2.19/max(w,.001),1.745/max(h,.001),4.8/max(depth,.001))
        ob.rotation_euler=q.to_euler()
        ob.scale=(scale,)*3
        ob.location=Vector((x+1.313,yy-.945,0))-Vector((bb1+bb0)*(.5*scale))
        labels[key]=txt(key,x+1.313,yy-2.15,.248,white if key in combined else yellow,'CENTER')
        bar(x+.097,yy-2.294,2.40,.012,rule)
    y-=math.ceil(len(pieces)/10)*2.49+.59

if labels.keys()!=instances.keys():
    raise ValueError('The index must include every instance in Parts.json exactly once')
txt('GOLD IDS    /    SET ASIDE FOR COMBINED MODE',.84,y+.14,.262,yellow)
txt('PARTS SCALED INDIVIDUALLY',27.14,y+.14,.247,gray,'RIGHT')
height=-y+.464
bar(-1,-height-1,31,height+2,paper,-4)
bpy.context.view_layer.update()
for label in labels.values():
    if label.dimensions.x>2.34:
        label.data.size*=2.34/label.dimensions.x
print(f'Parts index: {len(labels)} distinct IDs, {len(combined)} installed in Combined')
cam=bpy.data.cameras.new('Index')
cam.type='ORTHO';cam.ortho_scale=height
obj=bpy.data.objects.new('Index',cam)
scene.collection.objects.link(obj)
obj.location=(14,-height*.5,16)
scene.camera=obj
for aim,energy,color,size in [((-.46,.61,1),2.8,(1,.93,.87),.52),((.85,-.1,.72),1.7,(.7,.84,1),.6),((-.45,.84,-.76),3.1,(.82,.93,1),.4)]:
    lamp=bpy.data.lights.new('Sun','SUN')
    lamp.energy=energy;lamp.color=color;lamp.angle=size
    o=bpy.data.objects.new('Sun',lamp)
    o.rotation_euler=Vector(aim).to_track_quat('Z','Y').to_euler()
    scene.collection.objects.link(o)
render.setup(scene,round(height*92),10,28/height)
args.output.parent.mkdir(parents=True,exist_ok=True)
render.still(scene,args.output.resolve())
