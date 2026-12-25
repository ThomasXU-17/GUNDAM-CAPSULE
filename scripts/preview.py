"""Create one seven-view Blender plate per assembly. Checkpoints remain read-only."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import bpy
from mathutils import Quaternion, Vector
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import render
from release_version import RELEASE_TAG

def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))

settings=read('configs/render.json')
modes=read('configs/model.json')['modes']
W,H=4200,2700
HERO={'Armor':1782, 'Frame':1782, 'Cockpit':2130, 'Combined':1488}
cache=ROOT/'cache/plates'
cache.mkdir(parents=True,exist_ok=True)
views=[('FRONT',(0,-1,0)),('PROFILE',(1,0,0)),('BACK',(0,1,0)),
       ('TOP',(0,0,1)),('DETAIL',(-1,-1,0)),('REAR  3/4',(-.95,1.33,.65))]

# Subject, direction, centre and field width of each tight inset.
insets={
    'Cockpit': ('PILOT',(1.18,-1.45,.776),(0,-1.21,3.41),2.81),
    'Frame': ('OPTICS',(-.79,-1.27,.51),(0,-.99,3.99),3.17),
    'Armor': ('VISOR',(-.94,-1.28,.105),(0,-1.36,3.565),3.27),
    'Combined': ('HELMET',(-1.16,-1.27,.013),(0,-1.18,7.45),4.03),
}

def frames(mode):
    left=HERO[mode]
    yield 'Hero', settings['views'][mode], (0,0,left,H)
    cols=2 if mode=='Cockpit' else 3
    w=(W-left)//cols
    h=H//(6//cols)
    for i,(name,d) in enumerate(views):
        if name=='DETAIL':name,d=insets[mode][:2]
        yield name,d,(left+i%cols*w,i//cols*h,w,h)

def aim(d):
    if d[0]==d[1]==0:
        return Quaternion((1,0,0),math.pi if d[2]<0 else 0)
    return Vector(d).to_track_quat('Z','Y')

def project(objects,q):
    # Evaluate the exact projected hull, including the tips of both antennae.
    rot=np.asarray(q.inverted().to_matrix())
    lo=np.full(3,np.inf)
    hi=-lo
    for obj in objects:
        pts=np.empty(3*len(obj.data.vertices),dtype=np.float32)
        obj.data.vertices.foreach_get('co',pts)
        mat=np.asarray(obj.matrix_world)
        xyz=pts.reshape(-1,3)@(rot@mat[:3,:3]).T+rot@mat[:3,3]
        lo=np.minimum(lo,xyz.min(axis=0))
        hi=np.maximum(hi,xyz.max(axis=0))
    return q@Vector((lo+hi)*.5),hi-lo

def capture(mode,directory,quick):
    path=ROOT/'checkpoints'/(mode+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False)
    scene=bpy.context.scene
    assert scene.name==mode
    bpy.context.view_layer.update()
    parts=[o for o in scene.objects if 'part_id' in o and not o.hide_render]
    lamps=[o for o in scene.objects if o.type=='LIGHT']
    floor=bpy.data.objects['StudioFloor']
    cam=scene.camera
    initial=cam.rotation_euler.to_quaternion()
    original=cam.location-(initial@Vector((0,0,cam.data.ortho_scale*3/max(1,scene.render.resolution_x/scene.render.resolution_y))))
    studio=[(lamp,lamp.location-original) for lamp in lamps]
    render.setup(scene,900,5 if quick else settings['board']['samples'])
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    scene.render.use_persistent_data=True
    sizes=[]
    for i,(_,d,(_,_,w,h)) in enumerate(frames(mode)):
        center,bbox=project(parts,aim(d))
        inner=(w-150,h-600) if not i else (w-110,h-200)
        sizes.append([center,min(inner[0]/bbox[0],inner[1]/bbox[1]),bbox])
    # The three principal elevations use one common scale.
    common=min(sizes[i][1] for i in (1,2,3))
    for i in (1,2,3):sizes[i][1]=common
    for i,(name,d,(x,y,w,h)) in enumerate(frames(mode)):
        center,scale,bbox=sizes[i]
        q=aim(d)
        if not i:
            cx,cy=0,91
            ww,hh=w,h
        else:
            cx,cy=0,0
            ww,hh=w-36,h-122
        # A margin test catches clipping before committing the plate.
        if i==5:
            center=Vector(insets[mode][2])
            scale=ww/insets[mode][3]
        else:
            assert bbox[0]*scale<ww-25 and bbox[1]*scale<hh-2*abs(cy)-20
        cam.data.ortho_scale=max(ww,hh)/scale
        cam.rotation_euler=q.to_euler()
        cam.location=center+q@Vector((cx/scale,cy/scale,33))
        cam.data.clip_end=400
        scene.render.resolution_x=round(ww*(.45 if quick else 1))
        scene.render.resolution_y=round(hh*(.45 if quick else 1))
        floor.hide_render=bool(i)
        scene.render.film_transparent=bool(i)
        for lamp,offset in studio:
            if mode=='Cockpit':
                lamp.visible_glossy=(i!=5 or lamp.name=='Rim')
            lamp.location=center+q@initial.inverted()@offset
            lamp.rotation_euler=(center-lamp.location).to_track_quat('-Z','Y').to_euler()
        print(mode,name,'scale',round(scale,2),flush=True)
        if not quick and mode=='Cockpit':
            scene.cycles.samples=settings['board']['samples']*(3 if i==5 else 2)
        render.still(scene,directory/f'{i}.png')
    scene.render.use_persistent_data=False

def link(name,data,xyz=(0,0,0)):
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location=xyz
    return obj

def srgb(h):
    def convert(x):
        return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
    return tuple(convert(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)

def emission(color,file=None):
    mat=bpy.data.materials.new('Plate')
    if not mat.node_tree:mat.use_nodes=True
    graph=mat.node_tree
    graph.nodes.clear()
    emit=graph.nodes.new('ShaderNodeEmission')
    emit.inputs[0].default_value=srgb(color)
    node=graph.nodes.new('ShaderNodeOutputMaterial')
    graph.links.new(emit.outputs[0],node.inputs[0])
    if file:
        uv=graph.nodes.new('ShaderNodeTexCoord')
        tex=graph.nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(str(file))
        graph.links.new(uv.outputs['Generated'],tex.inputs[0])
        mix=graph.nodes.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=srgb(color)
        graph.links.new(tex.outputs['Alpha'],mix.inputs[0])
        graph.links.new(tex.outputs['Color'],mix.inputs[2])
        graph.links.new(mix.outputs[0],emit.inputs[0])
    return mat

def rect(x,y,w,h,mat,z=.1):
    verts=[(x,-y,z),(x,-y-h,z),(x+w,-y-h,z),(x+w,-y,z)]
    mesh=bpy.data.meshes.new('Panel')
    mesh.from_pydata(verts,[],[(0,1,2,3)])
    mesh.materials.append(mat)
    return link('Panel',mesh)

def font(file):
    path=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'/file
    if path.exists():return bpy.data.fonts.load(str(path))
    return bpy.data.fonts.get('Bfont Regular') or bpy.data.fonts[0]

def title(s,x,y,height,face,mat,align='LEFT',space=1,max_width=None):
    line=bpy.data.curves.new('Label','FONT')
    line.body=s
    line.align_x=align
    line.align_y='CENTER'
    line.font=face
    line.space_character=space
    line.size=100
    line.materials.append(mat)
    ob=link(s,line,(x,-y,.6))
    bpy.context.view_layer.update()
    f=height/max(.01,ob.dimensions.y)
    if max_width:f=min(f,max_width/ob.dimensions.x)
    ob.scale=(f,f,f)

def plate(mode,directory,out,version,quick):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.name=mode+' | Orthographic views'
    camera=bpy.data.cameras.new('Plate')
    camera.type='ORTHO'
    camera.ortho_scale=W
    scene.camera=link('Camera',camera,(W/2,-H/2,12))
    bw=settings['board']
    render.setup(scene,bw['height'],3 if quick else 8,W/H)
    scene.render.resolution_x=bw['width']
    assert bw['width']*H==bw['height']*W
    scene.cycles.use_denoising=False
    scene.cycles.use_adaptive_sampling=False
    scene.cycles.max_bounces=0
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    paper='CAD5DF'
    white=emission('FAFCFF')
    ivory=emission('D2DFEB')
    gold=emission('FFCA44')
    dark=emission('122437')
    rule=emission('94A7B9')
    red=emission('B73932')
    navy=emission('152436')
    display=font('AGENCYB.TTF')
    sans=font('arialbd.ttf')
    mono=font('consolab.ttf')
    left=HERO[mode]
    rect(-10,-10,W+20,H+20,emission(paper),-.1)
    for i,(name,_,(x,y,w,h)) in enumerate(frames(mode)):
        ink=emission('35475B' if i==5 else paper,directory/f'{i}.png')
        if i==0:
            rect(x,y,w,h,ink)
            continue
        if i==5:
            ratio=(w-90)/(w-36)
            rect(x+45,y+16+(1-ratio)*(h-122)/2,w-90,(h-122)*ratio,ink)
        else:
            rect(x+18,y+16,w-36,h-122,ink)
        title(f'{i:02}',x+w*.5-122,y+h-64,26,mono,red,'RIGHT')
        rect(x+w*.5-92,y+h-83,3,37,rule,.5)
        title(name,x+w*.5-60,y+h-64,28,sans,dark,space=1.12)
        if x!=left:rect(x-1,y+35,2,h-70,rule,.4)
        if y:rect(x+35,y-1,w-70,2,rule,.4)
    rect(83,80,82,27,gold,.3)
    title('EXCEED MODEL TRINITY',199,93,31,sans,ivory,space=1.24)
    title('RX-78-2   /   '+mode.upper(),78,226,122,display,white,space=1.01,max_width=left-150)
    rect(0,H-143,left,143,navy,.4)
    manifest=read('manifests/'+mode+'.json')
    n=sum(o['installed'] for o in manifest)
    footer=f'{n:02} PARTS'
    if n<len(manifest):footer+=f'   +   {len(manifest)-n} SPARE'
    title(footer,83,H-73,32,sans,white,space=1.1)
    title('VERSION   '+version,left-80,H-73,31,mono,gold,'RIGHT',1.1,max_width=left-850)
    render.still(scene,out)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--milestone',help='New release tag, e.g. v0.1.0')
    ap.add_argument('--quick',action='store_true',help='Draft in cache only')
    ap.add_argument('--mode',choices=modes,help='Single-mode draft')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not args.quick and (not args.milestone or args.mode):
        ap.error('A release requires --milestone vA.B.C and renders all four modes.')
    if args.milestone is not None and not RELEASE_TAG.fullmatch(args.milestone):
        ap.error('Use three numbers without leading zeros, e.g. v0.1.0.')
    version=args.milestone or 'DRAFT'
    output=ROOT/'previews'/version
    if not args.quick and output.exists():
        ap.error('This release already exists. Choose a new version.')
    verified=read('manifests/assets.json')
    checks={r['scene']:r['sha256'] for r in verified}
    if not args.quick:
        library=hashlib.sha256((ROOT/'assets/Parts.blend').read_bytes()).hexdigest()
        if any(r.get('parts_sha256')!=library for r in verified):
            ap.error('Shared part library has changed. Run scripts/verify.py before publishing.')
    for mode in modes:
        if args.mode and args.mode!=mode:continue
        sha=hashlib.sha256((ROOT/'checkpoints'/(mode+'.blend')).read_bytes()).hexdigest()
        if not args.quick and checks.get(mode)!=sha:
            ap.error(f'{mode} has changed. Run scripts/verify.py before publishing.')
    import tempfile
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        staging=Path(tmp)
        for mode in modes:
            if args.mode and args.mode!=mode:continue
            directory=cache/mode
            directory.mkdir(exist_ok=True)
            capture(mode,directory,args.quick)
            plate(mode,directory,(cache if args.quick else staging)/(mode+'.png'),version,args.quick)
        if not args.quick:
            assert {p.name for p in staging.iterdir()}=={m+'.png' for m in modes}
            output.parent.mkdir(exist_ok=True)
            staging.rename(output)
            print('Saved release previews',output,flush=True)

if __name__=='__main__':
    main()
