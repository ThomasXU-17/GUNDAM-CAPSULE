"""Reusable split pins, bearing grooves and their reversible squeeze test.

The dimensions below describe inferred mating features in the model's datum.
The two halves have a rounded relief at the root and short, double-ramped
lips at the tip. Squeezing a pin is only a kinematic clearance experiment.
It predicts neither the load nor the elastic limit of a printed part.
"""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import json
import numpy as np

import placements

ROOT=Path(__file__).resolve().parents[1]
DESIGN=json.loads((ROOT/'configs/mechanisms.json').read_text(encoding='utf-8-sig'))
FIT=DESIGN['fit']


@dataclass(frozen=True)
class SplitPin:
    master: str
    root: tuple
    axis: tuple
    bend: tuple
    radius: float
    crest: float
    end: float
    lip: float
    half_slot: float
    press: float
    bead_end: float=0.
    rigid_bead: bool=False

    @property
    def flex_start(self):
        return .02601 if self.master=='Cockpit_23' else .005

    @property
    def flex_end(self):
        # The nose hooks have a short, flat-sided bead. Bending the bevel
        # itself can invert its small edge facets. Bend the stem and keep the
        # bevel and both lead-in ramps together as one translating end.
        return self.ramp_start if self.rigid_bead else self.crest-.005

    @property
    def shoulder(self):
        return self.bead_end or self.end

    def __post_init__(self):
        if (not 0 < self.lip < self.press < self.half_slot < self.radius
                or not 0.05 < self.crest < self.shoulder-.025 <= self.end-.025
                or not np.allclose(self.frame[:3,:3].T @ self.frame[:3,:3],np.eye(3))):
            raise ValueError('Invalid pin definition for '+self.master)

    @property
    def frame(self):
        t=placements.translate(*self.root)
        t[:3,:3]=np.column_stack((np.cross(self.bend,self.axis), self.bend, self.axis))
        return t

    @property
    def ramp_start(self):
        return self.crest-min(.029, self.crest*.19)

    def deflect(self, xyz, factor=1.):
        """Displace the free ends in pin coordinates while leaving the root fixed."""
        if not 0 <= factor <= 1:
            raise ValueError('Invalid squeeze')
        q=xyz.copy()
        x,y,z=q.T
        active=((z>0.) & (z<self.end+.0001) & (x*x+y*y < (self.radius+self.lip+.003)**2))
        # Keep the drilled root and the first unbroken ring undeformed.
        root=self.flex_start
        u=np.clip((z[active]-root)/(self.flex_end-root),0.,1.)
        # Cantilever profile, normalised to the peak of the latch.
        q[active,1] -= np.sign(y[active])*self.press*factor*(u*u*(3-u)/2)
        return q


PINS={name:SplitPin(**{k:(tuple(v) if isinstance(v,list) else v) for k,v in d.items()})
      for name,d in DESIGN['split_pins'].items()}


def ring(lo, hi, r, r_end=None):
    from solid_mesh import Manifold
    return Manifold.cylinder(hi-lo,r,r if r_end is None else r_end,64).translate((0,0,lo))


def block(at, size):
    from solid_mesh import Manifold
    return Manifold.cube(size,True).translate(at)


def profile(points):
    from solid_mesh import Manifold,OpType
    bodies=[ring(a,b,r,s) for (a,r),(b,s) in zip(points,points[1:])]
    return Manifold.batch_boolean(bodies,OpType.Add)


def stock(tool, tag=0):
    from solid_mesh import arrays,solid
    return solid(*arrays(tool)[:2],tag)


def make_pin(blank, pin):
    """Turn the tip, mill two flats on the bead, then drill the slot root."""
    r,l,c,e=pin.radius,pin.lip,pin.crest,pin.end
    local=pin.frame[:3]
    # Keep the shoulder and its inner fillet. The bearing begins just outside it.
    cut=.026 if pin.master in ('Cockpit_23','Frame_21_Foot_L') else .003
    blank=blank-stock(ring(cut,e+.016,r+.014).transform(local))
    # A shallow turned relief also locates the root in the exported
    # triangulation. No face spans the solid stem and the moving lip.
    neck=[(.008,r),(.02,r-.002),(.038,r)] if pin.master in ('Cockpit_07','Cockpit_08') else []
    shaft=profile([(-.015,r),*neck,(e-.014,r),(e-.003,r-.007),(e,r-.012)])
    lead=profile([(pin.ramp_start,r-.0006),(c-.004,r+l),(c+.004,r+l),
                  (pin.shoulder-.008,r-.004)])
    lead=lead ^ block((0,0,c),(r*1.04,r*3,.156))
    w=pin.half_slot
    relief=ring(-r*1.45,r*1.45,w).rotate((0,90,0))
    slot=block((0,0,.5*e+.011),(3*r,2*w,e+.022))
    return (blank+stock((shaft+lead).transform(local))) - stock((relief+slot).transform(local))


