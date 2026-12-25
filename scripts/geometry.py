"""Small parametric mesh toolkit. Every part becomes one mesh with a local origin."""
import bpy, bmesh, math
from math import pi,sin,cos,radians
from mathutils import Vector, Matrix, Euler
import materials

PREFIX='Armor'
OFFSET=(0,0,0)
COL=None
_CURRENT=None
_BM=None
_MATS=[]
OBJECTS=[]
_CHUNKS=[]
def chunk():
    global _BM
    if len(_BM.verts)>2200:
        _CHUNKS.append(_BM)
        _BM=bmesh.new()

def begin(prefix,collection,offset=(0,0,0)):
    global PREFIX,OFFSET,COL
    finish()
    PREFIX,OFFSET,COL=prefix,Vector(offset),collection
def part(number,name,suffix=''):
    global _CURRENT, _BM, _MATS
    finish()
    _CURRENT=(int(number),name,str(suffix))
    _MATS=[]
    _BM=bmesh.new()

def finish():
    global _CURRENT,_BM
    if not _CURRENT: return
    num,name,suffix=_CURRENT
    code=f'{PREFIX}_{num:02d}'+('_'+suffix if suffix else '')
    key=code+'_'+name
    assert len(_BM.verts),key
    assert not any(o.get('part_id')==code for o in OBJECTS),code
    if _CHUNKS:
        _CHUNKS.append(_BM)
        _BM=bmesh.new()
        for piece in _CHUNKS:
            tmp=bpy.data.meshes.new('Component')
            for m in _MATS:tmp.materials.append(materials.get(m))
            piece.to_mesh(tmp)
            piece.free()
            _BM.from_mesh(tmp)
            bpy.data.meshes.remove(tmp)
        _CHUNKS.clear()
    _BM.normal_update()
    origin=sum((v.co for v in _BM.verts),Vector())/len(_BM.verts)
    _BM.transform(Matrix.Translation(-origin))
    data=bpy.data.meshes.new(key)
    for mat in _MATS: data.materials.append(materials.get(mat))
    _BM.to_mesh(data)
    _BM.free()
    data.update()
    obj=bpy.data.objects.new(key,data)
    COL.objects.link(obj)
    obj.location=origin+OFFSET
    obj['part_id']=code
    obj['manual_number']=num
    obj['capsule']=PREFIX
    obj['item']=name
    obj['instance']=suffix
    obj['manual_ref']=f"CAPSULE.{('Armor','Frame','Cockpit').index(PREFIX)+1:02d} / {num:02d}"
    obj['assembly_xyz']=list(obj.location)
    OBJECTS.append(obj)
    _CURRENT=None
    return obj

def mesh(verts,faces,mat,bevel=0,smooth=False):
    if mat not in _MATS: _MATS.append(mat)
    idx=_MATS.index(mat)
    chunk()
    bm=_BM
    vs=[bm.verts.new(v) for v in verts]
    fs=[]
    for f in faces:
        if len(f)<3: continue
        face=bm.faces.new([vs[j] for j in f])
        fs.append(face)
        face.material_index=idx
    bmesh.ops.recalc_face_normals(bm,faces=fs)
    for f in fs: f.normal_update()
    edges={e for f in fs for e in f.edges}
    sharp=[e for e in edges if e.is_manifold and e.calc_face_angle(0)>.56]
    if bevel and bevel>0 and sharp:
        # The overlap clamp can collapse the middle belt into coincident edges.
        # Bound offsets before beveling (especially on thin fastener heads).
        bevel=min(bevel,min(e.calc_length() for e in edges)*.41)
        result=bmesh.ops.bevel(bm,geom=sharp,offset=bevel,segments=3 if bevel>.014 else 2,
                    affect='EDGES',profile=.5,clamp_overlap=True,material=idx)
        for f in result['faces']:
            if f.is_valid: f.smooth=True
    if smooth:
        for f in fs:
            if f.is_valid: f.smooth=True
        for e in edges:
            if e.is_valid and e.is_manifold and e.calc_face_angle(0)>.56:
                e.smooth=False

