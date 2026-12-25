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
    if key == 'Frame_14':
        # Lead-in for the front edge of the saddle during vertical head travel.
        yield pocket((0,-.731,.147),(.503,.359,.139))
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
        yield pin((x,.307,-.267), (x,1.207,-.267), .014+RELIEF, 1)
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
        for x,y in ((-.489,.731),(.489,.731),(0,-.302)):
            yield pin((x,y,-.025), (x,y,.106), .073+RELIEF)


def mill(key, blank):
    for tool in seats(key):
        blank = blank - solid(*arrays(tool)[:2])
    return blank
