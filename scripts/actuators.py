"""Articulation of the telescoping struts, in the spherical seat datum."""
from dataclasses import dataclass
import numpy as np
import placements

OPEN=12.
TRAVEL=1.0


@dataclass(frozen=True)
class Actuator:
    mode: str
    end: str
    side: str

    @property
    def sign(self):
        return 1 if self.side=='L' else -1

    @property
    def rod(self):
        return 'Frame_17_'+self.end+'_'+self.side

    @property
    def sleeve(self):
        if self.end=='Front':
            return 'Frame_19' if self.sign>0 else 'Frame_20'
        return ('Frame_18_' if self.mode=='Combined' else 'Frame_21_')+self.side

    @property
    def poses(self):
        return placements.frame(self.mode)

    @property
    def axis(self):
        return self.poses[self.rod][:3,2]

    @property
    def pivot(self):
        return tuple(self.poses[self.rod][:3,3])

    @property
    def turn_axis(self):
        a=np.cross(self.axis,(self.sign,0.,0.))
        return tuple(a/np.linalg.norm(a))

    def joint(self,fixtures=()):
        from assembly_review import Joint
        return Joint(self.pivot,self.turn_axis,fixtures=fixtures)

    def extension(self,angle=OPEN):
        return tuple(self.joint().matrix(angle)[:3,:3]@self.axis)


def collar_tools(target):
    """The pin follows a shallow arc when its ball is already engaged.

    Generate convex swept cutters for the narrow pin, the barrel shoulders
    and the exposed piston. Each cutter is in the receiver's coordinates.
    The independent path test uses the actual tessellated parts.
    """
    from solid_mesh import Manifold
    from retainers import stock
    if target not in ('Frame_03_C','Frame_03_B','Cockpit_07','Cockpit_08'):
        return
    arm=target.startswith('Frame')
    side='L' if target in ('Frame_03_C','Cockpit_08') else 'R'
    for mode,end in ((('Frame','Front'),('Combined','Rear')) if arm else
                     (('Combined','Front'),('Combined','Rear'))):
        act=Actuator(mode,end,side)
        front=end=='Front'
        t=placements.frame(mode) if arm else placements.cockpit(mode)
        inv=np.linalg.inv(t[target])
        axle=act.poses[act.sleeve]
        theta=np.linspace(0.,2.*np.pi,40,endpoint=False)
        c,s=np.cos(theta),np.sin(theta)
        def sweep(circles,angular):
            points=np.concatenate(circles)
            cloud=[]
            for a in angular:
                m=inv @ act.joint().matrix(a) @ axle
                cloud.append(points @ m[:3,:3].T+m[:3,3])
            return stock(Manifold.hull_points(np.concatenate(cloud)))
        def rim(h,r):
            return np.column_stack([c*r,s*r,np.full_like(c,h)])
        def end_ring(h,r):
            return np.column_stack([np.full_like(c,h),s*r,c*r])
        # The mounting pin is clocked relative to the case, so the opposite
        # body has a different local X sign on the front cylinders.
        pin_axis=-act.sign if front else -1
        pin_r=.06565 if front else .0827
        pin_l=.3175 if front else .2795
        ends=[end_ring(pin_axis*u,pin_r) for u in (.041,pin_l)]
        for a in np.arange(0.,OPEN,3.):
            yield sweep(ends,(a,a+1.5,a+3.))
        if arm:
            continue
        length=1.479 if front else 1.311
        for start,finish,radius in ((.0,.152,.127),(.145,.249,.127),
                                     (.239,.922,.171),(.913,1.002,.174)):
            rings=[rim(-u*length,radius) for u in (start,finish)]
            yield sweep(rings,(0.,3.,6.,9.,OPEN))
        # Cover the moving end of the exposed shaft throughout the swing.
        length=float(np.linalg.norm(np.asarray(act.pivot)-axle[:3,3]))
        yield sweep([rim(u-length,.073) for u in (.237,1.39)],(0.,3.,6.,9.,OPEN))


