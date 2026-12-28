# SPDX-License-Identifier: GPL-3.0-or-later
"""Reopen both checked libraries and compare isolated, installed pairs.

python -B scripts/helmet_retest.py --baseline cache/review_v0310/old --write

Reproduce an individual obstruction with every other part mathematically
absent. A failing pair is enough to disprove clearance. Passing pairs are
NOT the full assembly test. For that see Travel.csv and helmet_sweep.py.
A bracket locates a crossing of the numerical reserve, not compliance of
the joint or a manufacturing tolerance. Gap minima are samples only.
"""
import argparse
import csv
import io
import json
from functools import lru_cache
from pathlib import Path

from motion_check import RESERVE, ROOT, read, digest, solid, np, certify
from head_display import operations

OUT=ROOT/'references/data/engineering/revision0310'
PREVIOUS='7152d61c0efecdf6048a47b47f81cfe75fa94ec0d7bd24aa24c79d2c317c3152'


def save(name,rows,write):
    if name.endswith('.json'):
        content=json.dumps(rows,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    else:
        buf=io.StringIO()
        writer=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
        content=buf.getvalue()
    path=OUT/name
    if write:
        path.write_text(content,encoding='utf-8',newline='\n')
    elif path.read_text(encoding='utf-8-sig')!=content:
        raise ValueError('Stale '+str(path))


def snapshot(folder,mode):
    source=folder/'cache/print_audit'
    proof=read(source/'solids.json')[mode]
    scan=read(source/mode/'scan.json')
    library=digest(folder/'assets/Parts.blend')
    if (folder!=ROOT and library!=PREVIOUS or
        library!=read(folder/'manifests/Parts.json')['sha256'] or
        library!=proof['parts_sha256'] or library!=scan['parts_sha256'] or
        proof['scan_sha256']!=digest(source/mode/'scan.json') or
        proof['sha256']!=digest(folder/'checkpoints'/(mode+'.blend')) or
        scan['sha256']!=proof['sha256'] or proof['summary']['volume_overlaps'] or
        proof['summary']['surface_crossings']):
        raise ValueError('Require a checked library for '+mode)
    @lru_cache(None)
    def mesh(key):
        obj=source/mode/(key+'.npz')
        if digest(obj)!=scan['arrays_sha256'][key]:
            raise ValueError('Stale scan for '+key)
        with np.load(obj) as data:
            return solid(data['xyz'],data['triangles']),data['xyz']
    return mesh,scan


def cases(mode):
    # name, mover, obstacle, old and new expected results, test end
    for k in ('Armor_03','Armor_04','Armor_01_C'):
        yield 'crown hinge','Armor_02_B',k,'stop','pass',90.
    yield 'forehead tilt','Armor_02_C','Armor_14','stop','pass',48.
    for side,cheek,inner in (('L','Armor_20','Frame_08'),('R','Armor_19','Frame_07')):
        shell='Armor_01_'+side
        yield 'side swing '+side,shell,'Armor_13','stop','pass',68.
        # Intentional negative control with the side still CLOSED.
        yield 'cheek '+side,cheek,shell,'stop','stop',90.
        if mode=='Combined':
            yield 'cheek '+side,cheek,inner,'stop','pass',90.
    if mode=='Combined':
        # First two show the new working stroke with the lid out of the way.
        # Last row is deliberately run under a closed lid.
        for k in ('Armor_02_A','Armor_02_A_R','Frame_08'):
            yield 'sensor rise','Frame_13',k,'stop','pass',.60
        yield 'sensor rise','Frame_13','Armor_02_B','stop','stop',.60


def fmt(x):
    return format(float(x),'.10g')


def measure(mesh,mode,version,request,scale):
    name,moving,other,old,new,end=request
    keys,op,_=next(item[1:] for item in operations(mode) if item[0]==name)
    if moving not in keys or other in keys:
        raise ValueError(('mismatched pair',name,moving,other))
    expected=old if version=='v0.3.9' else new
    angular=hasattr(op,'center')
    a,xyz=mesh(moving)
    b=mesh(other)[0]
    def gap(q,cap=.6):
        return op(a,q).min_gap(b,cap)
    zero=gap(0.)
    if zero<=RESERVE or not (a^b).is_empty():
        raise ValueError(('closed pair',name,moving,other,zero))

    # Sample densely where the old crest caught the tiny return. The
    # interval proof still checks between samples up to the clear endpoint.
    values=sorted(set(np.arange(0.,end,.5 if angular else .005))|{end}|
                  set(np.arange(.01,1.,.01) if angular else np.arange(.0005,.01,.0005)))
    low=0.
    minimum,pos=zero,0.
    for i,q in enumerate(values):
        d=gap(q,minimum+.000001)
        if d<=RESERVE:
            break
        if d<minimum:
            minimum,pos=d,q
        low=q
    else:
        q=None
    status='pass' if q is None else 'stop'
    if expected!=status:
        raise ValueError((mode,version,name,moving,other,status,low,q,minimum))
    lo=hi=None
    clear=end
    if q is not None:
        lo,hi=low,q
        for _ in range(17):
            mid=(lo+hi)*.5
            if gap(mid,.002)>RESERVE:
                lo=mid
            else:
                hi=mid
        if not gap(lo,.002)>RESERVE>=gap(hi,.002):
            raise ValueError(('inconsistent threshold',lo,hi))
        clear=max(0.,lo-(.001 if angular else .0001))
    count=certify(moving,a,xyz,{other:b},op,0.,clear)
    print(mode,version,name,other,status,fmt(clear),fmt(minimum),count['intervals'],flush=True)
    return dict(mode=mode,version=version,path=name,moving=moving,fixed_at_rest=other,
                unit='deg' if angular else 'BU',end=fmt(end),result=status,
                rest_BU=fmt(zero),reserve_BU=RESERVE,certified_to=fmt(clear),
                intervals=count['intervals'],queries=count['queries'],
                bracket_low=fmt(lo) if lo is not None else '',
                bracket_high=fmt(hi) if hi is not None else '',
                min_sample_BU=fmt(minimum) if q is None else '',
                min_sample_mm=fmt(minimum*scale) if q is None else '',
                at_sample=fmt(pos) if q is None else '',samples=i+1)


def probe(key,a,op,others,values,scale):
    """Locate a witness, then bound the entire prefix up to the bracket."""
    from assembly_review import Slide
    from motion_check import gap_box
    box=a.bounding_box()
    v=a.to_mesh64().vert_properties[:,:3].copy()
    speed=op.speed(v)
    active={k:b for k,b in others.items()
            if gap_box(box,b.bounding_box())<=speed*values[-1]+.001}
    def distances(x):
        q=op(a,x)
        return [(q.min_gap(b,.001),k) for k,b in active.items()
                if gap_box(q.bounding_box(),b.bounding_box())<.001]
    low=0.
    for value in values:
        hits=sorted(k for d,k in distances(value) if d<=RESERVE)
        if hits:
            break
        low=value
    else:
        hits=[]
    if hits:
        high=value
        for _ in range(16):
            mid=(low+high)/2
            if any(d<=RESERVE for d,k in distances(mid)):
                high=mid
            else:
                low=mid
        nearest=sorted(k for d,k in distances(high) if d<=RESERVE)
        if not nearest or any(d<=RESERVE for d,k in distances(low)):
            raise ValueError(('inconsistent gap',key,low,high))
        # The reserve may be crossed before a positive-volume intersection.
        b=others[nearest[0]]
        depth=max(.0005 if isinstance(op,Slide) else .015,high*.05)
        witness=high+depth
        volume=(op(a,witness)^b).volume()*scale**3
        if volume<=0:
            raise ValueError(('no volume witness',key,nearest,volume))
        result=dict(low=low,high=high,obstacle=nearest,probe=witness,overlap_mm3=volume)
        clear=low-(.00005 if isinstance(op,Slide) else .0005)
    else:
        result=dict(clear=True)
        clear=values[-1]
    if clear<=0:
        raise ValueError(('no clear prefix',key,clear))
    proof=certify(key,a,v,others,op,0.,clear)
    result.update(certified_to=clear,intervals=proof['intervals'],queries=proof['queries'])
    return result


def rows(baseline):
    for mode in ('Armor','Combined'):
        for version,folder in (('v0.3.9',baseline),('v0.3.10',ROOT)):
            mesh,doc=snapshot(folder,mode)
            for request in cases(mode):
                yield measure(mesh,mode,version,request,doc['mm_per_bu'])
            mesh.cache_clear()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    save('PairTests.csv',list(rows(args.baseline)),args.write)
