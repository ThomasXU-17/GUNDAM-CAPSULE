"""Structural profiles made after the assembly gauges have been removed.

All dimensions are in the master drawing frame (BU). Do not propagate a
modified exterior as a negative template into a neighbouring component.
"""
from manifold3d import CrossSection
from solid_mesh import solid, arrays, union, np
from appearance import stamped, rounded
from solid_check import check_mesh
from placements import TRUSS


def transverse(profile, lo, hi, tag):
    """Extrude a closed YZ sketch between two X stations."""
    b=profile.extrude(hi-lo).transform(np.array([
        [0,0,1,lo], [1,0,0,0], [0,1,0,0]],dtype=float))
    return stamped(b,tag)


def polygon(points, radius=0.):
    section=CrossSection([points])
    if radius:
        section=section.offset(-radius).offset(radius,quality=16)
    return section


def side_teeth(body, sign):
    # The six vanes land in five square returns of the convex cheek.
    # Stop short of the raised forward moulding and the rear arm sleeve.
    lo,hi=sorted((sign*.854,sign*1.48))
    tools=[]
    for i in range(5):
        z=.226+.321*(i+.5)+.008
        profile=rounded(.133,.185,.015).translate((-1.186,z))
        tools.append(transverse(profile,lo,hi,1))
    return body-union(tools)


def crown_web(body, sign):
    # Two pierced, clipped triangles share a raked web. Keep the rivet pad
    # intact. The inclined lower chord runs into the forward hinge block.
    lo,hi=sorted((sign*.128,sign*.312))
    sketches=(
        [(-1.295,3.018),(-1.219,2.998),(-1.134,3.114),
         (-1.010,3.277),(-1.045,3.315),(-1.140,3.280)],
        [(-.853,3.272),(-.803,3.235),(-.676,3.263),
         (-.647,3.369),(-.713,3.409),(-.851,3.352)])
    tools=[transverse(polygon(sk,.013),lo,hi,1) for sk in sketches]
    return body-union(tools)


def ram_eye(body, _):
    # The original red cross pin is integral. Thicken the eye on its axis
    # between the two grey ears, not across their entry slots. Neither the
    # trunnions at the other end nor the guide tube are part of this cut.
    from hinges import RAM
    def ring(r,lo,hi):
        profile=CrossSection.circle(r,64).translate(RAM[1:])
        return transverse(profile,lo,hi,1)
    for sign in (-1,1):
        body-=ring(.091,*sorted((sign*.317,sign*.363)))
    eye=ring(.117,-.112,.112)+ring(.097,-.145,.145)
    # V2 11919 / 11955 show a round end on each side of the fork.
    # Keep both key flats inside the ears. A short circular pilot clears
    # the slot before the rolled rim starts, at X = +/-0.319.
    half = ring(.054, .308, .320)
    contour = CrossSection([[(0., .319), (.079, .319), (.079, .3235),
                             (.077, .3252), (.074, .326), (0., .326)]])
    half += stamped(contour.revolve(64).rotate((0., 90., 0.)).translate(RAM), 1)
    return body + eye + half + half.mirror((1., 0., 0.))


def elbow_ports(body, _):
    from manifold3d import Manifold
    # Do not infer an invisible passage through the entire bend. These
    # stopped bores leave an open, filleted mouth and a positive floor.
    tools=[]
    for side in (-1,1):
        for x in (.475,.615):
            hole=Manifold.cylinder(.155,.050,.050,48)
            hole+=Manifold.cylinder(.022,.061,.050,48)
            tools.append(stamped(hole.translate((side*x,2.717,2.488)),3))
        tools.append(stamped(Manifold.cylinder(.029,.032,.032,36)
                             .translate((side*.129,2.699,2.758)),3))
        win=rounded(.162,.169,.011).extrude(.082).rotate((-90,0,0))
        tools.append(stamped(win.translate((side*.102,2.524,2.942)),3))
    return body-union(tools)


def small_eye(body, sign):
    lo,hi=sorted((sign*2.055,sign*2.348))
    cut=CrossSection.circle(.032,36).translate((2.490,2.923))
    return body-transverse(cut,lo,hi,5)