@lru_cache(None)
def drawings():
    # Same transforms as the Blender placements, independent of prior output.
    return {m:{**(placements.frame(m) if m in ('Frame','Combined') else {}),
               **(placements.cockpit(m) if m in ('Cockpit','Combined') else {})}
            for m in placements.MODEL['modes']}


def pose(mode,key):
    if key.startswith('Armor_'):
        number=int(key.split('_')[1])
        head=number in {1,2,3,4,6,9,10,12,13,14,15,16,17,18,19,20,21,22,26}
        return placements.armor(key,'Helmet' if head else 'Support',mode)
    if mode=='Cockpit' and key in ('Cockpit_02_C','Cockpit_02_D','Cockpit_02_E',
                                   'Cockpit_18','Cockpit_20','Cockpit_21','Cockpit_15','Cockpit_16'):
        return np.eye(4)
    return drawings()[mode][key]


def beam_pin(side):
    # The same collar is used on the shoulder post in A16, and the
    # longeron boss in M21. Locate a second physical pin by its mate.
    from dataclasses import replace
    shoulder=PINS['shoulder_tip']
    beam='Cockpit_'+('08' if side=='L' else '07')
    support=pose('Armor','Armor_07_'+side)
    t=(np.linalg.inv(pose('Combined',beam)) @ placements.translate(z=4.12)
       @ support @ shoulder.frame)
    return replace(shoulder,master=beam,root=tuple(t[:3,3]),axis=tuple(t[:3,2]),bend=tuple(t[:3,1]))


for _,side in placements.SIDES:
    PINS['longeron_'+side]=beam_pin(side)
    from helmet_links import plug
    PINS['shell_'+side]=plug(1 if side=='L' else -1,side)


def mating_frame(mode, male, female, pin):
    if placements.canonical(male)!=pin.master:
        raise ValueError('Wrong pin for '+male)
    return np.linalg.inv(pose(mode,female)) @ pose(mode,male) @ pin.frame


@dataclass(frozen=True)
class Catch:
    mode: str
    step: str
    pin: str
    male: str
    female: str
    entry: float
    depth: float

    @property
    def shape(self):
        return PINS[self.pin]

    @property
    def socket(self):
        return mating_frame(self.mode,self.male,self.female,self.shape)

    @property
    def world(self):
        return pose(self.mode,self.male) @ self.shape.frame

    def bore(self):
        """An annular, rotation-invariant locking groove with a lead-in chamfer."""
        p=self.shape
        r,c=p.radius+FIT['bearing'],p.crest
        outside=p.radius+p.lip+FIT['recess']
        a=self.entry
        b=self.depth
        h=.0045 if self.pin=='spoiler' else FIT['lead']
        points=[(a-.022,r+h),(a,r+h),(a+.013,r),(p.ramp_start-.005,r),
                (c-.007,outside),(c+.008,outside),(p.shoulder-.004,r),(b,r)]
        if self.pin.startswith('bridge_'):
            # M20/M21 slide the same front bridge in from the open side.
            # The fully relaxed bead fits across the channel. A16 needs
            # both split tips to flex to enter through the narrower mouth.
            from manifold3d import CrossSection,Manifold
            points[0]=(a-.09,r+h)
            outline=[(s,z) for z,s in points]+[(-s,z) for z,s in reversed(points)]
            section=CrossSection([outline])
            width=Manifold.extrude(section,.24)
            shift=-.06 if self.pin.endswith('_L') else -.18
            local=np.array([[0,0,1,shift],[1,0,0,0],[0,1,0,0],[0,0,0,1.]])
            return width.transform((self.socket@local)[:3])
        return profile(points).transform(self.socket[:3])


