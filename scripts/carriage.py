"""C02. Opposed travel limits and double-ramped detents for the sliding pilot.

In flight the short rails sit above the console arms. After the two side
walls have been turned 90 degrees they engage the closed-ended slots.
"""
from dataclasses import dataclass
import numpy as np
from retainers import DESIGN,FIT,pose,stock,block
from placements import translate


@dataclass(frozen=True)
class Carriage:
    front: float
    back: float
    height: float
    rib_half_height: float
    reach: float
    stroke: float
    press: float
    beam_wall: float
    barb: float

    def __post_init__(self):
        if not (self.front<self.back and 0.<self.barb < self.press < self.rib_half_height
                and self.stroke>self.back-self.front+.18):
            raise ValueError('Invalid seat lock')

    @property
    def pin(self):
        return 'seat_lock'

    mode='Combined'
    step='M08'
    male='Cockpit_02_A'
    female='Cockpit_02_D'
    mates=('Cockpit_02_C','Cockpit_02_D')

    @property
    def shape(self):
        return self

    @property
    def world(self):
        # Local Y in the flexure test is the direction of the two tongues.
        return np.array([[0,1,0,0],[-1,0,0,0],[0,0,1,self.height],[0,0,0,1]],float)

    @property
    def root(self):
        return self.back+self.stroke-.001

    @property
    def crest(self):
        return self.back+.070

    @property
    def outside(self):
        return self.reach-.013

    def deflect(self,xyz,factor=1.):
        if not 0. <= factor <= 1.:
            raise ValueError('Invalid carriage lock position')
        q=xyz.copy()
        x,y,z=q.T
        u=-x
        active=((u>self.back-.046) & (u<self.root)
                & (np.abs(y) >= self.outside-self.beam_wall-.002)
                & (np.abs(y) <= self.reach+self.barb+.002)
                & (np.abs(z) < self.rib_half_height-.003))
        t=np.clip((self.root-u[active])/(self.root-self.crest),0.,1.)
        q[active,1] -= np.sign(y[active])*factor*self.press*t*t*(3.-t)*.5
        return q

    def rail(self):
        """Radius on all four lead-ins. Top and bottom are bearing surfaces."""
        from solid_mesh import Manifold
        mid=(self.front+self.back)*.5
        length=self.back-self.front
        w=self.rib_half_height
        shape=Manifold.batch_hull([
            block((self.reach+.007,mid,self.height),(.014,length-.03,2*w-.016)),
            block((.529,mid,self.height),(2*(.529-self.reach-.012),length,2*w))
        ])
        return shape

    def tongue(self):
        from solid_mesh import Manifold
        h=self.rib_half_height-.010
        a,b=self.outside-self.beam_wall,self.outside
        end=self.back-.027
        root=self.root+.024
        beam=block(((a+b)/2,(end+root)/2,self.height),(b-a,root-end,2*h))
        base=block((b-.005,self.crest,self.height),(.02,.114,2*h))
        top=block((self.reach+self.barb-.004,self.crest,self.height),(.008,.013,2*h-.014))
        return beam + Manifold.batch_hull([base,top])

    def socket(self):
        g=FIT['rail']
        start,finish=self.front-g,self.back+self.stroke+g
        a,b=self.outside-self.beam_wall-self.press-.025,.6
        return block(((a+b)/2,(start+finish)/2,self.height),
                     (b-a,finish-start,2*(self.rib_half_height+g)))

    def cut(self, key,blank):
        if key==self.male:
            t=np.linalg.inv(pose(self.mode,key))[:3]
            for sign in (1,-1):
                def local(tool):
                    if sign<0:
                        tool=tool.mirror((1,0,0))
                    return stock(tool.transform(t))
                blank=blank-local(self.socket())
                blank=blank+local(self.tongue())
        elif key in self.mates:
            rail=self.rail()
            if key.endswith('C'):
                rail=rail.mirror((1,0,0))
            t=np.linalg.inv(pose(self.mode,key))[:3]
            blank=blank+stock(rail.transform(t))
        return blank


CARRIAGE=Carriage(**DESIGN['carriage'])