def routes(mode,g,samples):
    """The lower pins cannot follow pure translation once the balls are in."""
    from assembly_review import Slide,Hinge
    from saddle import bearings
    from hinges import FLAP
    solo=mode=='Frame'
    socket=next(b for b in bearings(mode) if b.pin=='central')
    carried=g['F05' if solo else 'M17']
    lower=g['F03' if solo else 'M16']
    angles=sorted({j/5 for j in range(1+int(5*OPEN))}|{OPEN})
    swung=[]
    for s,side in placements.SIDES:
        act=Actuator(mode,'Front',side)
        swung.append(((act.rod,act.sleeve),act.joint(),OPEN))
    yield (socket.step,'seat saddle','BU',carried,lower,samples(.95),
           Slide((0,0,1),release=socket,setup=tuple(swung) if solo else ()))
    if solo:
        for s,side in placements.SIDES:
            act=Actuator(mode,'Front',side)
            pair={act.rod,act.sleeve}
            yield 'F06','swing pair '+side,'deg',pair,g['F06']-pair,angles,act.joint()
        return
    for s,side in placements.SIDES:
        tilt=32.
        hinge=Hinge((s*FLAP[0],*FLAP[1:]),1,-s)
        panels=(('Cockpit_04','Cockpit_12') if s>0 else ('Cockpit_03','Cockpit_11'))
        yield ('M19','access flap '+side,'deg',set(panels),g['M19']-set(panels),
               [j/2 for j in range(int(tilt*2)+1)],hinge)
        for end in ('Rear','Front'):
            front=end=='Front'
            act=Actuator(mode,end,side)
            pair={act.rod,act.sleeve}
            rest=g['M19']-pair
            if not front:
                rest=rest-{Actuator(mode,'Front',side).sleeve}
            tilted=((panels,hinge,tilt),) if front else ()
            arm=act.joint(tilted)
            tag=end.lower()+' '+side
            # Align the bare rod with the open cylinder, feed the sleeve
            # while still tilted, then swing the complete pair into its recess.
            yield 'M19','align rod '+tag,'deg',{act.rod},rest,angles,arm
            turn=act.joint()
            held=tilted+(((act.rod,),turn,OPEN),)
            yield ('M19','feed sleeve '+tag,'BU',{act.sleeve},rest|{act.rod},samples(TRAVEL),
                   Slide(act.extension(),(turn,OPEN),fixtures=held))
            yield 'M19','swing pair '+tag,'deg',pair,rest,angles,arm


RISE=.226


@dataclass(frozen=True)
class BraceTravel:
    """A vertical foot motion induces a change in both inclination and length.

    The mounting pins stay horizontal, parallel and normal to the plane of
    the brace. The rise is measured at the foot, not along the cylinder.
    """
    joint: object
    span: float
    drop: float
    mobile: bool

    def __post_init__(self):
        if not self.span>0 or not self.drop>RISE:
            raise ValueError('Invalid actuator span')

    def angle(self,h):
        import math
        return math.degrees(math.atan2(self.span,self.drop-h)-math.atan2(self.span,self.drop))

    def stroke(self,h):
        import math
        return math.hypot(self.span,self.drop)-math.hypot(self.span,self.drop-h)

    def __call__(self,body,h):
        rotated=self.joint(body,self.angle(h))
        return rotated.translate((0,0,h)) if self.mobile else rotated

    def speed(self,points):
        # d(theta)/dh = span/(span²+(drop-h)²) <= 1/span radians per BU.
        radial=np.cross(points-self.joint.center,self.joint.direction)
        return float(self.mobile)+float(np.linalg.norm(radial,axis=1).max())/self.span


def ankle(mode,side):
    from assembly_review import Joint
    q=placements.frame(mode)['Frame_21_'+side]
    z=q[:3,2]
    axis=np.cross((0.,0.,-1.),z)
    axis/=np.linalg.norm(axis)
    angle=float(np.degrees(np.arccos(-z[2])))
    return Joint(tuple(q[:3,3]),tuple(axis)),angle


