"""Fixed-camera pitch comparisons from the actual drivers in both checkpoints.

Run in background Blender after neck_check.py. Output goes to the local review,
separate from the four neutral seven-view milestone plates.
"""
import csv
import hashlib
from pathlib import Path
import sys

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import preview as board
import render
from neck_rig import ANGLE, CONTROL

REVIEW=ROOT/'cache/viewer/review'
TABLE=ROOT/'references/data/engineering/assembly'
W,H=2520,1780
CW=W//3
LEVELS=((207,775),(989,671))


def capture(mode,rig,angles,folder,quick):
    bpy.ops.wm.open_mainfile(filepath=str(ROOT/'checkpoints'/(mode+'.blend')),load_ui=False)
    scene=bpy.context.scene
    assert scene.name==mode
    ctrl=scene.objects[CONTROL]
    parts={o['part_id']:o for o in scene.objects if 'part_id' in o and not o.hide_render}
    assert sorted(parts)==rig['shown']
    cam=scene.camera
    initial=cam.rotation_euler.to_quaternion()
    origin=cam.location-initial@Vector((0,0,cam.data.ortho_scale*3/max(1,scene.render.resolution_x/scene.render.resolution_y)))
    lamps=[(ob,ob.location-origin) for ob in scene.objects if ob.type=='LIGHT']
    render.setup(scene,800,5 if quick else board.settings['board']['samples'])
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    scene.render.use_persistent_data=True
    scene.objects['StudioFloor'].hide_render=True
    quick_factor=.5 if quick else 1.
    isolated={'Frame_15','Frame_03_Neck','Frame_06'}|{j[k] for j in rig['links'] for k in ('rod','sleeve')}
    def pitch(value):
        ctrl[ANGLE]=float(value)
        ctrl.update_tag()
        bpy.context.view_layer.update()
    for row,(keys,direction) in enumerate(((rig['head'],(1,-.33,.062)),(isolated,(.26,-1,.20)))):
        q=board.aim(direction)
        for key,part in parts.items():
            part.hide_render=bool(row and key not in isolated)
        h=LEVELS[row][1]
        # Use a single camera enclosing all three poses. Reframing each head
        # independently would hide the movement relative to the shoulder.
        lo=Vector((100,100,100))
        hi=-lo
        for angle in angles:
            pitch(angle)
            center,dimensions=board.project([parts[k] for k in keys],q)
            c=q.inverted()@center
            for i in range(3):
                lo[i]=min(lo[i],c[i]-dimensions[i]*.5)
                hi[i]=max(hi[i],c[i]+dimensions[i]*.5)
        span=hi-lo
        center=(lo+hi)*.5
        if not row:
            center.y-=span.y*.135
        scale=max(span.x*1.13,span.y*CW/h*(1.40 if not row else 1.10))
        center=q@center
        scene.render.resolution_x=round(CW*quick_factor)
        scene.render.resolution_y=round(h*quick_factor)
        cam.data.ortho_scale=scale
        cam.rotation_euler=q.to_euler()
        cam.location=center+q@Vector((0,0,33))
        for lamp,offset in lamps:
            lamp.location=center+q@initial.inverted()@offset
            lamp.rotation_euler=(center-lamp.location).to_track_quat('-Z','Y').to_euler()
        for col,angle in enumerate(angles):
            pitch(angle)
            render.still(scene,folder/f'{row}-{col}.png')
    scene.render.use_persistent_data=False


def sheet(mode,angles,rows,folder,quick):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    cam=bpy.data.cameras.new('Review')
    cam.type='ORTHO'
    cam.ortho_scale=W
    scene.camera=board.link('Camera',cam,(W/2,-H/2,20))
    render.setup(scene,H//2 if quick else H,3 if quick else 24,W/H)
    scene.render.resolution_x=W//2 if quick else W
    scene.cycles.use_denoising=scene.cycles.use_adaptive_sampling=False
    scene.cycles.max_bounces=0
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    rect,title,ink=board.rect,board.title,board.emission
    display,sans,mono=map(board.font,('AGENCYB.TTF','arialbd.ttf','consolab.ttf'))
    white,navy,muted,rule,accent,gold=map(ink,('FBFCFF','11243A','A7C3D9','9CABB9','AD2E29','FFD249'))
    rect(-10,-10,W+20,H+20,navy,-.3)
    rect(54,42,17,39,gold)
    title('RX-78-2   /   '+mode.upper(),100,62,49,display,white)
    title('NECK PITCH      /      F15  +  4 × F17',W-55,62,29,mono,gold,'RIGHT')
    rect(0,120,W,87,ink('F4F7FA'))
    for col,(angle,word) in enumerate(zip(angles,('LOOK UP','CENTRE','LOOK DOWN'))):
        x=col*CW
        caption=f'{angle:+g}°' if angle else '0°'
        title(word,x+CW/2-39,164,25,sans,navy,'RIGHT',space=1.10)
        title(caption,x+CW/2+35,164,34,mono,accent)
        for row,(y,h) in enumerate(LEVELS):
            rect(x,y,CW,h,ink('E0E9F1' if not row else 'CEDDEB',folder/f'{row}-{col}.png'))
        if col:
            rect(x-1,135,2,827,rule,.3)
            rect(x-1,1008,2,633,rule,.3)
        for i,leg in enumerate(('Front','Rear')):
            values={float(r['extension_mm']) for r in rows if r['mode']==mode
                    and leg in r['rod'] and float(r['angle_deg'])==angle}
            assert values and max(values)-min(values)<1.e-5
            value=min(values)
            stroke='0.00' if abs(value)<.005 else f'{value:+.2f}'
            center=x+CW*(.27+.46*i)
            title(leg.upper(),center-44,H-60,22,sans,muted,'RIGHT',space=1.1)
            title(stroke+' mm',center-18,H-61,25,mono,white)
    render.still(scene,REVIEW/(mode+'Pitch'+('-draft' if quick else '')+'.png'))


if __name__=='__main__':
    quick='--quick' in sys.argv
    REVIEW.mkdir(parents=True,exist_ok=True)
    data=board.read('references/data/engineering/assembly/Pitch.json')
    for name,expected in data['inputs'].items():
        if hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()!=expected:
            raise ValueError('Stale pitch proof for '+name)
    for entry in board.read('manifests/assets.json'):
        path=ROOT/'checkpoints'/(entry['scene']+'.blend')
        if hashlib.sha256(path.read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError('Changed checkpoint '+str(path))
    with (TABLE/'Pitch.csv').open(encoding='utf-8-sig',newline='') as file:
        rows=list(csv.DictReader(file))
    for mode in ('Combined','Frame'):
        folder=ROOT/'cache/plates'/('Pitch'+mode)
        folder.mkdir(parents=True,exist_ok=True)
        rig=data['modes'][mode]
        angles=(rig['limits'][0],0.,rig['limits'][1])
        capture(mode,rig,angles,folder,quick)
        sheet(mode,angles,rows,folder,quick)
