"""Five slotted ball sockets on F15. Each rod has the same ball and stem."""
from dataclasses import dataclass
import numpy as np
from placements import MODEL, SIDES, translate
from retainers import DESIGN,FIT,block,profile,ring,stock


@dataclass(frozen=True)
class Cup:
    radius: float
    outer: float
    press: float
    undercut: float
    slit: float
    depth: float

    def __post_init__(self):
        if not (0 < self.undercut < self.press < self.depth < self.radius < self.outer):
            raise ValueError('Invalid ball retaining lip')

    def deflect(self, xyz, factor=1.):
        if not 0. <= factor <= 1.:
            raise ValueError('Invalid cup opening')
        q=xyz.copy()
        z=q[:,2]
        r=np.linalg.norm(q[:,:2],axis=1)
        active=((r>self.radius*.63) & (r<self.outer+.003) &
                (z>=-self.depth-.001) & (z<.67*self.radius))
        u=np.clip((.67*self.radius-z[active])/(1.06*self.radius),0.,1.)
        delta=factor*self.press*(u*u*(3.-u)/2.)
        q[active,:2]*=(1.+delta/r[active])[:,None]
        return q

    def add_to(self,blank,center):
        from solid_mesh import Manifold
        def at(part):
            return stock(part.translate(center))
        r=self.radius
        b=self.outer
        d=self.depth
        blank+=at(profile([(-d,b*.92),(-d+.009,b),(.82*r,b),(.96*r,b*.94)]))
        # Four short spring fingers separated by radial kerfs.
        depth=d+.72*r
        kerf=block((0,0,-d+depth/2-.004),(b*2.05,self.slit,depth+.009))
        slit=(kerf+kerf.rotate((0,0,90))).rotate((0,0,45))
        slit=slit ^ ring(-d-.015,.72*r,b+.003)
        # Separate the sprung skirts from the bridge casting over their
        # active length. This leaves an external gap into which they can flex.
        release=ring(-d-.012,.672*r,b+1.9*self.press)-ring(-d-.015,.68*r,b)
        blank-=at(release)
        blank-=at(slit)
        relief=Manifold.sphere(r+FIT['bearing'],72)
        throat=r-self.undercut
        inlet=profile([(-d-.02,r+.017),(-d,r+.012),(-.46*r,throat),
                       (-.30*r,throat),(0.,throat)])
        return blank-at(relief+inlet)


CUPS={name:Cup(**spec) for name,spec in DESIGN['saddle'].items()}


@dataclass(frozen=True)
class Socket:
    mode: str
    step: str
    female: str
    center: tuple
    pin: str
    # The flexible component is always named first by the release validator.
    male='Frame_15'

    @property
    def shape(self):
        return CUPS[self.pin]

    @property
    def world(self):
        return translate(*self.center)


def bearings(mode):
    z=MODEL['head_bottom'][mode]
    for s,side in SIDES:
        for place,y in [('Front',-.546),('Rear',.424)]:
            yield Socket(mode,'F04' if mode=='Frame' else 'M17',
                         'Frame_17_'+place+'_'+side,(s*.664,y,z-.206),'small')
    yield Socket(mode,'F06' if mode=='Frame' else 'M18',
                 'Frame_03_Neck',(0.,0.,z-.179),'central')


def cut(key,blank):
    from solid_mesh import Manifold
    if key=='Frame_17_Front_L':
        blank+=stock(Manifold.sphere(CUPS['small'].radius,64),1)
    if key=='Frame_03_Neck':
        socket=list(bearings('Frame'))[-1]
        p=socket.center
        r=socket.shape.radius
        # Free space for the return edge of the central cup. Retain the
        # transverse bosses on the two sides of the original blue crossbeam.
        blank-=stock(ring(-.119,.22,.275).translate(p))
        stem=profile([(-.19,.15),(-.12,.117),(-.084,.096),(.006,.096)])
        blank+=stock((stem+Manifold.sphere(r,64)).translate(p))
    if key=='Frame_15':
        for socket in bearings('Frame'):
            blank=socket.shape.add_to(blank,socket.center)
    return blank