def registry():
    for sign,side in placements.SIDES:
        yield Catch('Frame','F03','side_rod','Frame_16_'+side,'Frame_03_Neck',.071,.229)
        yield Catch('Cockpit','C09','duct_'+side,'Cockpit_16' if sign>0 else 'Cockpit_15',
                    'Cockpit_08' if sign>0 else 'Cockpit_07',.027,.29)
    yield Catch('Cockpit','C03','canopy_lock','Cockpit_02_E','Cockpit_18',.021,.1927)
    for m,st in [('Armor','A04'),('Combined','M27')]:
        yield Catch(m,st,'visor','Armor_17','Armor_26',.184,.354)
    for m,st in [('Armor','A10'),('Combined','M02')]:
        yield Catch(m,st,'pedestal','Armor_11','Armor_05',.005,.1816)
    yield Catch('Armor','A17','head_post','Armor_11_Ram','Armor_01_Frame',-.091,.1657)
    yield Catch('Combined','M06','sole','Cockpit_01','Armor_05',-.004,.1566)
    for sign,side in placements.SIDES:
        for mode,step in (('Frame','F12'),('Combined','M36')):
            yield Catch(mode,step,'saddle_'+side,'Frame_15',
                        'Frame_08' if sign>0 else 'Frame_07',.008,.1350)
        for mode,step in (('Armor','A06'),('Combined','M32')):
            name='shell_'+side
            yield Catch(mode,step,name,PINS[name].master,'Armor_01_'+side,
                        .003,PINS[name].end+FIT['bearing'])
        name='hook_'+side
        yield Catch('Cockpit','C03',name,PINS[name].master,'Cockpit_22_'+side,.017,.1196)
        name='shield_'+side
        yield Catch('Cockpit','C07' if sign>0 else 'C08',name,PINS[name].master,
                    'Cockpit_21' if sign>0 else 'Cockpit_20',.001,.1696)
        pin='Armor_07_'+side
        foot='Frame_21_Foot_'+side
        hub='Frame_01_'+side
        yield Catch('Armor','A14','shoulder_root',pin,'Armor_11',.180,.3194)
        yield Catch('Armor','A16','shoulder_tip',pin,'Armor_'+('33' if sign>0 else '32'),-.007,.2055)
        yield Catch('Combined','M21','longeron_'+side,'Cockpit_'+('08' if sign>0 else '07'),
                    'Armor_'+('33' if sign>0 else '32'),-.007,.2055)
        yield Catch('Combined','M22','shoulder_tip',pin,hub,-.007,.218)
        yield Catch('Combined','M23','shoulder_root',pin,'Cockpit_'+('08' if sign>0 else '07'),-.025,.335)
        yield Catch('Frame','F05','support_foot',foot,hub,.024,.153)
        yield Catch('Combined','M16','support_foot',foot,'Cockpit_01',.0265,.1496)
        yield Catch('Cockpit','C11','axle_'+('left' if sign>0 else 'right'),
                    'Cockpit_23','Cockpit_24_'+side,.021,.1465)


    for mode,ear,rail,lip in [('Armor','A12','A15','A13'),('Combined','M04','M20','M13')]:
        yield Catch(mode,lip,'spoiler','Armor_34','Armor_28',.002,.201)
        for s,side in placements.SIDES:
            yield Catch(mode,ear,'clevis','Armor_08_'+side,'Armor_25' if s>0 else 'Armor_24',-.069,.305)
            yield Catch(mode,rail,'liner_'+side,'Armor_33' if s>0 else 'Armor_32',
                        'Armor_30' if s>0 else 'Armor_29',.064,.21)
    for s,side in placements.SIDES:
        yield Catch('Armor','A16','bridge_'+side,'Armor_31','Armor_33' if s>0 else 'Armor_32',.02,.244)


CATCHES=tuple(registry())


def _saddle_gauge(name):
    # Preserve the reference tooling used for the cockpit shields and
    # face. It has no entry in the motion registry or the parts library.
    x=.669 if name.endswith('_L') else -.669
    return SplitPin('Frame_15',(x,0.,2.894),(0.,0.,1.),(1.,0.,0.),
                    .067,.161,.212,.008,.027,.0105)


class _ToolingCatch(Catch):
    @property
    def shape(self):
        return _saddle_gauge(self.pin)


