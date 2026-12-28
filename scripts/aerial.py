# SPDX-License-Identifier: GPL-3.0-or-later
"""F07/M28. Paired inner blades and their carrier, before head pitch."""
from math import cos, sin, radians
import numpy as np
from manifold3d import CrossSection
from appearance import rounded, stamped
from solid_mesh import solid, arrays
from end_profiles import polygon, transverse


def hub(body):
    # The rear tongue, the transverse key socket and the two root journals
    # are the gauged fit. Only the face above the journals draws inwards.
    cheek=polygon([(-1.592,1.989),(-1.366,1.989),(-1.213,2.049),
                   (-1.213,2.111),(-1.592,2.111)])
    for s in (1,-1):
        body-=transverse(cheek,*sorted((s*.150,s*.173)),2)
    cap=polygon([(-1.479,2.041),(-1.229,2.036),(-1.271,2.112),
                 (-1.329,2.184),(-1.356,2.184),(-1.404,2.157),
                 (-1.462,2.095)],.020)
    hood=transverse(cap,-.142,.142,2)
    # Fold the edges inward over the web. Leave the front slots and the
    # bearing shoes untouched at their original mounting height.
    for s in (-1,1):
        hood=hood.trim_by_plane((-s,0.,-.39),-.954/np.hypot(1,.39))
    body+=stamped(hood,2)
    # Square recesses below the two angular inlets. Keep an intact web
    # at each end and leave the back wall of the mounting slot untouched.
    for x in (-.096,-.032,.032,.096):
        slot=rounded(.042,.046,.004).translate((x,1.910))
        body-=stamped(slot.extrude(.089).transform(np.array([
            [1,0,0,0],[0,0,-1,-1.515],[0,1,0,0.]])),4)
    return body


def blade(body,sign,degrees):
    # Both blades retain the original insertion profile inward
    # of the 0.237 BU datum. The blade plane emerges above the lower stop at the root.
    a=radians(degrees)
    ex,ez=cos(a),sin(a)
    def along(profile,y0,y1,tag=1):
        flat=profile.extrude(y1-y0)
        t=np.array([[sign*ex,-sign*ez,0.,sign*.220],
                    [0.,0.,-1.,y1],[ez,ex,0.,2.015]])
        return stamped(flat.transform(t),tag)
    stick=body.trim_by_plane((-sign,0.,0.),-.237)
    spine=polygon([(-.027,-.032),(.034,-.062),(.458,-.061),(.609,-.045),
                   (1.382,-.032),(2.422,-.003),(2.435,.004),
                   (1.180,.044),(.611,.049),(.501,.069),(.042,.069),(-.027,.041)],.003)
    shape=along(spine,-1.472,-1.433)
    root=rounded(.405,.138,.013).translate((.244,.006))
    shape+=along(root,-1.477,-1.427,2)
    ridge=rounded(.344,.046,.009).translate((.283,.076))
    shape+=along(ridge,-1.479,-1.412,1)
    support=polygon([(.047,-.054),(.570,-.052),(.589,-.039),
                     (.506,-.026),(.070,-.028)],.004)
    shape+=along(support,-1.480,-1.453,1)
    for i in range(8):
        # Only one edge is crenellated. The back is a continuous taper.
        u=.540+.099*i
        h=.048-.0027*i
        tooth=rounded(.063-.0026*i,h,.0035).translate((u,.041+.30*h))
        shape+=along(tooth,-1.475,-1.429,1)
    groove=polygon([(.126,-.009),(1.231,-.009),(1.629,.002),(1.202,.015),
                    (.129,.019),(.086,.008)],.003)
    shape-=along(groove,-1.571,-1.463,2)
    # Stepped bottom shoe under the flat sleeve. The two circular bosses
    # and the leading notch are below the groove, not in the bearing gap.
    tray=polygon([(.005,-.05),(.017,-.078),(.151,-.078),(.151,-.061),
                  (.212,-.061),(.226,-.036),(.025,-.036)],.004)
    shape+=along(tray,-1.487,-1.468,2)
    for u in (.050,.118):
        peg=CrossSection.circle(.015,28).translate((u,-.056))
        shape+=along(peg,-1.494,-1.474,1)
    # Taper the broad faces as well as the outline beyond the sleeve.
    v,f,t=arrays(shape)
    u=(sign*v[:,0]-.220)*ex+(v[:,2]-2.015)*ez
    v[:,1]=-1.4525+(v[:,1]+1.4525)*(1.-.78*np.clip((u-.576)/1.862,0.,1.))
    shape=solid(v,f,t)
    return stick+nested_blade(shape,sign,ex,ez)


def nested_blade(shape,sign,ex,ez):
    """Carry the seated sleeve into the V on Combined p.37.

    Work in the head datum of A15/A16, then return to the single F10/F11
    drawing. Both builds use this same blade. The old angles apply only
    to the handed feet. Neither the feet nor the sockets turn in service.
    """
    from placements import crest_mount, point

    # Centre line of the long facet in armor_head.crest. The toothed
    # inside edge needs more room at the shoulder than the plain tip.
    def line(x):
        return 2.737+(x-.704)*(4.036-2.737)/(2.264-.704)

    origin=np.array([sign*.220,-1.4525,2.015])
    axis=np.array([sign*ex,0.,ez])
    first=.165  # beyond the second boss on the insertion shoe
    inverse=np.linalg.inv(crest_mount())
    stations=[
        (first,origin+first*axis),
        (.584,point(inverse,(sign*.710,-1.903,line(.710)-.015))),
        (.743,point(inverse,(sign*.840,-1.924,line(.840)-.018))),
        (2.435,point(inverse,(sign*2.219,-1.961,line(2.219)-.002))),
    ]

    # Section the solid first so no long triangle bridges a bend. Adjacent
    # sections share an identical end profile, including the groove.
    rest,foot=shape.split_by_plane(axis,axis@origin+first)
    parts=[foot]
    for i,((u,p),(v,q)) in enumerate(zip(stations,stations[1:])):
        if i==len(stations)-2:
            section=rest
        else:
            rest,section=rest.split_by_plane(axis,axis@origin+v)
        matrix=np.eye(3)+np.outer((q-p)/(v-u)-axis,axis)
        offset=p-matrix@(origin+u*axis)
        parts.append(section.transform(np.c_[matrix,offset]))
    return sum(parts[1:],parts[0])


# Drawing angles at the two fixed mounting shoes, in degrees.
SHOE_ANGLE={'Frame_10':22., 'Frame_11':19.}


def profiles(read):
    yield 'Frame_09',hub(read('Frame_09')),(.031,.032),0
    for key,sign in [('Frame_10',-1),('Frame_11',1)]:
        yield key,blade(read(key),sign,SHOE_ANGLE[key]),(.009,.011),0
