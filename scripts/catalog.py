"""Make the parts index from the revised standalone files, without changing those files."""
import bpy, sys, json, math, numpy as np
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'scripts'))
import render

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.name='Parts Index'
combined={o['id'] for o in json.loads((root/'manifests/Combined.json').read_text())}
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
    o.visible_shadow=False
bar(-1,-40,31,42,paper,-4)
txt('RX-78-2   /   PARTS INDEX',.82,-1.14,.817,white)
masters=json.loads((root/'manifests/Parts.json').read_text(encoding='utf-8'))
total=len(masters['meshes'])+len(masters['shared_instances'])
txt(f"EXCEED MODEL TRINITY    /    {len(masters['meshes'])} MESHES    /    {total} PIECES",27.15,-.744,.319,gray,'RIGHT')
txt(f'{len(combined)} INSTALLED     +     {total-len(combined)} SET ASIDE',27.15,-1.163,.28,yellow,'RIGHT')
bar(.82,-1.54,26.36,.019,rule)
y=-2.27
for index,kit in enumerate(('Armor','Frame','Cockpit'),1):
    path=root/'checkpoints'/f'{kit}.blend'
    with bpy.data.libraries.load(str(path),link=False) as (src,dst):
        dst.objects=[n for n in src.objects if n.startswith(kit+'_')]
    pieces=sorted(dst.objects,key=lambda o:o['part_id'])
    print(kit,len(pieces))
    group=bpy.data.collections.new(kit)
    scene.collection.children.link(group)
    txt(f'0{index}',.83,y,.47,yellow)
    txt(kit.upper(),1.77,y,.48,white)
    txt(f'{len(pieces)} PARTS',27.15,y,.304,gray,'RIGHT')
    y-=.31
    for i,ob in enumerate(pieces):
        group.objects.link(ob)
        ob.hide_render=False
        ob.hide_viewport=False
        ob.hide_set(False)
        x=.82+(i%10)*2.64
        yy=y-(i//10)*2.49
        # The thumbnail normalization is limited to this disposable scene.
        q=Vector((.9,-1.4,.75)).to_track_quat('Z','Y').inverted()
        if ob['part_id'].endswith(('_L','_R')) and ob['instance']=='R':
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
        co=np.empty(len(ob.data.vertices)*3,dtype=np.float32)
        ob.data.vertices.foreach_get('co',co)
        co=co.reshape(-1,3)@np.asarray(q.to_matrix()).T
        bb0,bb1=co.min(axis=0),co.max(axis=0)
        w,h,depth=bb1-bb0
        scale=min(2.19/max(w,.001),1.745/max(h,.001),4.8/max(depth,.001))
        ob.rotation_euler=q.to_euler()
        ob.scale=(scale,)*3
        ob.location=Vector((x+1.313,yy-.945,0))-Vector((bb1+bb0)*(.5*scale))
        used=ob['part_id'] in combined
        code=ob['part_id'][len(kit)+1:].replace('_',' ').upper()
        txt(code,x+1.313,yy-2.15,.244,white if used else yellow,'CENTER')
        bar(x+.097,yy-2.294,2.40,.012,rule)
    y-=math.ceil(len(pieces)/10)*2.49+.59

txt('GOLD NUMBERS    /    OMITTED IN COMBINED MODE',.84,y+.14,.262,yellow)
txt('INDIVIDUAL VIEWS    /    NOT TO SCALE',27.14,y+.14,.247,gray,'RIGHT')
height=-y+.464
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
render.still(scene,root/'references/Parts_Index.png')
