# SPDX-License-Identifier: GPL-3.0-or-later
"""The two handed front strut ends, F05–06 and M19.

Draw in the left actuator datum, pin directed inwards. The working portion
of the existing pin remains in both sets of calibrated seats. Only the
shoulder, lug and exposed head change. No cuts feed back into the rod inlet.
"""
from manifold3d import CrossSection
from appearance import rounded, stamped
from solid_mesh import Manifold
from end_profiles import transverse, polygon


def tongue(stock,sign):
    # A portion of the end collar remains behind the taper. The original
    # bottom of the telescopic bore is at -0.242.
    b=stock if sign>0 else stock.mirror((1.,0.,0.))
    barrel=b.trim_by_plane((0.,0.,-1.),.219)
    pilot=b.trim_by_plane((-1.,0.,0.),.119).trim_by_plane((0.,0.,1.),-.078)

    def collar(x0,x1,y,z,r,tag,n=48):
        return transverse(CrossSection.circle(r,n).translate((y,z)),x0,x1,tag)

    section=polygon([(-.112,-.222),(.126,-.222),(.130,-.155),
                     (.095,.013),(.056,.054),(-.056,.054),(-.091,.018)],.014)
    eye=CrossSection.circle(.092,56)
    lug=transverse(section+eye,-.009,.093,1)
    # Taper from a full circular shoulder into the offset blade, tangent
    # to the two outer cheeks above the eye.
    a=Manifold.cylinder(.019,.121,.119,48).translate((0.,0.,-.232))
    land=rounded(.102,.210,.014).extrude(.011).translate((.042,0.,-.157))
    lug+=stamped(Manifold.batch_hull([a,land]),1)
    lug+=collar(.078,.112,.092,-.128,.040,1)
    lug+=collar(.102,.118,.092,-.128,.029,2)
    # The only grey boss is on the outer face. The other end is the
    # projecting pin for 03_C/03_B or the wall seat in C08/C07.
    pin=collar(-.134,.023,0.,0.,.064,7,24)
    cap=collar(.077,.106,0.,0.,.065,7)
    cap+=collar(.099,.117,0.,0.,.057,8)
    groove=rounded(.083,.012,.004).rotate(42)
    cap-=transverse(groove,.107,.136,5)
    body=barrel+lug+(pilot+pin)+cap
    return body if sign>0 else body.mirror((1.,0.,0.))


def profiles(read):
    for key,sign in (('Frame_19',1),('Frame_20',-1)):
        yield key,tongue(read(key),sign),(.080,.082),4

