import bpy
from mathutils import Vector
import math
def frame(scene,objects,direction=(.75,-1.35,.46),scale=1.12):
    import numpy as np
    q=Vector(direction).to_track_quat('Z','Y')
    R=np.asarray(q.inverted().to_matrix())
    lo=np.full(3,1e8)
    hi=-lo
    for o in objects:
        if o.hide_render: continue
        verts=o.data.vertices
        xyz=np.empty(len(verts)*3,dtype=np.float32)
        verts.foreach_get('co',xyz)
        mat=np.asarray(o.matrix_world)
        pts=xyz.reshape(-1,3)@(R@mat[:3,:3]).T+R@mat[:3,3]
        lo=np.minimum(lo,pts.min(axis=0))
        hi=np.maximum(hi,pts.max(axis=0))
    center=q@Vector((lo+hi)*.5)
    span=float(max((hi[0]-lo[0])*scene.render.resolution_y/scene.render.resolution_x,hi[1]-lo[1]))*scale
    cam=bpy.data.cameras.new('Product')
    cam.type='ORTHO'
    cam.ortho_scale=span*max(1,scene.render.resolution_x/scene.render.resolution_y)
    obj=bpy.data.objects.new('Product',cam)
    scene.collection.objects.link(obj)
    scene.camera=obj
    obj.rotation_euler=q.to_euler()
    obj.location=center+Vector(direction).normalized()*span*3
    obj.hide_set(True)
    return center,span
