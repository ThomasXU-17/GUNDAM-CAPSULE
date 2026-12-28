"""A01. Two removable side arms with a keyed centre pivot and a split outer stud.

The instructions show the pivot, an open web and the outward-facing plug.
The bearing flats, pin and depth stops are an inferred serviceable design.
All dimensions below refer to the untilted helmet.
"""
from math import cos, sin, radians, atan2
from pathlib import Path
import json
from placements import translate, turn

SPEC=json.loads((Path(__file__).resolve().parents[1]/'configs/mechanisms.json').read_text(
    encoding='utf-8-sig'))['helmet_link']
X,Y,Z=SPEC['axis']
ANGLE=SPEC['open_deg']
R=SPEC['axle']
FLAT=SPEC['flat']
GAP=SPEC['clearance']
SHOULDER=SPEC['shoulder']
ROOT=SPEC['stud_origin']


def mount(s):
    return (s*X,Y,Z)


def blade(s):
    """Arm coordinates. +X points to the socket, +Z is up on both sides."""
    return translate(*mount(s)) @ turn(2,radians(-ANGLE if s==1 else 180+ANGLE))


def plug(s,side):
    from retainers import SplitPin
    b=blade(s)
    return SplitPin('Armor_01_Arm_'+side,tuple(b[:3,3]+ROOT*b[:3,0]),
                    tuple(b[:3,0]),(0.,0.,1.),**SPEC['stud'])


def carrier(s):
    from geometry import box, cyl, rod
    x,y,z=mount(s)
    # Recessed bridge between the centre and the two journal cheeks.
    rod((s*.445,1.414,z),(s*.785,1.293,z),.119,'dark',.012,.205)
    box((s*.759,1.299,z),(.184,.129,.326),'dark',.016)
    for d in (-1,1):
        h=z+d*.135
        rod((s*.757,1.302,h),(x,y,h),.121,'dark',.008,.062)
        cyl((x,y,h-.031),(x,y,h+.031),.071,'gunmetal',48,.006)
    cyl((x,y,z-.139),(x,y,z+.139),R,'steel',64,.003)


def draw_arm(s,side):
    from geometry import box, cyl, part
    part(1,'Swivel_Link','Arm_'+side)
    x,y,z=mount(s)
    b=blade(s)
    cyl((x,y,z-.1025),(x,y,z+.1025),.078,'dark',64,.005)
    ang=atan2(b[1,0],b[0,0])
    def rib(a,c,w,h,material='dark',bevel=.006):
        box(b[:3,3]+b[:3,0]*(a+c)/2,(c-a,w,h),material,bevel,(0,0,ang))
    rib(.019,SHOULDER,.116,.188)
    # Rectangular key prevents the shell from spinning on the round stud.
    rib(.297,SHOULDER,.175,.206,'gunmetal')
    rib(.343,ROOT,.144,.164,'dark',.004)


def sleeve(s,sidepoint):
    from geometry import box, rod, cyl
    b=blade(s)
    ang=atan2(b[1,0],b[0,0])
    def at(t):
        return b[:3,3]+b[:3,0]*t
    tip=ROOT+SPEC['stud']['end']+.062
    box(at((SHOULDER+GAP+tip)/2),(tip-SHOULDER-GAP,.222,.232),
        'dark',.012,(0,0,ang))
    for t in (.466,tip-.056):
        x,y,z=at(t)
        rod((x,y,z),sidepoint(y,z,-.054),.106,'dark',.01,.154)
    # Two short ribs continue into the inside return flange of the vent.
    for z in (.28,1.33):
        # The leading return follows the inside of the shell above and
        # below the arm socket. Step inboard only behind the heat sinks.
        rod((s*1.389,-.37,z),sidepoint(-.37,z,-.035),.114,'dark',.016)
        rod((s*1.21,.458,z),sidepoint(.458,z,-.035),.114,'dark',.016)
        rod((s*1.388,-.61,z),(s*1.406,.042,z),.122,'dark')
        rod((s*1.414,.010,z),(s*1.206,.182,z),.127,'dark')
        rod((s*1.213,.159,z),(s*1.223,.69,z),.137,'dark')
        if z<1.:
            rod((s*1.223,.69,z),sidepoint(.96,z,-.048),.108,'gunmetal',.011)
            cyl((s*1.185,.68,z-.118),(s*1.185,.68,z+.118),.11,'steel')


def cut(key,body):
    from retainers import stock,block
    from seats import pin
    for s,side in ((1,'L'),(-1,'R')):
        x,y,z=mount(s)
        b=blade(s)
        def slot(a,c,w,h):
            return stock(block(((a+c)/2,0.,0.),(c-a,w,h)).transform(b[:3]))
        if key=='Armor_01_Frame':
            for d in (-1,1):
                body-=stock(block((x,y+d*(FLAT+.015),z),(.087,.030,.209)))
        if key=='Armor_01_Arm_'+side:
            body-=stock(pin((x,y,z-.12),(x,y,z+.12),R+GAP))
            body-=slot(-.12,.0,2*(FLAT+GAP),.24)
            body-=slot(.124,.262,.173,.086)
        if key=='Armor_01_D':
            # Clearance around the cheeks until the hatch has swung below
            # them. Keep the outside return and the inset fasteners.
            body-=stock(pin((x,y,1.262),(x,y,1.695),.080))
            body-=stock(block((s*.846,1.265,1.49),(.21,.196,.456)))
            body-=stock(block((s*.71,1.278,1.49),(.184,.178,.456)))
        if key=='Armor_01_'+side:
            body-=slot(-.29,.142,.178,.35)
            # Pull the shell outwards past the locating shoulder. Leave
            # the tongue recess and the sprung pin bore on the inner hub.
            body-=slot(-.29,SHOULDER+.0002,.179,.210)
            body-=stock(block((0,1.485,.949),(2.002,.25,1.637)))
            # Bevel the last millimetre of the trailing corner under the
            # RX band. The closest approach is inside the sweep at ~9°.
            body-=stock(block((0.,0.,.15),(2.426,.39,.30)).rotate(
                (-44,0,0)).translate((0.,1.36,1.642)))
            body-=stock(block((0,1.464,.935),(1.916,.476,1.518)))
            body-=stock(pin((x,y,1.261),(x,y,1.624),.088))
            body-=slot(.19,ROOT+GAP,.144+2*GAP,.164+2*GAP)
    return body
