# SPDX-License-Identifier: GPL-3.0-or-later
"""Brow, barrel and two-window detachable surround. Unpitched head datum."""
from manifold3d import CrossSection
from solid_mesh import Manifold, arrays, np, solid, union
from appearance import rounded, stamped
from end_profiles import polygon, transverse
from retainers import DESIGN

RIM=DESIGN['cannon_rim']


def handed(body, sign):
    return body if sign>0 else body.mirror((1.,0.,0.))


def barrel(body, sign):
    # A05 and M30 both require the original D key. Only the engaged portion
    # of the key is retained. The open end and both turned rings are untouched.
    a=handed(body,sign)
    front=a.trim_by_plane((0.,-1.,0.),1.212)
    tongue=a.trim_by_plane((-1.,0.,0.),-.798)
    end=tongue.trim_by_plane((1.,0.,0.),.758).translate((.022,0.,0.))
    # The elbow has a radiused outside corner where it turns into the port.
    rail=rounded(.128,.128,.014).translate((.936,2.493))
    stem=stamped(rail.extrude(.351).transform(np.array([[1.,0.,0.,0.],
                       [0.,0.,-1.,-.888],[0.,1.,0.,0.]])),1)
    bend=rounded(.128,.128,.014).translate((-.952,2.493))
    return handed(front+stem+transverse(bend,.818,.946,1)+tongue+end,sign)



def curve(y,z):
    # The arched bridge curls inwards over the hydraulic feed. Its forward
    # return must lie between the brim and the outboard edge of the gun key.
    s=np.clip((z-2.018)/.195,0.,1.)
    t=s*s*(3.-2.*s)
    a=1.271+.034*t-.41*np.maximum(y-.10,0.)**2-.43*np.maximum(-.707-y,0.)
    b=1.074+.46*(y+.98)-.36*np.maximum(y+.80,0.)-.477*(z-2.49)-1.67*np.maximum(z-2.5,0.)**2
    return .5*(a+b-np.sqrt((a-b)**2+.0005))


def wrap(r, start, end, tag=1, pitch=.043):
    # The positive axis of the sketch is normal to the right-handed YZ
    # plane. Tessellate before mapping to avoid a faceted chord at the apex.
    base=r.extrude(end-start).refine_to_length(pitch)
    def shape(v):
        y,z,t=v.T
        return np.column_stack([curve(y,z)+start+t,y,z])
    return stamped(base.warp_batch(shape).simplify(.000025),tag)


def teardrop():
    return polygon([(-.969,2.390),(-.927,2.461),(-.819,2.532),(-.701,2.572),
                    (-.614,2.552),(-.571,2.500),(-.552,2.411),(-.577,2.303),
                    (-.651,2.238),(-.775,2.241),(-.896,2.27),(-.954,2.312)][::-1],.054)


def outline():
    return polygon([(-1.084,1.956),(-1.112,2.021),(-1.129,2.103),
                    (-1.103,2.265),(-1.060,2.355),(-.988,2.522),
                    (-.920,2.611),(-.804,2.666),(-.595,2.727),
                    (-.370,2.732),(-.120,2.691),(.137,2.605),
                    (.410,2.468),(.613,2.290),(.789,2.082),
                    (.898,1.895),(.910,1.772),(.864,1.682),(.704,1.685),
                    (.479,1.640),(.095,1.605),(-.568,1.615),(-.650,1.651),
                    (-.711,1.868),(-1.001,1.897)][::-1],.068)


def bay():
    return polygon([(-.556,1.734),(-.518,1.916),(-.466,2.197),(-.428,2.409),
                    (-.441,2.608),(-.155,2.578),(.100,2.499),(.354,2.372),
                    (.534,2.217),(.703,2.026),(.790,1.868),(.785,1.796),
                    (.712,1.783),(.458,1.728),(.114,1.715),(-.485,1.719)][::-1],.055)


def hood():
    return polygon([(-1.109,1.798),(-1.135,1.884),(-1.142,2.121),
                    (-1.101,2.306),(-1.027,2.520),(-.952,2.609),(-.773,2.677),
                    (-.536,2.687),(-.412,2.626),(-.466,2.389),(-.498,2.165),
                    (-.590,1.897),(-.611,1.566),(-.742,1.557),(-.864,1.597)][::-1],.075)


