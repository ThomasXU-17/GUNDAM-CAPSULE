"""Finish Armor 26 and the two inserts surrounding its keyed head.

In the helmet datum, forward is -Y. Dimensions are inferred from Armor
pages 3, 5, 6 and Combined pages 24-29. Preserve the stock tool envelope
for the removable visor, inner face, brow and camera. Cutting their negatives
from the already hollowed post would leave hooks inside the lightening wells.
"""
from math import cos, sin, pi, hypot
import numpy as np
from solid_mesh import Manifold, solid, union
from retainers import DESIGN, stock
from hinges import JAW

POST = 'Armor_26'
CHEEKS = ('Armor_02_A', 'Armor_02_A_R')
Q = DESIGN['mask_spine']
# One-based tags on this blank, before Blender material-slot conversion.
RESIN, DARK, EDGE = 1, 2, 3


def frame(z, width, height, corner, y):
    """Rounded rectangular XZ ring, with true tangent arcs at each corner."""
    a, b = width/2-corner, height/2-corner
    if min(a,b,corner) <= 0:
        raise ValueError('Invalid post recess')
    for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(6):
            t=(i+j/5)*pi/2
            yield (sx*a+corner*cos(t), y, z+sz*b+corner*sin(t))


def recess(z,w,h,r,y0,y1,bevel=.007,depth_tag=DARK):
    """Lip with a 45-degree break and a smaller, deep pocket behind it."""
    d = 1 if y0 < y1 else -1
    outer = list(frame(z,w+2*bevel,h+2*bevel,r+bevel,y0-d*.045))
    edge = list(frame(z,w+2*bevel,h+2*bevel,r+bevel,y0))
    neck = list(frame(z,w,h,r,y0+d*bevel))
    end = list(frame(z,w,h,r,y1))
    hull=Manifold.hull_points
    return (stock(hull(outer+edge),RESIN) + stock(hull(edge+neck),EDGE)
            + stock(hull(neck+end),depth_tag))


def key_plane(y):
    """One flat plus a front ramp makes the transverse lug directional."""
    cy,cz=Q['axle_yz']
    return cz-Q['flat_drop']+max(0,cy-y-Q['ramp_start'])*Q['ramp_slope']


def seat(sign, cutter):
    # The two receiving shelves extend into the existing bearing walls.
    # A split at the slope change avoids bridging over the concave corner.
    y,z=Q['axle_yz']
    gap=Q['key_clearance']
    if not 0 < gap < .005 or not .145 < Q['seat_inner_x'] < .18:
        raise ValueError('Review mask spine key clearance and seat depth')
    offset=0 if cutter else gap*hypot(1,Q['ramp_slope'])
    x0=Q['seat_inner_x']-(2*gap if cutter else 0)
    x1=.244
    span=.151 if cutter else Q['seat_half_depth']
    floor=z-.154 if cutter else Q['seat_floor']
    mid=y-Q['ramp_start']
    if not y-span < mid < y or floor >= key_plane(y)-offset:
        raise ValueError('Invalid mask seat profile')
    def wedge(a,b):
        return Manifold.hull_points([(sign*x,u,v) for x in (x0,x1) for u in (a,b)
                                     for v in (floor,key_plane(u)-offset)])
    return stock(wedge(y-span,mid)+wedge(mid,y+span))


def wells():
    # Five functional mouths, in their actual order on pp. 6 and 27.
    # F14 still bears on the four tangents of its old round pilot. Clear
    # the corners to the shoulder without opening the far side of the post.
    from retainers import FIT, PINS
    z,r,back=Q['optics_bore']
    lower=2*(r+FIT['bearing'])+.00016
    yield recess(z-.007,.217,.194,.019,-1.480,-1.451,.008)
    yield recess(z,.181,.152,.022,-1.451,-1.419,.006)
    yield recess(z,lower,lower,.015,-1.419,back,.002,RESIN)
    # The visor snaps across X. Keep both retaining lands at their original
    # depth. Only open the four corners outside the turned neck of the bore.
    visor=PINS['visor']
    width=2*(visor.radius+FIT['bearing'])+.00016
    yield recess(visor.root[2],width,.151,.017,-1.480,-1.33295,.008)
    for z,w,h,d in ((1.075,.166,.081,-1.274),(2.315,.170,.073,-1.328)):
        yield recess(z,w,h,.013,-1.498,d)
    z,w,h,_=Q['brow_socket']
    yield recess(z+.018,w+.056,h+.077,.013,-1.480,-1.452,.006)
    # Four open-backed bays give the post a continuous central load path
    # and short transverse webs. Clear the yoke slot and leave solid walls
    # at the visor groove, the small inner-face pin and the brow receiver.
    for z,h,d in ((.837,.257,-1.250),(1.181,.336,-1.226),
                  (1.608,.427,-1.253),(2.089,.441,-1.257)):
        yield recess(z,.180,h,.020,-1.170,d,.009,RESIN)
    # Shallow axial centre marks, inside the flat lands of the jaw pin.
    # Offset the upper dimple away from the ramp to retain a rim on the flat.
    cy,cz=Q['axle_yz']
    for s in (1,-1):
        for x,y,z,r in ((.219,*JAW[1:],.013),(.210,cy,cz+.011,.016)):
            countersink=Manifold.cylinder(.005,r,r+.004,32).translate((0,0,-.004))
            core=Manifold.cylinder(.012,r,r,32).translate((0,0,-.015))
            yield stock((countersink+core).rotate((0,s*90,0)).translate((s*x,y,z)),DARK)


def finish_mask(folder):
    def source(key):
        with np.load(folder/(key+'.npz')) as ar:
            return solid(ar['v'],ar['f'],ar['t'])
    post=source(POST)-union(list(wells()))
    result={}
    for sign,key in zip((1,-1),CHEEKS):
        post-=seat(sign,True)
        result[key]=source(key)+seat(sign,False)
    result[POST]=post
    return result