def leg_routes(mode,g,samples):
    from assembly_review import Joint,Slide
    from retainers import latch
    solo=mode=='Frame'
    step='F05' if solo else 'M16'
    for s,side in placements.SIDES:
        rod='Frame_16_'+side
        barrel='Frame_21_'+side
        boot='Frame_21_Foot_'+side
        tilt,degrees=ankle(mode,side)
        take=tuple(tilt.matrix(degrees)[:3,:3]@(0.,0.,-1.))
        angles=sorted({j/4 for j in range(int(4*degrees)+1)}|{degrees})
        yield step,'heel tilt '+side,'deg',{boot},{barrel},angles,tilt
        yield (step,'heel slot '+side,'BU',{boot},{barrel},samples(.48),
               Slide(take,(tilt,degrees)))
        if solo:
            continue
        p=placements.frame(mode)
        high=p[rod][:3,3]
        low=p[boot][:3,3]
        axis=p[rod][:3,0]
        delta=low-high
        span=float(np.linalg.norm(delta[:2]))
        drop=float(-delta[2])
        normal=tuple(np.cross(delta,(0.,0.,1.))/span)
        if (not np.allclose(p[boot][:3,0],axis) or
                not np.allclose(np.abs(np.dot(axis,normal)),1.)):
            raise ValueError('Brace hinges are not parallel')
        upper=Joint(tuple(high),normal)
        lower=Joint(tuple(low),normal)
        top=BraceTravel(upper,span,drop,False)
        bottom=BraceTravel(lower,span,drop,True)
        angle=top.angle(RISE)
        fixed=g[step]-{rod,barrel,boot}
        staged=(((rod,),upper,angle),((barrel,),lower,angle),((boot,barrel),Slide((0,0,1)),RISE))
        yield (step,'top coupling '+side,'BU',{rod,barrel,boot},fixed,samples(.6),
               Slide(tuple(axis),setup=staged))
        # The three simultaneous paths share the same foot-height parameter.
        for name,part,motion in (('rod',rod,top),('case',barrel,bottom),
                ('foot',boot,Slide((0,0,1),release=latch(step,side)))):
            yield step,'brace '+name+' '+side,'BU',{part},fixed,samples(RISE),motion
        # Also check the entire change in the two relative coordinates.
        yield (step,'shorten '+side,'BU',{barrel},{rod},samples(top.stroke(RISE)),
               Slide(tuple(-p[rod][:3,2])))
        yield (step,'extend heel '+side,'deg',{barrel},{boot},
               sorted({j/10 for j in range(int(angle*10)+1)}|{angle}),lower)


# Folded upper end of the short rod on F03. The opening is limited by
# the arm hub, and the transverse lift is limited by the main journal.
LINK_ANGLE=16.
ARM_PULL=.24


def link_tools(key):
    """Clear the parked rod on the shoulder and the released tip on C22."""
    from solid_mesh import Manifold
    from retainers import stock
    if key not in ('Cockpit_22_L','Cockpit_22_R','Frame_03_C','Frame_03_B'):
        return
    arm=key.startswith('Frame')
    s,side=(1,'L') if key in ('Frame_03_C','Cockpit_22_L') else (-1,'R')
    p=placements.frame('Combined')
    wrist=p['Frame_03_Link_'+side]
    into=np.linalg.inv(p[key] if arm else placements.cockpit('Combined')[key])
    a=np.array([s*.56,-1.019,.549])
    b=np.array([s*.56,.233,1.179])
    theta=np.linspace(0.,2.*np.pi,44,endpoint=False)
    c,d=np.cos(theta),np.sin(theta)
    u=np.zeros_like(c)
    axis=(b-a)/np.linalg.norm(b-a)
    def tube(t,r):
        return a+t*(b-a)+r*np.column_stack((c,-axis[2]*d,axis[1]*d))
    def boss(dx,r):
        return b+np.column_stack((u+s*dx,c*r,d*r))
    def sweep(rings):
        orig=np.concatenate(rings)
        groups=[]
        x=0. if arm else s*ARM_PULL
        for angle in np.linspace(0.,-LINK_ANGLE,17):
            m=into @ placements.translate(x) @ wrist @ placements.at(
                a,a,placements.turn(0,np.radians(angle)))
            groups.append(orig @ m[:3,:3].T+m[:3,3])
        return stock(Manifold.hull_points(np.concatenate(groups)))
    # The circular axle below is unchanged. Relieve only the inner arm
    # around the barrel and leave a full section on the outside of the hub.
    for lo,hi,r in ((0.,.089,.0724),(.087,.85,.0946),(.848,1.,.0724)):
        yield sweep([tube(lo,r),tube(hi,r)])
    for lo,hi,r in ((-.229,-.061,.0566),(-.063,.099,.1306),(.096,.135,.1287)):
        yield sweep([boss(lo,r),boss(hi,r)])
