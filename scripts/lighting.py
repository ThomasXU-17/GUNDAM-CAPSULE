import bpy
from mathutils import Vector

def setup(scene,center,span):
    w=scene.world=bpy.data.worlds.new('Studio')
    w.use_nodes=True
    w.node_tree.nodes.get('Background').inputs['Color'].default_value=(.5,.57,.69,1)
    w.node_tree.nodes.get('Background').inputs['Strength'].default_value=.48
    col=bpy.data.collections.new('Studio')
    scene.collection.children.link(col)
    for name,xyz,color,size,power in [
        ('Key',(-.7,-1.15,1.34),(1,.93,.86),.92,33),
        ('Fill',(1.28,-.6,.6),(.72,.84,1),.8,16),
        ('Rim',(.4,.82,1.05),(.85,.92,1),.68,46),
        ('Bounce',(-.75,.05,.05),(.72,.81,1),.46,6)]:
        lamp=bpy.data.lights.new(name,'AREA')
        lamp.energy=power*span**2
        lamp.shape='DISK';lamp.size=size*span
        lamp.color=color
        obj=bpy.data.objects.new(name,lamp)
        col.objects.link(obj)
        obj.location=Vector(xyz)*span+center
        obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
    # Seamless slate backdrop, preserving contact shadows.
    m=bpy.data.meshes.new('Sweep')
    z=0
    m.from_pydata([(-160,-160,z),(160,-160,z),(160,160,z),(-160,160,z)],[],[(0,1,2,3)])
    mat=bpy.data.materials.new('Slate')
    mat.use_nodes=True
    mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.057,.075,.102,1)
    mat.diffuse_color=(.057,.075,.102,1)
    m.materials.append(mat)
    ground=bpy.data.objects.new('StudioFloor',m)
    col.objects.link(ground)
    ground.hide_select=True
    col.hide_viewport=True
    return col