def poly(points,delta,mat,bevel=.012):
    pts=list(map(Vector,points))
    n=len(pts)
    mesh(pts+[p+Vector(delta) for p in pts],
        [list(reversed(range(n))), list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,bevel)
def box(center,size,mat,bevel=.02,rot=(0,0,0)):
    r=Euler(rot).to_matrix()
    x,y,z=[a*.5 for a in size]
    poly([Vector(center)+r@Vector((x*u,y*v,-z)) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))],r@Vector((0,0,2*z)),mat,bevel)
def rod(a,b,width,mat,bevel=.01,depth=None):
    a,b=Vector(a),Vector(b)
    if (a-b).length<1e-6:return
    box((a+b)*.5,(width,depth or width,(b-a).length),mat,bevel,(b-a).to_track_quat('Z','Y').to_euler())
def cyl(a,b,r,mat,n=32,bevel=.01,r2=None):
    a,b=Vector(a),Vector(b)
    if (a-b).length<1e-6:return
    q=(b-a).to_track_quat('Z','Y')
    if r2 is None:r2=r
    pts=[q@Vector((cos(i*2*pi/n),sin(i*2*pi/n),0)) for i in range(n)]
    sides=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    mesh([a+t*max(.0001,r) for t in pts]+[b+t*max(.0001,r2) for t in pts],
        [list(reversed(range(n))), list(range(n,n*2))]+sides,mat,min(bevel,.28*min(r,r2),.35*(b-a).length),n>=12)
def ball(center,r,mat,scale=(1,1,1)):
    if mat not in _MATS:_MATS.append(mat)
    M=Matrix.Translation(Vector(center))@Matrix.Diagonal(Vector((*scale,1)))
    vs=bmesh.ops.create_uvsphere(_BM,u_segments=24,v_segments=14,radius=r,matrix=M)['verts']
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index=_MATS.index(mat)
        f.smooth=True
def torus(center,axis,r,tube,mat,n=40):
    q=Vector(axis).to_track_quat('Z','Y')
    pts=[];fs=[];m=10
    for i in range(n):
        a=i*2*pi/n
        for j in range(m):
            b=j*2*pi/m;d=r+tube*cos(b)
            pts.append(Vector(center)+q@Vector((d*cos(a),d*sin(a),tube*sin(b))))
            k=i*m+j;l=i*m+(j+1)%m
            fs.append((k,l,(l+m)%(n*m),(k+m)%(n*m)))
    mesh(pts,fs,mat,0,True)
def line(points,r,mat):
    for a,b in zip(points,points[1:]):cyl(a,b,r,mat,12,0)
    for p in points[1:-1]:ball(p,r,mat)
def label(text,center,size,mat,rot=(pi/2,0,0),depth=.002,warp=None):
    curve=bpy.data.curves.new('Lettering','FONT')
    curve.body=str(text)
    curve.align_x='CENTER';curve.align_y='CENTER'
    curve.size=size;curve.extrude=depth;curve.resolution_u=3
    ob=bpy.data.objects.new('Lettering',curve)
    COL.objects.link(ob)
    dg=bpy.context.evaluated_depsgraph_get()
    result=ob.evaluated_get(dg)
    tmp=result.to_mesh()
    if mat not in _MATS:_MATS.append(mat)
    M=Matrix.Translation(Vector(center))@Euler(rot).to_matrix().to_4x4()
    # Only the caps and side walls of one inscription share duplicate positions.
    # Keep the visible surface intact and let the reverse enter the substrate.
    shared={}
    verts=[]
    for v in tmp.vertices:
        p=v.co.copy()
        if p.z<0:
            p.z-=.010
        key=tuple(round(co,7) for co in p)
        if key not in shared:
            shared[key]=_BM.verts.new(warp(M@p) if warp else M@p)
        verts.append(shared[key])
    for p in tmp.polygons:
        try: _BM.faces.new([verts[i] for i in p.vertices]).material_index=_MATS.index(mat)
        except ValueError:pass
    result.to_mesh_clear()
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.curves.remove(curve)
