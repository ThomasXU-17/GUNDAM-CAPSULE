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
from placements import armor, canonical, installed, layouts
from seats import mill, RELIEF

# Earlier features cut receiving features later in the order. Repeated
# components use one tool path reconciled over *all* of their placements.
ORDER = """
A06_L A06_R A07_L A09 A10 F16_L F17_Front_L
C09 C02_F C13_L C24_L C17_Door_L C17_Door_R
A08_L A11_Ram A24 A25 A05 A11
F01_L F18_L F19 F20 F21_L F21_Foot_L F03_Link_L F03_Link_R
F15 F06 F03_Neck F03_A F03_B F03_C
A12 F10 F11 F09 A15 A16 A14 A21 A26 A02_A A02_A_R A02_C A17 A18 A19 A20
A13 A22 A02_B A03 A04 A01_C A01_D A01_Frame A01_L A01_R
F12 F13 F14 F04 F05 F02 F07 F08
C02_E C02_B C02_A C14 C23 C02_C C02_D C07 C08 C17
A34 A28 A23 A31 A27 A32 A33 A29 A30
C03 C04 C11 C12 C05 C06 C18 C29 C30 C27 C28 C25 C26 C22_L C22_R
C20 C21 C15 C16 C10 C19 C01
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


def contacts(groups, blanks, clearance=.002):
    pose=layouts(groups)
    order={key_of(c): i for i,c in enumerate(ORDER)}
    if set(groups)!=set(order):
        raise RuntimeError('Tool order differs from parts '+str(set(groups)^set(order)))
    mates=defaultdict(dict)
    for mode,out in pose.items():
        keys=sorted((i for i in out if installed(i,mode)), key=lambda k:(order[canonical(k)],k))
        bounds={i: blanks[canonical(i)].transform(out[i][:3]).bounding_box() for i in keys}
        for i,j in combinations(keys,2):
            a,b=bounds[i],bounds[j]
            if any(a[k+3]+clearance < b[k] or b[k+3]+clearance < a[k] for k in range(3)):
                continue
            source,target=canonical(i),canonical(j)
            if target==source:
                continue
            rel=np.linalg.inv(out[j]) @ out[i]
            rel[np.abs(rel)<1e-12]=0.
            mates[target][(source,tuple(rel.ravel().round(8)))]=rel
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
    if source in {'Armor_24','Armor_25'} and target=='Cockpit_02_A':
        # The whole centre tray slides along world -Y on an assembled torso.
        # Mill the path of the two angled braces in their own coordinates.
        r=armor(source,'Support','Combined')[:3,:3]
        return tuple(r.T @ (0.,.62,0.))
    if source=='Cockpit_02_E' and target=='Cockpit_18':
        # A rising arc at the leading seal travels both up and forward.
        # Bound its first five degrees by a triangular sweep, not just the
        # two extreme poses of the canopy.
        return ((0.,-.104,.184),(0.,0.,.21))
    if source=='Armor_11_Ram' and target=='Armor_01_Frame':
        return (0.,0.,-.46)  # A17, lift helmet vertically from the pedestal
    inner={'Frame_09','Frame_10','Frame_11'}
    if source=='Armor_12' and target=='Armor_13':
        return (0.,0.,.52)  # A09: push the fork into the open top slot
    if source=='Armor_17' and target=='Armor_22':
        return (0.,.79,0.)  # A05: slide the bridge above the visor
    if target in {'Armor_01_L','Armor_01_R'} and source in {
            'Armor_01_C','Armor_01_D','Armor_17','Armor_19','Armor_20','Armor_22'}:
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


def fit(groups,blanks,dest):
    mates=contacts(groups,blanks)
    prepared={}
    records={}
    tools={}
    dest.mkdir(parents=True,exist_ok=True)
    for c in ORDER:
        start=time.time()
        key=key_of(c)
        b=blanks[key]
        begin=b.volume()
        samples=[]
        cutters=[]
        for (src,_),rel in mates[key].items():
            u=prepared[src].transform(rel[:3])
            if b.min_gap(u,.0017)>.00128:
                continue
            travel=sweep(src,key)
            tool=src,travel
            if tool not in tools:
                tools[tool]=cutter(prepared[src],travel)
            cutters.append(tools[tool].transform(rel[:3]))
            samples.append(code(src))
        if cutters:
            b=Manifold.batch_boolean([b,*cutters],OpType.Subtract)
        b,chip,void=main_shell(key,b,'mates')
        v,f,t,pivot,ch2,vo2,filled=finish(key,b)
        prepared[key]=solid(v,f)
        loss=100*(1-prepared[key].volume()/begin)
        # Offcuts are a consequence of milling positive stock. A large
        # offcut, a sealed pocket, or a missing structural section needs review.
        if chip+ch2>1. or void+vo2>.001 or loss>36.:
            raise ValueError(f'{key}: inspect removal {loss:.3f}%, '
                             f'offcut {chip+ch2:.4f}%, void {void+vo2:.4f}%')
        records[key]=dict(removed_pct=loss, offcut_pct=chip+ch2, void_pct=void+vo2,
                          filled_pocket_pct=filled, mating_tools=samples)
        save(dest/(key+'.npz'),v=v,f=f,t=t,pivot=pivot)
        print(c,len(f),f'{100*(1-prepared[key].volume()/begin):.3f} {chip+ch2:.4f} {void+vo2:.4f}',
              f'{time.time()-start:.2f}s',' '.join(samples),flush=True)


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


def compile_solids(folder, dest):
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
    fit(groups,blanks,dest)
    print(f'Fitted all four layouts in {time.time()-start:.1f}s',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('blanks',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    compile_solids(args.blanks,args.output)
