"""Canonical solids in one datum, machined against every mating position."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import os
import tempfile
import time
from solid_mesh import ROOT, np, patches, exposed, self_hits, solid, arrays, union, Manifold, OpType
from placements import armor, canonical, head, installed, layouts
from seats import mill, RELIEF
import pilot_fit
from retainers import DESIGN

NOSE_CLEARANCE = DESIGN['nose']['drop']+DESIGN['nose']['roll_lift']

# Earlier features cut receiving features later in the order. Repeated
# components use one tool path reconciled over *all* of their placements.
ORDER = """
A06_L A06_R A07_L A09 A10 F16_L F17_Front_L
C09 C02_G C02_F C13_L C24_L C17_Door_L C17_Door_R
A08_L A11_Ram A24 A25 A05 A11
F01_L F18_L F19 F20 F21_L F21_Foot_L F03_Link_L F03_Link_R
F15 F06 F03_Neck F03_A F03_B F03_C
A12 F10 F11 F09 A15 A16 A14 A21 A26 A02_A A02_A_R A02_C A17 A18 A19 A20
A13 A22 A02_B A03 A04 A01_C A01_D A01_Frame A01_Arm_L A01_Arm_R A01_L A01_R
F12 F13 F14 F04 F05 F02 F07 F08
C02_E C02_B C02_A C14 C23 C02_C C02_D C07 C08 C17
A34 A28 A23 A31 A27 A32 A33 A29 A30
C03 C04 C11 C12 C05 C06 C18 C29 C30 C10 C25 C26 C27 C28 C22_L C22_R
C20 C21 C15 C16 C19 C01 F07_Rim F08_Rim
""".split()


def key_of(s):
    return {'A':'Armor_', 'F':'Frame_', 'C':'Cockpit_'}[s[0]] + s[1:]


def code(key):
    a,b=key.split('_',1)
    return a[0]+b


def clean(b, t=.00005, eps=.000017):
    scale=max(.1,*map(abs,b.bounding_box()))
    b=b.with_precision(eps/scale).simplify(t)
    return solid(*arrays(b))


def main_shell(key,b,op):
    shells=sorted(b.decompose(),key=lambda x:-x.volume())
    if not shells or shells[0].volume()<=0:
        raise RuntimeError('Lost '+key+' during '+op)
    spare=sum(max(0,s.volume()) for s in shells[1:])
    cavities=sum(min(0,s.volume()) for s in shells[1:])
    return shells[0], 100*spare/shells[0].volume(), -100*cavities/shells[0].volume()


def guides(mode):
    """Relative travel in world coordinates for documented slide-in joints."""
    paths={}
    def stroke(first,second,xyz):
        i,j=key_of(first),key_of(second)
        d=np.asarray(xyz,dtype=float)
        if d.shape!=(3,) or not np.isfinite(d).all() or np.linalg.norm(d)<1.e-8:
            raise ValueError(f'Invalid stroke {first}, {second}')
        paths.setdefault((i,j),[]).append(d)
        paths.setdefault((j,i),[]).append(-d)

    if mode in ('Frame','Combined'):
        r=head(mode)[:3,:3]
        forward=-r[:,1]
        stroke('F06','F03_Neck',(0.,0.,1.12))
        stroke('F03_Neck','F03_A',(0.,0.,1.12))
        for s,side,arm,tip in ((1,'L','F03_C','F19'),(-1,'R','F03_B','F20')):
            lat=(s*.67,0.,0.)
            link='F03_Link_'+side
            cheek='F08' if s>0 else 'F07'
            for core in ('F13','F14'):
                stroke(cheek,core,(s*1.4,0.,0.))
            if mode=='Combined':
                for core in ('A01_Frame','A06_'+side,'A17','A21',
                             'A20' if s>0 else 'A19','F12'):
                    stroke(cheek,core,(s*1.4,0.,0.))
            stroke(link,arm,(-s*.52,0.,0.))
            stroke(link,'F03_Neck',(s*.54,0.,0.))
            stroke('F18_'+side,arm,lat)
            if mode=='Frame':
                stroke('F16_'+side,'F03_Neck',lat)
                stroke(tip,arm,lat)
            if mode=='Combined':
                stroke(arm,'A11_Ram',lat)
                nose='C22_'+side
                beam='C08' if s>0 else 'C07'
                shield='C06' if s>0 else 'C05'
                stroke(link,nose,(s*.55,0.,0.))
                stroke(nose,'F03_Neck',(s*.85,0.,0.))
                stroke(beam,arm,(s*.85,0.,0.))
                stroke(beam,nose,(s*.85,0.,0.))
                for base in (beam,nose,'F03_Neck'):
                    stroke(shield,base,(s*.83,0.,0.))
                for part in ('F15','F17_Rear_'+side):
                    stroke(part,shield,(0.,0.,.98))
        for ref in ('F07','F08'):
            stroke('F12',ref,forward*.92)
        if mode=='Frame':
            for ref in ('F04','F05','F07','F08'):
                stroke('F02',ref,-forward*.88)
            for ref in ('F09','F10','F11','F14'):
                stroke('F12',ref,forward*.92)
        else:
            for ref in ('A17','A26','F09','F10','F11','A02_A','A02_A_R','A02_C','F13'):
                stroke('F12',ref,forward*1.25)
            for ref in ('F04','F05'):
                stroke(ref,'A01_Frame',-forward*.83)
            for ref in ('A13','A14','A12'):
                stroke(ref,'F12',forward*.65)
    if mode in ('Armor','Combined'):
        front=-head(mode)[:3,1]
        for base in ('A02_A','A02_A_R'):
            stroke('A02_C',base,front*.7)
        stroke('A21','A26',-front*.62)
        for s,rail in ((1,'A30'),(-1,'A29')):
            stroke(rail,'A27',(s*.76,0.,0.))
            # Close the collar from the front at A16 or slide onto the
            # cross slots on the two separate rails at M20 and M21.
            stroke('A31','A33' if s>0 else 'A32',
                   (0.,-.8,0.) if mode=='Armor' else (-s*.72,0.,0.))
            stroke('A08_L' if s>0 else 'A08_R','A25' if s>0 else 'A24',(s*.84,0.,0.))
            if mode=='Combined':
                stroke('A31','A28',(s*.264,0.,0.))
                stroke('A27','F18_R' if s>0 else 'F18_L',(s*.264,0.,0.))
        for s,cap,gun,sidepane,inner in ((1,'A04','A10','A02_A','F11'),
                                         (-1,'A03','A09','A02_A_R','F10')):
            for base in ('A01_C',gun,sidepane,'A02_B','A02_C',inner if mode=='Combined' else 'A22'):
                stroke(cap,base,(s*1.17,0.,0.))
        if mode=='Combined':
            for base in ('A26','A21'):
                stroke('F14',base,front*1.57)
    if mode=='Armor':
        stroke('A22','A17',-head(mode)[:3,1]*1.5)
        stroke('A23','A11',(0.,-.84,.1092))
        stroke('A28','A23',(0.,0.,.52))
        for x,bar in ((1,'A25'),(-1,'A24')):
            stroke(bar,'A23',(x*.82,0.,0.))
    if mode in ('Cockpit','Combined'):
        stroke('C09','C02_G',(0.,-.47,0.))
        stroke('C09','C02_B',(0.,.5,0.))
        stroke('C02_G','C02_B',(0.,.52,0.))
        stroke('C02_G','C02_A',(0.,-1.32,0.))
    if mode=='Cockpit':
        stroke('C10','C14',(0.,.76,.76))
        for s,deck,nose,beam,cage,leg,intake,link,post in (
                (1,'C02_D','C22_L','C08','C26','C28','C16','C21','C30'),
                (-1,'C02_C','C22_R','C07','C25','C27','C15','C20','C29')):
            for trim in (deck,'C02_B','C02_A'):
                for top in (nose,'C18'):
                    stroke(trim,top,(0.,0.,NOSE_CLEARANCE))
            stroke('C10',cage,(-s*1.1,0.,0.))
            stroke(leg,cage,(0.,0.,-1.4))
            stroke(deck,'C02_A',(s*.85,0.,0.))
            stroke('C18',nose,(0.,0.,.81))
            for other in ('C02_A',deck,'C14'):
                stroke(beam,other,(s*1.1,0.,0.))
            stroke(leg,deck,(s*1.1,0.,0.))
            # The inner heel sits behind the vanes. Both ends of the
            # bracket must pass through the side opening before removal.
            stroke(link,intake,(s*DESIGN['intake']['withdrawal'],0.,0.))
            stroke(post,link,(0.,1.28,0.))
        for x,wall,rail,outer,front,disk in (
                (1,'C08','C26','C16','C04','C21'),(-1,'C07','C25','C15','C03','C20')):
            stroke('C17',wall,(0.,0.,-1.02))
            for q in (front,disk,outer):
                stroke(q,rail,(x*1.02,0.,0.))
            stroke(outer,wall,(x*1.02,0.,0.))
            stroke(outer,'C17',(x*1.02,0.,0.))
            stroke(front,wall,(x*1.02,0.,0.))
    if mode=='Combined':
        stroke('C02_F','C02_A',(0.,0.,.47))
        for s,side,wall,beam,cage,leg,plate,rail in (
                (1,'L','C02_D','C08','C26','C28','C04','C12'),
                (-1,'R','C02_C','C07','C25','C27','C03','C11')):
            stroke('C14',wall,(0.,.75,0.))
            stroke(leg,cage,(0.,1.4,0.))
            stroke(beam,wall,(s*.84,0.,0.))
            stroke('A28',beam,(0.,0.,1.38))
            stroke('C30' if s>0 else 'C29',leg,(s*1.,0.,0.))
            from placements import cockpit
            stroke(rail,plate,tuple(cockpit('Combined')[key_of(plate)][:3,2]*.78))
            from placements import frame
            stroke('F16_'+side,'A08_'+side,tuple(.62*frame(mode)['Frame_16_'+side][:3,0]))
            stroke('C14','C22_'+side,(0.,-1.15,-.5704))
            stroke(wall,'C22_'+side,(0.,-1.15,-.5704))
        # M03. The red trunnion enters the middle spine while both arms
        # are temporarily spread, along the axis of the deployed ram.
        stroke('A11_Ram','F03_A',(0.,-.693,-1.443))
        for x,bar,arm,wall,spine,panel,leg in (
                (1,'A25','F03_C','C02_D','C08','C26','C28'),
                (-1,'A24','F03_B','C02_C','C07','C25','C27')):
            stroke(bar,arm,(x*.82,0.,0.))
            stroke('F19' if x>0 else 'F20',spine,(x*.61,0.,0.))
            for q in (panel,leg):
                stroke(q,wall,(x*1.02,0.,0.))
            stroke(panel,spine,(x*1.02,0.,0.))
        for ref in ('C07','C08','C22_L','C22_R','C25','C26','F03_Neck'):
            stroke('A23',ref,(0.,-2.35,.3525))
    return paths


def contacts(groups, blanks, clearance=.002):
    pose=layouts(groups)
    order={key_of(c): i for i,c in enumerate(ORDER)}
    if set(groups)!=set(order):
        raise RuntimeError('Tool order differs from parts '+str(set(groups)^set(order)))
    mates=defaultdict(dict)
    for mode,out in pose.items():
        paths=guides(mode)
        keys=sorted((i for i in out if installed(i,mode)), key=lambda k:(order[canonical(k)],k))
        bounds={i: blanks[canonical(i)].transform(out[i][:3]).bounding_box() for i in keys}
        for i,j in combinations(keys,2):
            a,b=bounds[i],bounds[j]
            required=(i,j) in paths
            if not required and any(a[k+3]+clearance < b[k] or b[k+3]+clearance < a[k] for k in range(3)):
                continue
            source,target=canonical(i),canonical(j)
            if target==source:
                continue
            rel=np.linalg.inv(out[j]) @ out[i]
            rel[np.abs(rel)<1e-12]=0.
            # Two different manual operations may share an identical
            # installed transform. Keep each independent stroke, without
            # filling in material between their directions of travel.
            pair=(source,tuple(rel.ravel().round(8)))
            _,strokes=mates[target].setdefault(pair,(rel,[]))
            for direction in paths.get((i,j),()):
                vector=(out[i][:3,:3].T @ direction).round(12)
                move=tuple(np.where(vector==0.,0.,vector).tolist())
                if move not in strokes:
                    strokes.append(move)
    # C03: only translate forward after lifting the two L-shaped toes.
    # A separate pass retains the undercut at the foot of the recess.
    from placements import translate
    for deck,side in (('Cockpit_02_D','L'),('Cockpit_02_C','R'),('Cockpit_02_B',None),('Cockpit_02_A',None)):
        rel=translate(z=NOSE_CLEARANCE)
        for nose in (['Cockpit_22_'+side] if side else ['Cockpit_22_L','Cockpit_22_R'])+['Cockpit_18']:
            mates[nose][deck,tuple(rel.ravel().round(8))]=(rel,[(0.,1.38,0.)])
            # C03: allow a small roll to seat the starboard toe first.
            # Expand only across the deck and upwards. The undercut on Y
            # must still prevent releasing either toe without lifting.
            lo,hi=(-.072,.015) if nose=='Cockpit_18' else (-.029,.077)
            drift=tuple((x,0.,dz) for x in (lo,hi) for dz in (-.017,NOSE_CLEARANCE+.022))
            mates[nose][deck,tuple(np.eye(4).ravel())][1].append(drift)
    # The right hand rail enters first. Relieve the bridge at the
    # offset above the grille as well as along the seating direction.
    for s in (-1,1):
        rel=translate(x=s*.257)
        mates['Armor_31']['Armor_28',tuple(rel.ravel().round(8))]=(rel,[(0.,0.,-.24)])
    # M26: the mask is installed through the opened face. In the datum
    # of F14, the three raised hinges move toward +Y during withdrawal.
    from placements import at,turn
    from hinges import JAW,CHEEK,HINGE_ANGLES
    for name,p,axis,angle in [('Armor_18',JAW,0,HINGE_ANGLES['jaw'])]+[
            ('Armor_'+k,(s*CHEEK[0],*CHEEK[1:]),2,s*HINGE_ANGLES['cheek'])
            for s,k in ((1,'20'),(-1,'19'))]:
        rel=at(p,p,turn(axis,np.radians(angle)))
        travel=tuple(np.round(rel[:3,:3].T @ (0.,1.57,0.),12))
        mates['Frame_14'][name,tuple(rel.ravel().round(8))]=(rel,[travel])
    # The band slides straight back. The hatch lip approaches the band
    # once more at the start of its swing. Cut both limiting attitudes.
    from hinges import NAPE
    pairs=mates['Armor_01_D']
    pairs['Armor_01_C',tuple(np.eye(4).ravel())]=(np.eye(4),[(0.,1.3,0.)])
    rel=at(NAPE,NAPE,turn(0,np.radians(1.82)))
    pairs['Armor_01_C',tuple(rel.ravel())]=(rel,[(0.,0.,0.)])
    # M01: the two links are tucked in while the shoulders are
    # pulled out. Clear a second lateral path before swinging at M03.
    from actuators import LINK_ANGLE
    combined=pose['Combined']
    for s,side in ((1,'L'),(-1,'R')):
        link,nose='Frame_03_Link_'+side,'Cockpit_22_'+side
        p=(s*.56,-1.019,.549)
        rest=combined[link] @ at(p,p,turn(0,np.radians(-LINK_ANGLE)))
        rel=np.linalg.inv(combined[nose]) @ rest
        mates[nose][link,tuple(rel.ravel().round(8))]=(rel,[(s*.55,0.,0.)])
    return mates


CACHE=ROOT/'cache/solids'


def save(path, **data):
    # Concurrent scratch builds may use the same content-addressed cache.
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        np.savez(stream,**data)
    os.replace(stream.name,path)


def digest(*values):
    h=hashlib.sha256()
    for v in values:
        h.update(np.ascontiguousarray(v).tobytes())
    return h.hexdigest()


# Travel in the cutter's own coordinates (the lower-priority receiver
# sees the opposite motion when the cutter stays on the support).
def sweep(source,target):
    if source in {'Armor_15','Armor_16'} and target=='Armor_14':
        return (0.,.50,0.)
    if source in {'Frame_10','Frame_11'} and target=='Frame_09':
        return (0.,-.50,0.)
    if source in {'Armor_24','Armor_25'} and target=='Cockpit_02_A':
        # The whole centre tray slides along world -Y on an assembled torso.
        # Mill the path of the two angled braces in their own coordinates.
        r=armor(source,'Support','Combined')[:3,:3]
        return tuple(r.T @ (0.,.62,0.))
    if source=='Cockpit_02_E' and target=='Cockpit_18':
        # A rising arc at the leading seal travels both up and forward.
        # Bound its first five degrees by a triangular sweep, not just the
        # two extreme poses of the canopy.
        return ((0.,-.112,.268),(0.,0.,.283))
    if source=='Armor_11_Ram' and target=='Armor_01_Frame':
        return (0.,0.,-.46)  # A17, lift helmet vertically from the pedestal
    inner={'Frame_09','Frame_10','Frame_11'}
    if source=='Armor_12' and target=='Armor_13':
        return (0.,0.,.52)  # A09: push the fork into the open top slot
    if source=='Armor_17' and target=='Armor_22':
        return (0.,.79,0.)  # A05: slide the bridge above the visor
    if target in {'Armor_01_L','Armor_01_R'} and source in {
            'Armor_01_C','Armor_01_D','Armor_17','Armor_19','Armor_20','Armor_22'}:
        s=1 if target.endswith('_L') else -1
        if source=='Armor_22':return ((-s*.18,0.,0.),(-s*.18,-.021,0.))
        if source=='Armor_01_C':return ((-s*.17,0.,0.),(-s*.17,-.079,0.))
        # Relieve the inside of the removable panels at their front and rear tabs.
        return (-.4 if target.endswith('_L') else .4,0.,0.)
    if (source, target) in {('Armor_01_L','Frame_08'), ('Armor_01_R','Frame_07')}:
        # M32. The same side tabs must also release past the cranial chassis.
        return (.46 if source.endswith('_L') else -.46,0.,0.)
    if source=='Armor_17' and target=='Armor_13':
        return (0.,.46,0.)  # clear the top edge of the visor as the brim slides in
    if source=='Armor_12' and target in inner|{'Armor_22'}:
        return (0.,-.62,0.)  # M35, insert the antenna key from the front
    if source=='Armor_13' and target in {'Armor_03','Armor_04','Armor_01_L','Armor_01_R','Armor_22'}:
        return (0.,-.62,0.)
    if source in inner and target in {'Armor_13','Armor_14','Armor_15','Armor_16'}:
        return (0.,.62*np.cos(.061),-.62*np.sin(.061))
    return (0.,0.,0.)


def cutter(b, travel):
    # A small Minkowski expansion of the actual fitted geometry, including
    # rebates and holes. No scaling about an arbitrary part origin.
    v,f,_=arrays(b)
    p=CACHE/'envelopes'/(digest(v,f,RELIEF,*([travel] if any(travel) else []))+'.npz')
    if p.exists():
        with np.load(p) as ar:
            return solid(ar['v'],ar['f'])
    b=solid(v,f)
    margin=Manifold.cube([RELIEF*2]*3,True)
    if any(travel):
        directions=np.reshape(travel,(-1,3))
        margin=Manifold.batch_hull([margin]+[margin.translate(t) for t in directions])
    raw=b.minkowski_sum(margin)
    env,chip,void=main_shell('tool',raw,'expansion')
    env=clean(solid(*arrays(env)[:2]),.00007,.000016)
    v,f,_=arrays(env)
    save(p,v=v,f=f)
    return solid(v,f)


def triangles_ok(v,f):
    a,b,c=v[f].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
    if area.min()<1e-14:
        return False
    if len(np.unique(v,axis=0))!=len(v):
        return False
    if len(self_hits(v,f)):
        return False
    return True


def exterior(key, v, f, tags):
    """Fill minor sealed recesses without touching an exposed triangle.

    Manifold.decompose() counts volumes. A single volume may still have
    multiple boundary components, e.g. a sealed torus below a turned lip.
    Inspect the independent indexed surfaces and preserve all paint indices.
    """
    shells=list(patches(v,f))
    if len(shells)==1:
        return v,f,tags,0.
    outer=[]
    pockets=[]
    for points,faces,indices in shells:
        body=solid(points,faces)
        if body.volume()>0:
            outer.append((points,faces,indices,body))
        elif body.volume()<0:
            pockets.append(solid(points,faces[:,::-1]))
        else:
            raise ValueError(key+': degenerate enclosed shell')
    if len(outer)!=1:
        raise ValueError(key+': floating or nested positive shell')
    points,faces,indices,body=outer[0]
    for pocket in pockets:
        if not (pocket-body).is_empty() or exposed((points,faces),arrays(pocket)):
            raise ValueError(key+': reversed shell not strictly inside the boundary')
    filled=100*sum(b.volume() for b in pockets)/body.volume()
    if filled>.25:
        raise ValueError(f'{key}: review trapped cavity of {filled:g}%')
    return points,faces,tags[indices],filled


def finish(key,b):
    # Sort out sliver triangles in the solid, before casting the single
    # master to Blender's float32 storage. Never repair a particular pose.
    for tol,eps in ((.00005,.000017),(.000035,.000014),(.00008,.000026),
                    (.0001,.000034),(.000125,.000045),(.000025,.000008)):
        result=clean(b,tol,eps)
        out,chip,void=main_shell(key,result,'finish')
        v,f,t,filled=exterior(key,*arrays(out))
        pivot=(v.min(axis=0)+v.max(axis=0))*.5
        local=(v-pivot).astype(np.float32).astype(float)
        if not triangles_ok(local,f):
            continue
        actual=solid(local,f,t)
        if actual.num_tri()!=len(f) or len(actual.decompose())!=1:
            continue
        return local+pivot,f,t,pivot,chip,void,filled
    raise ValueError(f'{key} remains invalid after float32 quantization')


def bridge_loops(v,f,t,pivot):
    """Keep the slot shoulders fixed as the two long A31 pin ends flex.

    The fitted barrel is straight. A triangulator can join its lip directly
    to a vertex *behind* the end of the root drill. Subdivide those faces at
    constant pin depths. Interpolate on the existing edges, once per edge, so
    both sides meet exactly and the unloaded shaft retains the original size.
    """
    from retainers import PINS
    pts=list(v)
    tris=[]
    tags=[]
    taken=set()
    for key in ('bridge_L','bridge_R'):
        pin=PINS[key]
        xyz=(v-pin.root) @ pin.frame[:3,:3]
        mask=np.linalg.norm(xyz[:,:2],axis=1)<pin.radius+pin.lip+.003
        depths=np.linspace(pin.flex_start,pin.ramp_start-.005,6)
        z=xyz[:,2]
        spans=z[f]
        edges={}
        def edge(a,b,d):
            if a>b:
                a,b=b,a
            k=a,b,d
            if k not in edges:
                edges[k]=len(pts)
                pts.append(v[a]+(d-z[a])/(z[b]-z[a])*(v[b]-v[a]))
            return edges[k]

        # Each unbroken triangle between the shoulder and the bead has
        # exactly one vertex at one end of the strip and two at the other.
        strip=(spans.min(axis=1)<depths[-1]) & (spans.max(axis=1)>depths[0])
        for i in np.flatnonzero(strip & mask[f].any(axis=1)):
            if (i in taken or not mask[f[i]].all() or
                    np.any((spans[i]>=depths[0]) & (spans[i]<=depths[-1]))):
                raise ValueError('Review pin band triangulation at '+key)
            taken.add(i)
            low=spans[i]<depths[0]
            at=int(np.flatnonzero(low if low.sum()==1 else ~low)[0])
            a,b,c=np.roll(f[i],-at)
            last=other=a
            for d in depths if low[at] else depths[::-1]:
                left,right=edge(a,b,d),edge(a,c,d)
                if last!=other:
                    tris.append((last,left,other))
                    tags.append(t[i])
                tris.append((other,left,right))
                tags.append(t[i])
                last,other=left,right
            tris.extend(((last,b,other),(other,b,c)))
            tags.extend((t[i],t[i]))
        if not edges:
            raise ValueError('Missing straight pin surface for '+key)
    keep=np.ones(len(f),dtype=bool)
    keep[list(taken)]=False
    local=(np.array(pts)-pivot).astype(np.float32).astype(float)
    faces=np.vstack([f[keep],tris])
    paint=np.concatenate([t[keep],tags])
    if not triangles_ok(local,faces):
        raise ValueError('Invalid pin strips after float32 storage')
    return local+pivot,faces,paint


def fit(groups,blanks,dest,raw=None,drawings=None):
    mates=contacts(groups,blanks)
    prepared={}
    redrawn={}
    records={}
    tools={}
    dest.mkdir(parents=True,exist_ok=True)
    for c in ORDER:
        start=time.time()
        key=key_of(c)
        b=blanks[key]
        begin=b.volume()
        samples=[]
        from actuators import collar_tools, link_tools
        cutters=[*collar_tools(key),*link_tools(key)]
        new_tools={}
        for (src,_),(rel,forced) in mates[key].items():
            # The M30 surrounds seat on a measured hub. A stock cutter here
            # would destroy the lip. Reject a conflict at verification instead.
            if key in ('Frame_07_Rim','Frame_08_Rim'):
                continue
            u=prepared[src].transform(rel[:3])
            if not forced and b.min_gap(u,.0017)>.00128:
                continue
            for travel in forced or [sweep(src,key)]:
                # C03. The two sprung studs travel only in their round bores
                # after the L hooks roll into place. Keep the fingers out
                # of the broad roll cutter or it will remove the undercut.
                stud=src in ('Cockpit_02_C','Cockpit_02_D') and key.startswith('Cockpit_22_')
                duct=src in ('Cockpit_07','Cockpit_08') and key in ('Cockpit_15','Cockpit_16')
                # Only the vane shares the revised link key. The stock
                # flight yoke and intake retain their original hex guides.
                heel=(src,key) in (('Cockpit_29','Cockpit_27'),('Cockpit_30','Cockpit_28'))
                if heel and src in redrawn:
                    new_tools[len(cutters)]=cutter(redrawn[src],travel).transform(rel[:3])
                tool=src,travel,stud,duct
                if tool not in tools:
                    shape=prepared[src]
                    if src in ('Frame_16_L','Armor_08_L','Armor_34','Armor_31','Armor_32','Armor_33'):
                        # Dedicated grooves receive the locking beads. Turn
                        # just the bead off the tool used for the broad sweep.
                        from retainers import PINS,stock,ring
                        for p in PINS.values():
                            if p.master==src:
                                lo,hi=p.ramp_start-.001,p.shoulder-.001
                                tool_ring=ring(lo,hi,p.radius+p.lip+.001)-ring(lo-.001,hi+.001,p.radius+.00004)
                                shape-=stock(tool_ring.transform(p.frame[:3]))
                                if src=='Frame_16_L':
                                    # A horizontal stroke sweeps a canted axle.
                                    # Never leave a web in its moving slot.
                                    stem=ring(.013,p.end-.014,p.radius)
                                    shape+=stock(stem.transform(p.frame[:3]))
                    if duct:
                        # C09. The sleeve is machined first. Keep the full
                        # bead in the moving intake, not just the insertion OD.
                        from retainers import PINS,stock,ring
                        plug=PINS['duct_'+('L' if key=='Cockpit_16' else 'R')]
                        pilot=ring(.003,plug.end+.018,plug.radius+plug.lip+.003)
                        shape-=stock(pilot.transform(plug.frame[:3]))
                    if stud:
                        from retainers import PINS,stock,ring
                        plug=PINS['hook_'+('L' if src.endswith('_D') else 'R')]
                        shape-=stock(ring(.001,plug.end+.01,plug.radius+.009).transform(plug.frame[:3]))
                    if (src,key)==('Cockpit_02_E','Cockpit_18'):
                        from retainers import squeezed, CATCHES
                        shape=squeezed(shape,next(j for j in CATCHES if j.pin=='canopy_lock'))
                    if (src,key)==('Armor_11_Ram','Armor_01_Frame'):
                        # Only the squeezed head post traverses the guide.
                        # Sweeping its full lip would erase the retaining step.
                        from retainers import squeezed, CATCHES
                        shape=squeezed(shape,next(j for j in CATCHES if j.step=='A17'))
                    tools[tool]=cutter(shape,travel)
                cutters.append(tools[tool].transform(rel[:3]))
                samples.append(code(src))
        if cutters:
            b=Manifold.batch_boolean([b,*cutters],OpType.Subtract)
        b,chip,void=main_shell(key,b,'mates')
        v,f,t,pivot,ch2,vo2,filled=finish(key,b)
        prepared[key]=solid(v,f)
        # Cutter geometry for subsequent parts stays fixed. Use the same
        # physical cutters for each revised drawing and its original.
        if drawings and key in drawings:
            body=drawings[key]
            for index,tool in new_tools.items():
                cutters[index]=tool
            begin=body.volume()
            fitted=Manifold.batch_boolean([body,*cutters],OpType.Subtract) if cutters else body
            b,chip,void=main_shell(key,fitted,'mates')
            v,f,t,pivot,ch2,vo2,filled=finish(key,b)
            redrawn[key]=solid(v,f)
            if key==pilot_fit.SEAT and pilot_fit.PILOT in drawings:
                pilot_fit.fit_occupant(drawings[pilot_fit.PILOT],redrawn[key],cutters,
                                       dest,records,samples)
        loss=100*(1-solid(v,f).volume()/begin)
        # Offcuts are a consequence of milling positive stock. A large
        # offcut, a sealed pocket, or a missing structural section needs review.
        if chip+ch2>1. or void+vo2>.001 or loss>36.:
            raise ValueError(f'{key}: inspect removal {loss:.3f}%, '
                             f'offcut {chip+ch2:.4f}%, void {void+vo2:.4f}%')
        records[key]=dict(removed_pct=loss, offcut_pct=chip+ch2, void_pct=void+vo2,
                          filled_pocket_pct=filled, mating_tools=samples)
        # Use the original cylinder as machining stock. The following
        # subdivisions support bending without changing its swept envelope.
        if key=='Armor_31':
            v,f,t=bridge_loops(v,f,t,pivot)
        save(dest/(key+'.npz'),v=v,f=f,t=t,pivot=pivot)
        print(c,len(f),f'{loss:.3f} {chip+ch2:.4f} {void+vo2:.4f}',
              f'{time.time()-start:.2f}s',' '.join(samples),flush=True)


    # Keep the original clearance envelope at the other interfaces.
    # Only the paired crown sockets receive new material inside that envelope.
    from mask_spine import finish_mask
    for key, body in finish_mask(dest).items():
        v,f,t,pivot,chip,void,filled=finish(key,body)
        change=100*(1-solid(v,f).volume()/prepared[key].volume())
        if (chip>1e-6 or void>1e-6 or filled>1e-6 or not -2 < change < 30 or
                len(body.decompose())!=1):
            raise ValueError(f'{key} review mask machining {change}, {chip}, {void}, {filled}')
        rec=records[key]
        rec['mask_relief_pct']=change
        rec['removed_pct']+=change*(1-rec['removed_pct']/100.)
        save(dest/(key+'.npz'),v=v,f=f,t=t,pivot=pivot)
        print(code(key),'mask machining',round(change,3),len(f),'faces',flush=True)

    # Mill the working neck only after the four static fits. This is a final
    # subtractive operation. Enlarging a bore cannot grow another part or
    # accidentally introduce a new key by using that bore as a negative.
    from neck_mill import finish_milling
    poses=layouts(groups)
    for key,part in prepared.items():
        # Cut into the actual revised part while referencing the original
        # gauges for all neighbours during the pitch sweep.
        stock=prepared
        if key in redrawn:
            part=redrawn[key]
            stock={**prepared,key:part}
        arc=finish_milling(key,stock,poses)
        if arc is None:
            continue
        body,ch,vo=main_shell(key,arc,'neck sweep')
        v,f,t,pivot,ch2,vo2,filled=finish(key,body)
        record=records[key]
        more=100*(1.-solid(v,f).volume()/part.volume())
        record['pitch_relief_pct']=more
        record['removed_pct']+=more*(1.-record['removed_pct']/100.)
        record['offcut_pct']+=ch+ch2
        record['void_pct']+=vo+vo2
        record['filled_pocket_pct']+=filled
        if (more<-.001 or more>7. or record['removed_pct']>36. or
                record['offcut_pct']>1. or record['void_pct']>.001):
            raise ValueError(f'{key} review pitch pocket {record}')
        save(dest/(key+'.npz'),v=v,f=f,t=t,pivot=pivot)
        print(code(key),'pitch relief',f'{more:.3f}%',len(f),'faces',flush=True)
    # These matched additions are designed from the final seats. They must
    # never become sweep tools that silently carve their own path into a mate.
    from nape_register import finish_nape
    from cabin_register import finish_register, finish_receiver
    from shoulder_register import finish_shoulder
    from collar_register import finish_collar
    for operation,limits in ((finish_nape,(-7.,.2)), (finish_register,(-2.5,17.)),
                             (finish_receiver,(3.,6.)), (finish_shoulder,(-.8,0.)),
                             (finish_collar,(-2.,2.))):
        for key,body in operation(dest).items():
            path=dest/(key+'.npz')
            with np.load(path) as old:
                original=solid(old['v'],old['f']).volume()
            v,f,t,pivot,chip,void,filled=finish(key,body)
            change=100*(1-solid(v,f).volume()/original)
            # The lower crossbar is added to the lighter carrier only
            # after the obsolete twin posts have been left off the blank.
            lo,hi=(-10.5,-9.) if operation==finish_nape and key=='Armor_01_Frame' else limits
            if operation==finish_shoulder and key=='Armor_07_L':
                # Two .011-deep annular grooves remove more material than
                # the orientation key adds. The disk itself is unaltered.
                lo,hi=.45,.52
            if (max(chip,void,filled)>1e-6 or not lo<change<hi or
                    len(body.decompose())!=1 or len(self_hits(v-pivot,f))):
                raise ValueError((key,operation.__name__,change,chip,void,filled))
            record=records[key]
            record['register_relief_pct']=change
            record['removed_pct']+=change*(1.-record['removed_pct']/100.)
            save(path,v=v,f=f,t=t,pivot=pivot)
            print(code(key),operation.__name__,round(change,4),len(f),'faces',flush=True)
    if raw is not None:
        from appearance import apply_all
        apply_all(dest,raw,records)
        from end_profiles import machine
        machine(dest,records)
        from fitted_forms import machine as retool
        retool(dest,records)
    (dest/'machining.json').write_text(json.dumps(records,indent=2),encoding='utf-8')


def blank(key, path):
    '''Unite every positive shell. Reject floating detail before any machining.'''
    with np.load(path) as ar:
        v,f,paint = ar['v'],ar['f'],ar['paint']
    cache = CACHE/'unions'/(digest(v,f,paint)+'.npz')
    if cache.is_file():
        with np.load(cache) as ar:
            return solid(ar['v'],ar['f'],ar['t'])
    pieces=[]
    for i,(vs,fs,indices) in enumerate(patches(v,f)):
        tags = paint[indices]+1
        a,b,c=vs[fs].transpose(1,0,2)
        if ((np.linalg.norm(np.cross(b-a,c-a),axis=1)<1.e-14).any()
                or len(self_hits(vs,fs))):
            raise ValueError(f'{key} invalid source primitive {i}')
        part=solid(vs,fs,tags)
        if part.volume()<0:
            part=solid(vs,fs[:,::-1],tags)
        if part.volume()<1.e-13 or part.num_tri()!=len(fs):
            raise ValueError(f'{key} degenerate primitive {i}')
        pieces.append(part)
    outer,unattached,cavity=main_shell(key,union(pieces),'stock')
    # Internal trapped air from overlapping positive primitives is filled.
    # A separate positive volume is a modeling error, however small.
    if unattached>1.e-9:
        raise ValueError(f'{key} floating positive volume: {unattached:g}%')
    v,f,t=arrays(outer)
    save(cache,v=v,f=f,t=t)
    return solid(v,f,t)


def compile_solids(folder, dest, exterior=True):
    groups={k:p.stem[6:] for p in sorted(folder.glob('group_*.json'))
            for k in json.loads(p.read_text(encoding='utf-8'))}
    start=time.time()
    blanks={}
    for key in sorted(groups):
        stock=blank(key,folder/(key+'.npz'))
        body,chip,void=main_shell(key,mill(key,stock),'bore')
        if chip>.001 or void>.001:
            raise ValueError(f'{key} bore produced a detached piece or blind void')
        blanks[key]=clean(body)
    print(f'Checked and united {len(groups)} blanks in {time.time()-start:.1f}s',flush=True)
    fixtures=folder/'fixtures'
    drawings={}
    for key in ('Frame_03_A','Frame_07','Frame_08','Frame_19','Frame_20','Armor_01_Frame','Armor_19','Armor_20','Armor_21','Armor_24','Armor_25','Armor_29','Armor_30','Armor_32','Armor_33',
                'Cockpit_02_A','Cockpit_10','Cockpit_14','Cockpit_15','Cockpit_16','Cockpit_23',
                'Cockpit_27','Cockpit_28','Cockpit_29','Cockpit_30'):
        prefix={'Frame_03_A':'Frame_03','Armor_01_Frame':'Armor_01'}.get(key,key)
        gauge=fixtures/(prefix+'_Gauge.npz')
        if not gauge.is_file():
            continue
        drawings[key]=blanks[key]
        body,chip,void=main_shell(key,mill(key,blank(key,gauge)),'fixture')
        if chip>.001 or void>.001:
            raise ValueError(f'{key} invalid gauge')
        blanks[key]=clean(body)
    # H has its own library entry, but shares the seat's neighbour gauges.
    # Always machine it at the seat station, never as a second cutter.
    if pilot_fit.PILOT in groups:
        if pilot_fit.SEAT not in drawings:
            raise ValueError('Missing occupied seat gauge')
        groups.pop(pilot_fit.PILOT)
        drawings[pilot_fit.PILOT]=blanks.pop(pilot_fit.PILOT)
        drawings[pilot_fit.SEAT]=clean(pilot_fit.footwells(drawings[pilot_fit.SEAT]))
    fit(groups,blanks,dest,folder if exterior else None,drawings)
    print(f'Fitted all four layouts in {time.time()-start:.1f}s',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('blanks',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--stock-only',action='store_true',help='make reference solids without the exterior pass')
    args=parser.parse_args()
    compile_solids(args.blanks,args.output,not args.stock_only)
