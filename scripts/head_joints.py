"""Reusable head interfaces, defined before head pitch in the common head datum.

All lengths here are nominal drawing units. Recess depths and fits are inferred
from the assembly diagrams. Neither print compensation nor measured play is
implied by the small numerical relief used to separate the mating surfaces.
"""
from math import pi, cos, sin
from geometry import mesh, poly, box, cyl


def section(outer, inner, delta, paint):
    """Extrude a closed annulus. Both paths have matching winding and counts."""
    n = len(outer)
    assert len(inner) == n
    ps = outer + inner
    points = ps + [tuple(p[i]+delta[i] for i in range(3)) for p in ps]
    fs = []
    for j in range(n):
        k = (j+1) % n
        fs.extend([(j,k,k+n,j+n), (j+3*n,k+3*n,k+2*n,j+2*n),
                   (j,j+2*n,k+2*n,k), (j+n,k+n,k+3*n,j+3*n)])
    mesh(points,fs,paint)


def bush(x, dx, y, z, outer, inner, paint, flat=False):
    """X axis bushing including the complete wall of the through hole."""
    def path(r, keyed):
        return [(x,y+r*cos(i*pi/20),z+r*(max(-.63,sin(i*pi/20)) if keyed else sin(i*pi/20)))
                for i in range(40)]
    section(path(outer,False),path(inner,flat),(dx,0,0),paint)


def d_pin(x, dx, y, z, r, paint):
    p=[(x,y+r*cos(i*pi/20),z+r*max(-.63,sin(i*pi/20))) for i in range(40)]
    poly(p,(dx,0,0),paint,.003)


def port(s,*,recessed=False):
    """A09/A10 plug into either A22 or the corresponding half of the frame."""
    if recessed:
        # The keyed face of the cranial socket is flush with its fairing.
        bush(s*.493,s*.316,-.952,2.493,.111,.077,'gunmetal',True)
    else:
        bush(s*.493,s*.316,-.952,2.493,.137,.077,'gunmetal',True)
        bush(s*.788,s*.029,-.952,2.493,.141,.080,'steel',True)
    # Pedestal approaches the sleeve from below and leaves the bore clear.
    height=.175 if recessed else .136
    box((s*.632,-.952,2.311),(.204,.198,height),'dark',.015)


def key(s):
    d_pin(s*.518,s*.425,-.952,2.493,.076,'gunmetal')
    cyl((s*.815,-.952,2.493),(s*.912,-.952,2.493),.102,'steel',28,.003)
