"""Clocked lift-off bearings cut in C02, C17 and A28.

The narrow dimension of a double-flat axle clears the radial mouth only
with the moving member open. A full circular bore supports normal travel.
"""
from retainers import DESIGN,block,stock
from solid_mesh import Manifold

BEARINGS=DESIGN['lift_off']


def limits(name):
    d=BEARINGS[name]
    h,r,g=d['half_flat'],d['radius'],d['clearance']
    if not 0<g<h<h+g<r:
        raise ValueError('Incorrect bearing throat '+name)
    return h,h+g


def cut(key,body):
    half,mouth=limits('canopy')
    if key in ('Cockpit_02_C','Cockpit_02_D'):
        s=1 if key.endswith('_D') else -1
        # The wall carries the pin. The cap is removable vertically.
        for d in (-1,1):
            body-=stock(block((s*.685,-.246+d*(half+.027),3.981),(.146,.054,.111)))
    if key=='Cockpit_02_E':
        # Slide the canopy over the central coaming at the open angle.
        body-=stock(block((0,-.125,3.981),(1.226,.248,.235)))
        for s in (-1,1):
            body-=stock(block((s*.688,-.134,3.981),(.153,.237,2*mouth)))
    half,mouth=limits('chest')
    if key=='Cockpit_17':
        for s in (-1,1):
            # Relief behind the key takes the bottom of the bearing during withdrawal.
            body-=stock(block((s*.239,-.015,-.155),(.214,.14,.024)))
            # In the closed position hatch Z maps to chassis Y.
            for d in (-1,1):
                body-=stock(block((s*.239,.054,-.257+d*(half+.017)),(.223,.151,.034)))
    if key=='Armor_28':
        for s in (-1,1):
            body-=stock(block((s*.239,-3.314,.077),(.234,.274,2*mouth)))
    half,mouth=limits('leaf')
    if key=='Cockpit_17':
        for s in (-1,1):
            for y in (.548,.955):
                for d in (-1,1):
                    body-=stock(block((s*.365+d*(half+.005),y,-.267),(.010,.201,.048)))
    if key.startswith('Cockpit_17_Door_'):
        s=1 if key.endswith('_L') else -1
        for y in (.548,.955):
            # The flat has to be aligned beyond the normal open position.
            # The straight-down exit is blocked when displayed on the strut.
            from math import radians
            from placements import at,turn
            p=(s*.365,y,-.267)
            m=at(p,p,turn(1,s*radians(BEARINGS['leaf']['release_deg']-90)))
            slot=block((s*.396,y,-.267),(.068,.174,2*mouth))
            body-=stock(slot.transform(m[:3]))
    half,mouth=limits('foot')
    if key=='Frame_21_L':
        for s in (-1,1):
            for d in (-1,1):
                body-=stock(block((s*.132,d*(half+.015),0.),(.066,.03,.128)))
    if key=='Frame_21_Foot_L':
        from seats import pin
        body-=stock(pin((-.224,0,0),(.224,0,0),.0536,0))
        body-=stock(block((0.,0.,.112),(.446,2*mouth,.226)))
        # Central relief under the swinging case. Retain two journal cheeks.
        body-=stock(pin((-.102,0,0),(.102,0,0),.104,0))
        body-=stock(block((0.,0.,.092),(.204,.404,.278)))
    if key in ('Armor_28','Cockpit_03','Cockpit_04'):
        body=side_cover(key,body)
    return helmet(key,body) if key.startswith("Armor_") else body


