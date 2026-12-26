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