def flat_cap(body):
    """Low relief above the five working cups. All heights from head_bottom."""
    from manifold3d import CrossSection
    from end_profiles import polygon, transverse
    from appearance import rounded, stamped
    from retainers import PINS, make_pin
    z=MODEL['head_bottom']['Frame']
    def raised(profile,lo,hi,tag):
        return stamped(profile.extrude(hi-lo).translate((0.,0.,lo)),tag)
    def pad(x,y,w,h,r,lo,hi,tag):
        return raised(rounded(w,h,r).translate((x,y)),lo,hi,tag)
    body=body.translate((0.,0.,-z)).trim_by_plane((0.,0.,-1.),-.066)
    # Leave the countersunk crowns of the four underside cups below the
    # main deck. Don't machine the free skirts or close their radial slots.
    for s in (-1,1):
        for y in (-.546,.424):
            body-=stock(ring(-.061,.204,.157).translate((s*.664,y,0.)),1)
        # Side flange with two separate raised lands, hiding the root of
        # the sprung stud in a transverse recess.
        body-=pad(.685*s,-.053,.291,.259,.018,-.14,.160,1)
        body+=pad(.684*s,-.053,.158,.401,.019,-.105,-.064,1)
        for y in (-.211,.105):
            body+=pad(.625*s,y,.276,.085,.014,-.113,.023,1)
        for x,y,r in ((.391,-.173,.041),(.391,-.296,.026),(.327,-.218,.019),
                      (.391,.169,.025),(.311,.132,.019)):
            body-=stock(ring(.026,.089,r).translate((s*x,y,0.)),2)
    # Low dial and inset ring above the central cup. The shoulder is
    # continuous, with no ball, lateral shaft or pillars above this plane.
    body+=stock(ring(.055,.081,.273,.255),1)
    body+=stock(ring(.077,.093,.240,.229),1)
    body+=stock(ring(.077,.096,.183,.176),1)
    shield=polygon([(-.169,-.797),(.169,-.797),(.216,-.607),(.22,-.401),
                    (.147,-.249),(-.147,-.249),(-.22,-.401),(-.216,-.607)],.035)
    body+=raised(shield,.045,.072,1)
    body+=raised(shield.offset(-.033),.070,.0758,1)
    # Four aft vanes stop short of the back guard during downward insertion.
    fin=polygon([(.476,-.116),(.694,-.119),(.732,-.081),(.732,.003),
                 (.578,.065),(.476,.065)],.014)
    for x in (-.146,-.049,.049,.146):
        body+=transverse(fin,x-.026,x+.026,1)
    base=body.translate((0.,0.,z))
    saddle=base
    for side in ('L','R'):
        saddle=make_pin(saddle,PINS['saddle_'+side])
    return saddle,base


def guide(body,sign,base):
    """A low shoulder entering the side recess at both head inclinations."""
    from end_profiles import polygon,transverse
    from retainers import CATCHES, pose
    from solid_build import cutter
    key='Frame_08' if sign>0 else 'Frame_07'
    side=polygon([(-.225,-.102),(-.006,-.102),(.038,.074),(.116,.218),
                  (.123,.521),(.048,.590),(-.194,.589),(-.226,.364)],.020)
    foot=transverse(side,*sorted((sign*.597,sign*.808)),1)
    # At F12 and M36 the head slides down over the saddle. The two socket
    # axes differ by the working tilt of the fitted head, not by side.
    tool=cutter(base,(0.,0.,-.36))
    for joint in CATCHES:
        if not joint.pin.startswith('saddle_') or joint.female!=key:
            continue
        t=np.linalg.inv(pose(joint.mode,key)) @ pose(joint.mode,'Frame_15')
        foot-=tool.transform(t[:3])
        foot-=stock(joint.bore(),1)
    # The old tall fork was a pitch gauge. Restore its two intersecting
    # blind sockets to solid stock inside the existing guide web so they
    # cannot leave a trapped cavity above the lower lock.
    web=stock(block((sign*.669,.020,.632),(.172,.190,.214)),1)
    return body+foot+web