def truss_eye(body, sign):
    lo,hi=sorted((sign*.318,sign*.645))
    hole=CrossSection.circle(TRUSS['ear_bore'],44).translate(TRUSS['ear_yz'])
    body-=transverse(hole,lo,hi,1)
    # Preserve the axis and the annular latch groove. The shoulder faces
    # the viewer in two different clockings, with one common hex recess.
    shoulder=np.asarray(TRUSS['shoulder_yz'])
    foot=np.asarray(TRUSS['foot_yz'])
    lower=shoulder+(foot-shoulder)*(TRUSS['socket_t']/TRUSS['peg_t'])
    if sign<0:
        body=body.mirror((1.,0.,0.))
    profile=CrossSection([[(0.,.624),(.118,.624),(.137,.634),
                           (.221,.634),(.221,.728),(0.,.728)]])
    turn=stamped(profile.revolve(64).rotate((0.,90.,0.)).translate((0.,*shoulder)),1)
    opening=CrossSection.circle(.117,6).translate(shoulder)
    key=CrossSection.circle(.074,6).translate(lower)
    body-=turn
    body-=transverse(opening,.563,.72,3)
    body-=transverse(key,.554,.72,4)
    return body if sign>0 else body.mirror((1.,0.,0.))


def foot_seats(body, _):
    # A12 lower pegs enter the grey support below the separate blue deck.
    # Keep the bottom runners, the lock and the assembly channel untouched.
    outline=polygon([(-.792,.046),(-.351,.046),(-.351,.217),
                     (-.687,.283),(-.766,.279),(-.821,.218),(-.821,.108)],.020)
    from retainers import FIT
    rim=CrossSection.circle(TRUSS['peg_radius']+FIT['bearing'],64).translate(TRUSS['foot_yz'])
    left=transverse(outline-rim,*TRUSS['foot_socket_x'],1)
    return body+left+left.mirror((1,0,0))


PROFILES={
    'Cockpit_14':(elbow_ports,0),
    'Cockpit_29':(small_eye,-1), 'Cockpit_30':(small_eye,1),
    'Armor_05':(foot_seats,0),
    'Armor_24':(truss_eye,-1), 'Armor_25':(truss_eye,1),
    'Armor_11_Ram':(ram_eye,0),
    'Armor_01_L':(side_teeth,1), 'Armor_01_R':(side_teeth,-1),
    'Armor_02_A':(crown_web,1), 'Armor_02_A_R':(crown_web,-1),
}


def form(key,source):
    from solid_build import clean
    base=solid(source['v'],source['f'],source['t'])
    pivot=source['pivot']
    fn,sign=PROFILES[key]
    body=fn(base,sign)
    if len(body.decompose())!=1:
        raise ValueError((key,'detached decoration or enclosed void',fn.__name__))
    # The elbow's top cap is nearly tangent to the casting. At the two
    # installation heights float32 rounding can collapse different slivers.
    # Keep one triangulation for both placements and test it before export.
    trials=(0.,.000001,.00001,.000025,.00005) if fn==elbow_ports else (0.,.00001,.000025,.00005)
    for tol in trials:
        result=body if not tol else clean(body,tol,tol*.28)
        v,f,t=arrays(result)
        local=(v-pivot).astype(np.float32).astype(float)
        try:
            accepted=check_mesh(key,local,f,round_world=False)
            if fn==elbow_ports:
                from placements import cockpit
                for mode in ('Cockpit','Combined'):
                    pose=cockpit(mode).get(key,np.eye(4))
                    origin=pose[:3,:3] @ pivot+pose[:3,3]
                    points=local @ pose[:3,:3].T
                    check_mesh(key,points+origin,f)
                    check_mesh(key,points+origin.astype(np.float32),f)
        except ValueError:
            continue
        amount=100.*(1.-accepted.volume()/base.volume())
        lo,hi={ram_eye:(-3.,-1.),foot_seats:(-8.,-3.),elbow_ports:(3.,12.)}.get(fn,(.01,6.))
        if not lo<amount<hi:
            raise ValueError((key,fn.__name__,'review percent',amount))
        return dict(v=local+pivot,f=f,t=t,pivot=pivot),amount
    raise ValueError((key,'invalid profile after storage'))


def machine(directory,records):
    from solid_build import save
    for key in PROFILES:
        path=directory/(key+'.npz')
        with np.load(path) as source:
            out,amount=form(key,source)
        save(path,**out)
        row=records[key]
        row['profile_removed_pct']=amount
        row['removed_pct']+=amount*(1.-row['removed_pct']/100.)
        print(key,'profile',round(amount,5),'%',flush=True)
