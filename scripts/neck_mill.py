"""Internal reliefs for the pitch of the assembled neck and barrels.

These tools are applied to the same stock used by the other booklets.
No insert, ball or split lip is cut on the operating surface. Depths are
checked against the actual reopened library by neck_check.py.
"""
from itertools import product
import numpy as np
from scipy.spatial import ConvexHull

from neck import mount, TOOL, LIMITS
from placements import canonical
from solid_mesh import Manifold, OpType, arrays


def box(lo,hi):
    return Manifold.cube(np.subtract(hi,lo)).translate(lo)


def crop(part,lo,hi):
    piece=part^box(lo,hi)
    if piece.is_empty():
        return
    v=arrays(piece)[0]
    if len(v)>=4 and np.prod(np.ptp(v,axis=0))>1.e-12:
        return v[ConvexHull(v).vertices]


def sweep(v,frames,pad=.0012):
    xyz=np.concatenate([v@m[:3,:3].T+m[:3,3] for m in frames])
    h=xyz[ConvexHull(xyz).vertices]
    offsets=np.array(list(product((-pad,pad),repeat=3)))
    cloud=(h[:,None,:]+offsets[None,:,:]).reshape(-1,3)
    return Manifold.hull_points(cloud)


def pitch_stops(key,stock):
    # The annular lip of the central socket bears on these two returns just
    # outside the working range. Keep the sphere and its stem independent.
    rig=mount('Frame')
    center=rig.pivot
    floor=center[2]-.113-.00094
    pad=Manifold.cylinder(.39,.263,.263,80).translate((0,0,floor))
    for angle in (*LIMITS,0.):
        edge=pad.transform(rig.tilt(angle)[:3])
        if key=='Frame_03_Neck':
            keep=Manifold.cylinder(.45,.133,.133,72).translate((0,0,1.83))
            keep+=Manifold.sphere(.178,64).translate(center)
            edge-=keep
        yield edge
    if key=='Frame_06':
        return
    # A separate notch around the rear facets keeps the top of the housing
    # intact where it supports the lateral bosses.
    frames=[rig.tilt(t) for t in np.linspace(*TOOL,7)]
    for x,x2 in ((-.545,-.44),(-.44,-.26),(-.26,.26),(.26,.44),(.44,.545)):
        for y,y2 in ((.022,.16),(.16,.385)):
            v=crop(stock['Frame_15'],(x,y,2.116),(x2,y2,2.28))
            if v is not None:
                # A convex hull across the two sides of the annular socket
                # fills its hollow centre. Mask the ball and the stem here
                # just as for the three primary stop faces above.
                yield sweep(v,frames,.00175)-keep


def shield_returns(key):
    """Round the two open ends of the swept saddle pocket in each C05/C06.

    The raw swept envelope tapers to almost nothing where a ball passes
    the cover. Cut back to a supported edge in the original airframe datum.
    The locating plate, front registration pad and lower ears stay intact.
    """
    from manifold3d import CrossSection
    s=1. if key=='Cockpit_06' else -1.
    def arc(y,h,r,start,end):
        a=np.radians(np.linspace(start,end,17))
        return list(zip(y+r*np.cos(a),h+r*np.sin(a)))
    # (fore-aft, height) in the upright combined assembly. Mirror before
    # extrusion so both tools stay in their own master coordinates.
    front=[(-.72,.241),*arc(-.475,.343,.102,-90.,-32.),
           (-.295,.438),(-.195,.509),(-.195,.76),(-.72,.76)]
    rear=[(.245,.76),*arc(.305,.347,.060,180.,270.),
          *arc(.395,.359,.072,270.,360.),(.467,.76)]
    for contour in (front,rear):
        pts=[(s*(1.741+h),2.334+y) for y,h in contour]
        if s>0:pts.reverse()
        yield CrossSection([pts]).extrude(.60).translate((0.,0.,1.988))


def pocket(key,stock,layouts):
    """Keep the machined faces on the receiver. Do not enlarge the pin radius."""
    if key in ('Frame_03_Neck','Frame_06'):
        yield from pitch_stops(key,stock)
        return
    if key not in ('Frame_03_B','Frame_03_C','Frame_03_Link_L','Frame_03_Link_R',
                   'Cockpit_05','Cockpit_06','Cockpit_07','Cockpit_08','Armor_32','Armor_33'):
        return
    left=key in ('Frame_03_C','Frame_03_Link_L','Cockpit_06','Cockpit_08','Armor_33')
    hand='L' if left else 'R'
    sign=1 if left else -1
    arm=key in ('Frame_03_C','Frame_03_B')
    link=key.startswith('Frame_03_Link')
    shield=key in ('Cockpit_05','Cockpit_06')
    liner=key.startswith('Armor_')
    for mode in (('Frame','Combined') if arm else ('Frame',) if link else ('Combined',)):
        rig=mount(mode)
        base=layouts[mode]
        target=np.linalg.inv(base[key])
        samples=[rig.poses(t) for t in np.linspace(*TOOL,7)]
        def cuts(src,lo,hi,pad=.0013):
            piece=stock[canonical(src)]
            v=crop(piece,lo,hi)
            if v is not None:
                yield sweep(v,[target@m[src]@base[src] for m in samples],pad)
        if shield:
            yield from shield_returns(key)
            # Treat the four lateral cups separately from the saddle plate.
            # This preserves shoulders on the outer wall of the neck shield.
            for i,j in ((.245,.31),(.31,.372),(.372,.42),(.42,.48),(.48,.53),(.53,.596),(.596,.671)):
                x,x2=sorted([sign*i,sign*j])
                for lo,hi in ((-.74,-.56),(-.56,-.39),(-.39,-.26),(-.26,-.062),(-.062,.102),(.102,.22),(.22,.335),(.335,.497),(.497,.69)):
                    yield from cuts('Frame_15',(x,lo,2.09),(x2,hi,2.485))
            for end in ('Front','Rear'):
                yield from cuts('Frame_17_'+end+'_'+hand,(-.12,-.12,-.12),(.12,.12,.159))
            continue
        for part in rig.links:
            if not part.rod.endswith(hand):
                continue
            front='Front' in part.rod
            if arm and (front!=(mode=='Frame')):
                continue
            if (link or liner) and not front:
                continue
            src=part.sleeve
            if not (link or liner or (not front and not arm)):
                # Use the axial travel of the trunnion at constant radius.
                # The extra depth is a running pocket, not a larger hinge.
                drift=[part.solve(rig.tilt(t))[3] for t in np.linspace(*TOOL,21)]
                ax=-sign if front else -1
                x0,x1=sorted([.04*ax,(.316 if front else .278)*ax])
                x0+=min(drift)-.0015
                x1+=max(drift)+.0015
                radius=.065 if front else .0821
                pin=Manifold.cylinder(x1-x0,radius,radius,72).rotate((0,90,0)).translate((x0,0,0))
                yield pin.transform((target@base[src])[:3])
            if liner:
                yield from cuts(src,(-.22,-.21,-1.148),(.22,.21,-.781))
            elif not front and not arm:
                yield from cuts(src,(-.202,-.22,-1.333),(.202,.22,-1.056))
            else:
                for lo,hi in ((-.637,-.335),(-.335,-.19),(-.19,-.09),(-.09,.14)):
                    width=.15 if hi>0 else .217
                    yield from cuts(src,(-width,-.214,lo),(width,.214,hi))


def finish_milling(key,stock,layouts):
    cutters=list(pocket(key,stock,layouts))
    if not cutters:
        return
    return Manifold.batch_boolean([stock[key],*cutters],OpType.Subtract)
