"""Travel-dependent kinematic engagement of the latches in the guide.

The contact zones follow the geometry of the inlet, throat and groove.
Deflection is prescribed, not solved from a stress or material model. The
control points are in outward travel (BU, except for the canopy arc in
degrees) and a fraction of the full opening checked in Flexures.csv.
"""
from carriage import Carriage
from saddle import Cup


def ramp(joint):
    p = joint.shape
    if isinstance(p, Carriage):
        # A pair of side ribs crosses the two bumps. The end stops remain
        # rigid. The spring is at rest before reaching the open stop.
        x = p.crest - p.back
        y = p.crest - p.front
        points = [(x-.038,0.),(x-.002,.75),(y,.75),(y+.045,0.)]
    elif isinstance(p, Cup):
        # Ball equator through the inward lip of the slotted cup.
        points = [(x*p.radius,q) for x,q in
                  ((.095,.31),(.24,.55),(.37,.71),(.5,.71),(.68,.54),(.87,.1),(.94,0.))]
    elif joint.pin=='canopy_lock':
        # Angle about the real hinge, including the small transverse shift.
        points = [(.07,0.),(.56,1.),(3.57,1.),(4.78,0.)]
    else:
        # Lead-out ramp on the bead, travel through the bore and relief
        # past the chamfer. A short counterbore delays contact on F05.
        lead = max(.0015, p.crest-p.ramp_start-.004)
        start, crest = .003, lead
        end = p.crest-max(joint.entry,-.025)
        free = end + max(.026,.65*(p.end-p.crest))
        if joint.pin=='clevis':
            end,free=.248,.289
        if joint.step=='F05':
            start, crest = .023, .038
        if joint.pin.startswith('saddle_'):
            end, free = .199, .224  # second guide collar on each head rail
        if joint.pin=='head_post':
            end, free = .135, .165
        points = [(start,0.),(crest,.87),(end,.87),(free,0.)]
    if (not all(0.<=q<=1. and x>0. for x,q in points) or
            not all(b[0]>a[0] for a,b in zip(points,points[1:])) or points[-1][1]!=0.):
        raise ValueError('Invalid contact envelope '+joint.pin)
    return [(0.,0.)]+points


def ratio(points, distance):
    for (a,x),(b,y) in zip(points,points[1:]):
        if distance<=b:
            return x+(y-x)*max(0.,(distance-a)/(b-a))
    return 0.