def cut(key,blank):
    if key=='Armor_11':
        # Clear the ends of both support arms. No part of the inside
        # casting may project into the detent groove in the outer sleeve.
        from seats import pin as journal
        for sign in (-1,1):
            lo,hi=sorted((sign*.335,sign*.694))
            blank-=stock(journal((lo,.14,1.67),(hi,.14,1.67),.098,0))
            # Continue with a smaller pilot bore. A channel cut by the
            # unloaded pin would leave an internal web in the moving split.
            tip,land=sorted((sign*.144,sign*.348))
            blank-=stock(journal((tip,.14,1.67),(land,.14,1.67),.087,0))
    if key=='Armor_31':
        for side in (-1,1):
            blank-=stock(block((side*.957,-2.697,.685),(.192,.262,.28)))
    if key in ('Armor_32','Armor_33'):
        x=.973 if key=='Armor_33' else -.973
        blank+=stock(block((x,-2.673,.677),(.19,.263,.224)))
    if key=='Armor_28':
        blank+=stock(block((0,-3.196,.42),(.148,.086,.11)))
    # F08 captures the rear tongue of F09 only after the right half
    # has received the antenna assembly from the front.
    if key in ('Frame_08','Frame_09'):
        from seats import pin as journal
        y,z=-1.117,1.935
        if key=='Frame_08':
            blank+=stock(block((.215,y,z),(.124,.159,.138)))
            blank+=stock(journal((.042,y,z),(.186,y,z),.0305,0))
        else:
            blank-=stock(journal((.0405,y,z),(.153,y,z),.032,0))
    if key in ('Frame_07','Frame_08'):
        sign=1 if key=='Frame_08' else -1
        blank+=stock(block((sign*.735,0.,.613),(.349,.282,.274)))
    for name,pin in PINS.items():
        if pin.master!=key:
            continue
        if name.startswith('saddle_'):
            # Low side sockets and their mating catches are cut together
            # from the finished head and cup registers in saddle.py.
            pin=_saddle_gauge(name)
            neck=profile([(-.18,.075),(-.045,.075),(-.026,.067),(.004,.067)])
            blank+=stock(neck.transform(pin.frame[:3]))
        if name.startswith('longeron_'):
            # Box rib and stepped transition under the radial flexure.
            sign=pin.axis[0]
            x=sign*.91
            tr=np.linalg.inv(pose('Combined',key))[:3]
            rib=block((x,.5,4.961),(.15,.216,.474))
            plug=profile([(-.218,.107),(-.074,.107),(-.051,.095),
                          (-.041,.095),(-.039,pin.radius),(.004,pin.radius)])
            blank+=stock(rib.transform(tr))
            blank+=stock(plug.transform(pin.frame[:3]))
        if name.startswith('duct_'):
            # Leave the round locator alone. Add a second, sprung
            # journal on the side plate below the longeron's pivot.
            foot=profile([(-.031,.139),(-.012,.139),(.001,.124),(.004,pin.radius)])
            blank+=stock(foot.transform(pin.frame[:3]))
        blank=make_pin(blank,pin)
    applied={}
    for joint in CATCHES:
        if placements.canonical(joint.female)!=key:
            continue
        if joint.pin.startswith('saddle_'):
            joint=_ToolingCatch(joint.mode,joint.step,joint.pin,joint.male,joint.female,-.012,.2136)
        if joint.female!=key:
            # Repeated wheels and disks are bored in their original left hand.
            continue
        if joint.step=='M04':
            # Opposite barrel orientations share the A12 bearing axis.
            continue
        if joint.step=='C09':
            sleeve=profile([(.027,.128),(.039,.146),(.247,.146),(.261,.137)])
            blank+=stock(sleeve.transform(joint.socket[:3]))
        if joint.step=='M23':
            # Complete the tube on the side beam. The same tube is present
            # inside the airframe when the pins are not in use.
            sleeve=profile([(-.023,.105),(-.010,.126),(.251,.126),(.269,.111)])
            blank=blank+stock(sleeve.transform(joint.socket[:3]))
        token=tuple(joint.socket.round(8).ravel())
        p=joint.shape
        signature=(p.radius,p.lip,p.end,p.crest,joint.entry,joint.depth)
        if token in applied:
            if applied[token]!=signature:
                raise RuntimeError('Conflicting socket profiles for '+key)
            continue  # e.g. A10 and M02 use the very same receptacle
        applied[token]=signature
        blank=blank-stock(joint.bore())
    return blank


def squeezed(part, joint, fraction=1.):
    """Test-only deformation of actual exported vertices in the world datum."""
    from solid_mesh import arrays,solid
    if fraction==0.:
        return part
    v,f,t=arrays(part)
    world=joint.world
    r,o=world[:3,:3],world[:3,3]
    local=(v-o) @ r
    moved=joint.shape.deflect(local,fraction)
    if not np.any(moved!=local):
        raise ValueError(f'{joint.step}: no split end on {joint.male}')
    return solid(v+(moved-local) @ r.T, f,t)


def latch(step, side):
    if step=='C09':
        return next(j for j in CATCHES if j.pin=='duct_'+side)
    return next(j for j in CATCHES if j.step==step and
                (j.female if step=='C11' else j.male).endswith('_'+side))
