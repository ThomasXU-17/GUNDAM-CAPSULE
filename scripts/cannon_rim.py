"""Removable cannon surrounds (M30, pages 31-32).

The saddle remains integral to 07/08. A split seat passes outside the muzzle,
so the beam carrying the inner antenna never has to leave the assembly.
The hidden collar section and the guide clearance are inferred.
"""
from math import cos, sin, radians
from geometry import part, poly
from retainers import DESIGN


def frame_rim(sign):
    side = 8 if sign > 0 else 7
    part(side, 'Cannon_Surround', 'Rim')
    dims = DESIGN['cannon_rim']
    x, thickness = dims['root_x'], dims['thickness']
    def strip(points, material):
        poly([(sign*x, y, z) for y,z in points], (sign*thickness,0,0),material,.002)
    def arc(r, reverse=False):
        turns = range(70,-1,-1) if reverse else range(71)
        return [(-.952+r*cos(radians(-115+230*i/70)),
                 2.493+r*sin(radians(-115+230*i/70))) for i in turns]
    strip(arc(dims['outer']) + arc(.141+dims['clearance'],True), 'gunmetal')
    # The forward fork is open for the front of A09/A10. The long window
    # exposes the coolant lines, and its bottom land indexes against the arch.
    strip([(-.89,2.631),(-.721,2.704),(-.53,2.748),(-.28,2.757),
           (-.04,2.739),(.114,2.681),(.206,2.568),(.232,2.511),(.188,2.438),
           (.128,2.407),(-.444,2.39),(-.60,2.37),(-.822,2.397),
           (-.790,2.415),(-.60,2.42),(-.25,2.45),(.120,2.457),(.164,2.492),
           (.172,2.535),(.091,2.637),(-.04,2.69),(-.28,2.701),(-.51,2.694),
           (-.721,2.653),(-.854,2.595)][::-1], 'gunmetal')