# Asymmetric locating pegs. Both come out in the side pull at M30.
def pins():
    return RIM['pins_y_z_r']


def surround():
    eye=teardrop()
    rim=outline()-eye-bay()
    case=wrap(rim,-RIM['thickness'],0.)
    roll=wrap(eye.offset(.035)-eye.offset(.004),-.009,RIM['lip_depth'])
    case+=roll
    for y,z,r in pins():
        p=CrossSection.circle(r,28).translate((y,z))
        case+=wrap(p,-.146,-.024,pitch=.024)
    return case


def face():
    eye=teardrop()
    lip=wrap(eye.offset(.009)-eye.offset(-.034),-.152,-.080)
    cover=wrap(hood()-eye.offset(-.030),-.302,-.068)
    cover+=gutter()
    for y,z,r in pins():
        hole=CrossSection.circle(r+RIM['clearance'],28).translate((y,z))
        cover-=transverse(hole,.465,1.48,1)
    # Open the transverse D key's approach on the front return only.
    # The indexed port itself is bored in the arch.
    channel=rounded(.552,.168,.026).translate(( -1.067,2.493))
    return (cover+lip)-transverse(channel,.670,1.6,1)


def shoulder():
    # Ramp from the slatted arch to the aft edge of the key. Leave the
    # gauged bore untouched; the ramp encloses the projection on both sides.
    arch=polygon([(-1.097,2.311),(-.971,2.171),(-.707,2.152),
                  (-.439,2.295),(-.448,2.585),(-.512,2.647),(-.708,2.675),
                  (-.941,2.643),(-1.013,2.616),(-1.103,2.561)],.05)
    port=CrossSection.circle(.082,48).translate((-.952,2.493))
    reveal=teardrop().offset(-.062)
    return transverse(arch-port-reveal,.492,.816,1)


def gutter():
    # The arch supplies a real inner wall from the dorsal ribs to the
    # outer frame. The crown drops to the inboard rail and wraps the heel.
    crest=polygon([(-.545,2.671),(-.383,2.709),(-.113,2.664),(.156,2.564),
                   (.370,2.453),(.581,2.285),(.752,2.089),(.875,1.886),
                   (.882,1.792),(.835,1.730),(.673,1.677),(.472,1.646),
                   (.125,1.626),(-.508,1.632),(-.624,1.644),(-.637,1.713),
                   (-.325,1.693),(.174,1.681),(.464,1.710),(.688,1.763),
                   (.797,1.811),(.785,1.907),(.684,2.056),(.539,2.216),
                   (.341,2.375),(.091,2.509),(-.161,2.589),(-.460,2.630),
                   (-.543,2.610)][::-1],.023)
    slab=crest.extrude(.50).refine_to_length(.037)
    def shape(v):
        y,z,t=v.T
        t=2.*t
        h=np.clip((z-1.715)*1.84,0.,1.)
        y1=y-.032*np.clip((y-.416)*2.1,0.,1.)*(1.-t)
        z1=z-(.069+.176*h)*(1.-t)
        x1=(1.-t)*(.822-.188*h)+t*(curve(y,z)-.057)
        return np.column_stack([x1,y1,z1])
    return stamped(slab.warp_batch(shape).simplify(.000025),1)


def temple(body,sign,visor):
    from solid_build import cutter
    from placements import frame
    # F09, M29. Only the new return is relieved for the brow. The old
    # mating land, sensor rail and all neck seats remain in the first solid.
    skin=handed(face()+shoulder(),sign)
    for mode in ('Frame','Combined'):
        pose=frame(mode)
        t=np.linalg.inv(pose['Frame_08'])@pose['Frame_12']
        t[np.abs(t)<1.e-10]=0.
        for path in [(0.,-1.25,0.)]+([(-1.40*sign,0.,0.)] if mode=='Combined' else []):
            skin-=cutter(visor,path).transform(t[:3])
    return body+skin