def helmet(key,body):
    from hinges import JAW,CHEEK,NAPE
    from seats import pin
    from hinges import RAM,RAM_FOLD,CROWN
    if key in ('Armor_02_A','Armor_02_A_R'):
        s=1 if key=='Armor_02_A' else -1
        for d in (-1,1):
            body-=stock(block((s*.335,1.41+d*.076,2.07),(.113,.042,.181)))
    if key=='Armor_02_B':
        for s in (-1,1):
            x=s*.332
            body-=stock(pin((x-.056,*CROWN[1:]),(x+.056,*CROWN[1:]),.08745,0))
            body-=stock(block((x,1.487,2.07),(.121,.173,.113)))
    if key=='Armor_11':
        _,y,z=RAM
        # Ears outside the red cylinder, with a fan-shaped channel
        # behind the cross pin for the return line and the lower barrel.
        channel=Manifold.batch_hull([
            block((0,y+(a+.73)/2,z+b),(.410,.73-a,.019))
            for a,b in ((-.278,.34),(-.258,-.196),(-.065,-.432),
                        (.124,-.816),(.391,-1.123))])
        body-=stock(channel)
        body-=stock(pin((-.35,y,z),(.35,y,z),.08455,0))
        body-=stock(block((0,y,z+.122),(.698,.115,.250)))
    if key=='Armor_11_Ram':
        from placements import at,turn
        from math import radians
        r=at(RAM,RAM,turn(0,radians(RAM_FOLD)))[:3]
        for s in (-1,1):
            for d in (-1,1):
                tool=block((s*.268,RAM[1]+.074*d,RAM[2]),(.139,.036,.192))
                body-=stock(tool.transform(r))
    _,y,z=JAW
    if key=='Armor_26':
        for d in (-1,1):
            body-=stock(block((0,y+.046*d,z),(.454,.024,.124))-
                        block((0,y,z),(.212,.16,.17)))
    if key=='Armor_18':
        body-=stock(pin((-.238,y,z),(.238,y,z),.0555,0))
        body-=stock(block((0,y+.058,z),(.456,.12,.071)))
    x,y,z=CHEEK
    if key in ('Armor_19','Armor_20'):
        s=1 if key=='Armor_20' else -1
        body-=stock(pin((s*x,y,.780),(s*x,y,1.053),.0615))
        # Leave axial clearance for the rounded foot of the yoke.
        body-=stock(pin((s*x,y,.623),(s*x,y,.83025),.113))
    _,y,z=NAPE
    if key=='Armor_01_C':
        # Trim the inner edge along the arc of the rear hatch rim.
        body-=stock(pin((-.96,y,z),(.96,y,z),1.4484,0) ^
                    block((0,1.539,1.638),(1.92,.447,.102)))
    if key in ('Armor_01_L','Armor_01_R'):
        body-=stock(pin((-.963,y,z),(.963,y,z),.156,0))
    for s in (-1,1):
        if key=='Armor_01_Frame':
            for d in (-1,1):
                body-=stock(block((s*.553,y,z+d*.059),(.268,.153,.030)))
        if key=='Armor_01_D':
            a,b=sorted((s*.244,s*.42365))
            body-=stock(pin((a,y,z),(b,y,z),.194,0))
            x=s*.548
            body-=stock(pin((x-.14,y,z),(x+.14,y,z),.0704,0))
            body-=stock(block((x,y,z-.081),(.274,.091,.17)))
    return body


def side_cover(key,body):
    """The two chest flaps are removed outwards, when horizontal (M13)."""
    from hinges import FLAP
    from seats import pin
    from placements import cockpit, translate
    import numpy as np
    x,y,z=FLAP
    half,mouth=limits('flap')
    r=BEARINGS['flap']['radius']
    g=BEARINGS['flap']['clearance']
    if key=='Armor_28':
        for s in (-1,1):
            def base(tool):
                return stock(tool.translate((0,0,-4.12)))
            for d in (-1,1):
                u=y+d*.167
                pad=block((s*.981,u,z),(.282,.104,.148))
                end=pin((s*x,u-.052,z),(s*x,u+.052,z),.074,1)
                body+=base(pad+end)
            axle=pin((s*x,y-.177,z),(s*x,y+.177,z),r,1)
            body+=base(axle ^ block((s*x,y,z),(.14,.36,2*half)))
        return body
    s=1 if key.endswith('04') else -1
    t=np.linalg.inv(cockpit('Combined')[key])[:3]
    def local(tool):
        return stock(tool.transform(t))
    # The two bearing faces must keep clear of the adjacent fixed ears.
    for d in (-1,1):
        u=y+d*.17
        tool=pin((s*x,u-.057,z),(s*x,u+.057,z),.084,1)
        body-=local(tool+block((s*.997,u,z),(.245,.114,.168)))
    barrel=pin((s*x,y-.106,z),(s*x,y+.106,z),.103,1)
    shoulder=block((s*(x+.026),y,z-.083),(.136,.205,.125))
    body+=local(barrel+shoulder)
    body-=local(pin((s*x,y-.116,z),(s*x,y+.116,z),r+g,1))
    body-=local(block((s*x,y,z+.103),(2*mouth,.224,.211)))
    # Drill the two different landing points of the reused guard.
    for a,b in ((.527,-.696),(.288,.582)):
        u,v=s*(1.635+a),2.198+b
        body-=stock(pin((u,v,3.279),(u,v,3.532),.0546))
    return body
