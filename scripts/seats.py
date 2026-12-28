"""Round bores, stepped sockets and the ventral door pocket.

Dimensions are in drawing units. Numerical clearance keeps the B-reps
separate after conversion to single precision. It is not printer compensation.
"""
from math import pi
from placements import turn, translate, head, MODEL
import numpy as np
from solid_mesh import Manifold, arrays, solid

RELIEF = .00065


def pin(a, b, radius, axis=2):
    distance = b[axis] - a[axis]
    r = turn(1,pi/2) if axis == 0 else turn(0,-pi/2) if axis == 1 else turn(0,0.)
    tool = Manifold.cylinder(distance, radius, radius, 64)
    return tool.transform((translate(*a) @ r)[:3])


def pocket(center, size):
    return Manifold.cube(size, True).translate(center)


def seats(key):
    if key == 'Armor_26':
        # F12 keys into the carrier while the side frames remain free
        # to come off again when the two barrels are installed at M30.
        from retainers import DESIGN, FIT
        q = DESIGN['mask_spine']
        z, width, height, back = q['brow_socket']
        yield pocket((0,back-.181,z),(width,.362,height))
        z, radius, back = q['optics_bore']
        yield pin((0,-1.67,z),(0,back,z),radius+FIT['bearing'],1)
    if key == 'Armor_08_L':
        # A08 is common to the two orientations. Mill a round bearing
        # in the datum of the deployed horizontal pin, clear its shoulder.
        from placements import frame,armor
        for side in ('L','R'):
            upper=frame('Combined')['Frame_16_'+side]
            target=np.linalg.inv(armor('Armor_08_'+side,'Support','Combined')) @ upper
            yield pin((-.3476,0,0),(.097,0,0),.09465,0).transform(target[:3])
        yield Manifold.sphere(.11595,56).transform(target[:3])
    if key == 'Frame_01_L':
        # #07 short end seats from below. The opposite counterbore accepts
        # the foot of #21 in the rear of the frame pedestal.
        yield pin((0,0,-.04), (0,0,.079), .143+RELIEF)
        yield pin((0,0,.074), (0,0,.293), .079+RELIEF)
        yield pin((0,0,.270), (0,0,.354), .072+RELIEF)
        yield pin((0,0,.344), (0,0,.465), .103+RELIEF)
    if key in ('Frame_18_L','Frame_19','Frame_20','Frame_21_L'):
        yield pin((0,0,-1.7), (0,0,-.242), .069+RELIEF)
    if key == 'Cockpit_01':
        # C12. The wheel support enters upright and tips around the axle.
        yield Manifold.batch_hull([pin((0,y,.408),(0,y,.59),.0909) for y in (.48,.702)])
        # Open the bottoms only. Leave the original shoulders and the two
        # catches for the feet intact. The narrow slot follows the tilt path.
        yield Manifold.batch_hull([pin((0,y,-.02),(0,y,.437),.069) for y in (.48,.702)])
        for sign in (-1,1):
            for x,y,r in ((.575,-1.51,.055),(.575,-1.80,.055),
                          (1.34,.48,.093),(1.34,-1.88,.093),(1.635,-1.25,.052),
                          (1.537,-.034,.040),(1.776,-1.312,.040)):
                yield pin((sign*x,y,-.02),(sign*x,y,.423),r)
    if key == 'Frame_14':
        # Lead-in for the front edge of the saddle during vertical head travel.
        yield pocket((0,-.731,.147),(.503,.359,.139))
        # A18 sweeps under the chin. A19/20 clear the flanks of the
        # optical carrier without cutting the front heat exchangers.
        yield pocket((0,-1.398,.066),(.450,.248,.246))
        for s in (-1,1):
            yield pocket((s*.934,-.784,1.078),(.246,.405,.576))
    if key == 'Cockpit_24_L':
        yield pin((.054,.48,.825), (.2475,.48,.825), .081+RELIEF, 0)
    if key == 'Cockpit_17':
        # The two leaves open into the space around #23, not into the casting.
        yield pocket((0,.755,-.252), (.706,.906,.313))
        yield pocket((0,.755,-.165), (.3216,.3976,.187))
        yield pocket((0,.738,-.106), (.2016,.2816,.163))
        for s in (-1,1):
            # Circular relief about the chest pivot. Preserve the full
            # through axle and clear the fixed leaves on #28.
            x=s*.239
            yield (pin((x-.107,.054,-.257),(x+.107,.054,-.257),.1125,0)
                   - pin((x-.12,.054,-.257),(x+.12,.054,-.257),.0689,0))
            yield pocket((s*.532,.434,.303),(.261,.18,.151))
    if key.startswith('Cockpit_17_Door_'):
        x = .365 if key.endswith('_L') else -.365
        yield pin((x,.307,-.267), (x,1.207,-.267), .020+RELIEF, 1)
        # Relieve the three fixed knuckles throughout the additional
        # rotation needed to align the flat above the normal opening.
        for y in (.39,.773,1.12):
            yield pin((x,y-.0455,-.267),(x,y+.0455,-.267),.043,1)
    if key == 'Armor_28':
        yield pin((-.351,-3.182,.077), (.351,-3.182,.077), .069+RELIEF, 0)
    if key in ('Frame_07','Frame_08'):
        # Downward-open guide for the crossbar of Frame 15. Both head
        # pitches are cut into the same unrotated hand of the cranial chassis.
        s = -1 if key=='Frame_07' else 1
        for mode in ('Frame','Combined'):
            local = np.linalg.inv(head(mode)) @ translate(z=MODEL['head_bottom'][mode])
            for x,w,r in ((.668,.161,.106),(.505,.170,.142)):
                slot = pocket((s*x,0,.083), (w,2*(r+RELIEF),.550))
                yield slot.transform(local[:3])
    if key in ('Cockpit_02_C','Cockpit_02_D'):
        # Shallow rebate where the front glazing bead leaves the sill.
        x=.666 if key.endswith('_D') else -.666
        yield pocket((x,-2.227,3.056),(.079,.048,.075))
    if key == 'Cockpit_02_E':
        # The rear coaming swings over the fixed centre tube and both bosses.
        yield pin((-.613,-.246,3.981), (.613,-.246,3.981), .1175, 0)
        for s in (-1,1):
            yield pin((s*.675-.111,-.246,3.981), (s*.675+.111,-.246,3.981), .051+RELIEF, 0)
    if key == 'Armor_05':
        for x,y in ((-.489,.731),(.489,.731)):
            yield pin((x,y,-.025), (x,y,.106), .073+RELIEF)


def register_fork(key, blank):
    """F02 / M12. Locate the fork with a round dowel and a relieved dowel.

    Each dowel seats in a round hole. Flats along the pitch direction leave
    the second one free to accommodate pitch variation while resisting yaw.
    The fork lifts vertically out of its slot before the saddle is fitted.
    """
    from retainers import DESIGN, FIT, profile, stock
    q=DESIGN['fork_register']
    r,z,top,h=(q[k] for k in ('radius','tip','root','lead'))
    y=q['centre_y']
    if not (0<h<r and 0<q['relieved_half_width']<r<q['half_pitch'] and top>z+h):
        raise ValueError('Invalid fork registers')
    for sign in (-1,1):
        x=sign*q['half_pitch']
        if key=='Frame_06':
            peg=profile([(z,r-h),(z+h,r),(top,r)])
            if sign>0:
                peg=peg ^ pocket((0,0,(z+top)*.5),(2*q['relieved_half_width'],3*r,top-z+.04))
            blank=blank+stock(peg.translate((x,y,0)))
        else:
            bore=pin((x,y,z-q['floor']),(x,y,top+.01),r+FIT['bearing'])
            blank=blank-stock(bore)
    return blank


def lock_hatch(key,blank):
    """C06 / C09. Cross pins on the removable air inlets capture plate 17.

    Work in the aircraft frame. Only two blind pockets remain in the plate
    when it is moved to the chest at M13. No inlet is used in that mode.
    """
    from retainers import DESIGN, FIT, profile, stock, pose
    q=DESIGN['belly_lock']
    y,z,r,tip,mouth,root,h=(q[k] for k in ('y','z','radius','tip_x','mouth_x','boss_x','lead'))
    if not (0<h<r<tip<mouth<root and q['retract']>mouth-tip):
        raise ValueError('Invalid transverse pin on inlet')
    local=np.linalg.inv(pose('Cockpit',key))
    for sign,part in ((1,'Cockpit_16'),(-1,'Cockpit_15')):
        to_local=local @ translate(y=y,z=z) @ turn(1,sign*pi/2)
        if key=='Cockpit_17':
            d=r+FIT['bearing']
            bore=profile([(tip-.012,d),(mouth-h,d),(mouth+.003,d+h),(mouth+.044,d+h)])
            blank-=stock(bore.transform(to_local[:3]))
        if key==part:
            # The rounded ear grows into the inner wall behind the last vane.
            # Its root is wider than the pin. A conical lead locates the tip.
            lug=profile([(root-.018,.102),(root-.006,.117),(root+.099,.117),(root+.112,.103)])
            web=pocket((sign*(root+.047),y,z+.267),(.105,.255,.118))
            hull=Manifold.batch_hull([lug.transform(to_local[:3]),web.transform(local[:3])])
            peg=profile([(tip,r-h),(tip+h,r),(root-.047,r),(root-.026,r+.015),(root+.03,r+.015)])
            blank+=stock(hull+peg.transform(to_local[:3]))
    return blank


def mill(key, blank):
    for tool in seats(key):
        blank = blank - solid(*arrays(tool)[:2])
    if key in ('Frame_06','Frame_03_Neck'):
        blank=register_fork(key,blank)
    if key in ('Cockpit_15','Cockpit_16','Cockpit_17'):
        blank=lock_hatch(key,blank)
    if key.startswith('Armor_01_'):
        import helmet_links
        blank=helmet_links.cut(key,blank)
    from retainers import cut
    from carriage import CARRIAGE
    from lift_off import cut as keyed
    from saddle import cut as ball_seats
    return ball_seats(key,keyed(key,CARRIAGE.cut(key,cut(key,blank))))
