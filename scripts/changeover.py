"""Change one physical kit between three displays and one combined bust.

Reuse checked shots. At each bench hand-off an already seated joint must
survive, and a newly placed group must be free. Compare the actual vertices
of the portable groups in the two booklets after one rigid registration.
"""
import argparse
from functools import lru_cache
import hashlib
import json
from handoffs import Workbench, components, snapshot, PROXIMITY, EPS, EYE
from installation import fingerprint, ROOT, OUT
from assembly_review import write_table
from motion_check import checked_scan, CACHE, gap_box
from placements import layouts
from solid_mesh import solid, np

# Numbers are one-based indices in the *original* forward action list.
# The two negative C06 numbers unfold the doors on the loose plate before
# it enters the fuselage. They run last, forwards, when going to Combined.
DOORS={'Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R'}
KEEP={
    'A01':[6,7,8,9], 'M24':[6,7,10,11,12],        # mast on the left half
    'A02':[4,5,6], 'M25':[4,5,12,13],         # retain open rear carrier
    'A03':[3,4,5,6], 'M26':[3,4,5,6,7],           # cheeks on their yoke
    'A04':[2,3,4,5], 'M27':[2,3,4,5],           # both eye foils stay on
    'A06':[5,10],                               # no service cycles
    'A08':[], 'A09':[3], 'M34':[],              # outer antenna
    'A10':[2,3], 'M02':[2,3],                   # folded red stand
    'A13':[2],                                  # grille with front lip
    'A15':[4], 'A16':[1,2,3,4,5], 'M20':[4],       # liners and rear rail
    'F07':[], 'M28':[],                         # inner antenna
    'C01':[], 'C02':[5,6], 'M07':[8,11],         # sight out, keep console
    'C04':[2,4], 'M10':[2,4],                   # paired lattices
    'C06':[-7,-6,5,6,7],
    'M13':[1,2,8,9,10],
    'C11':[],                                   # leave both wheels on the axle
}


def plan(book):
    result={}
    for step in book['steps']:
        key=step['id']
        shots=step['actions']
        default=[i for i,a in enumerate(shots,1) if not a.get('demo')]
        choices=KEEP.get(key,default)
        if choices:
            if any(i==0 or abs(i)>len(shots) or (i<0 and key!='C06') for i in choices):
                raise ValueError(('Invalid changeover shot',key))
            result[key]=choices
    return result


def moves(book,rows):
    for step in book['steps']:
        key=step['id']
        for index in rows.get(key,[]):
            a=step['actions'][abs(index)-1]
            start,end=snapshot(a,'start'),snapshot(a,'stop')
            label=key+'.'+str(index)
            if index<0:
                # The same hinge movement in free air. Only remove obstacles,
                # never add new geometry, change an angle or alter a pivot.
                if (not DOORS<=start.keys() or a.get('locks') or
                        any(not set(r['moving'])<=DOORS for r in a['runs'])):
                    raise ValueError(label+' door hinge is no longer independent')
                start,end=({k:source[k] for k in DOORS} for source in (end,start))
                label=key+'.door.'+str(-index)
            yield label,start,end


def registered(a,b):
    """Relative pose must not change when a connection stays assembled."""
    return np.linalg.inv(a)@b


def begin(bench,start,marker):
    old=bench.edges.copy()
    last=bench.last.copy()
    seen=set(last)
    bench.observe(start,marker)
    new={p for p in bench.edges if not set(p)&seen}
    if bench.edges-new!=old:
        raise ValueError((marker,'a fit changed out of view',sorted(old^(bench.edges-new))))
    for a,b in old:
        if a not in start and b not in start:
            continue
        delta=registered(start[a],start[b])-registered(last[a],last[b])
        if np.linalg.norm(delta)>EPS:
            raise ValueError((marker,'unseen joint motion',a,b))
    return new


def inspect(mode,book,rows,home):
    scan=checked_scan(mode)

    @lru_cache(None)
    def part(k):
        sub='Cockpit' if k=='Cockpit_02_E' else mode
        with np.load(CACHE/sub/(k+'.npz')) as z:
            return solid(z['xyz'],z['triangles'])

    @lru_cache(None)
    def close(a,b,relative):
        first=part(a)
        other=part(b).transform(np.reshape(relative,(3,4)))
        if gap_box(first.bounding_box(),other.bounding_box())>PROXIMITY:
            return False
        return first.min_gap(other,PROXIMITY*1.01)<=PROXIMITY

    bench=Workbench(mode,close)
    origins={}
    edges=set()
    try:
        for label,start,end in moves(book,rows):
            edges.update(begin(bench,start,label))
            for k in start:
                if k not in origins:
                    origins[k]=(mode,label,start[k],start[k]@home[k])
            bench.observe(end,label)
        installed={p['id'] for p in scan['parts'] if p['installed']}
        if set(end)!=installed or any(np.linalg.norm(p-EYE)>EPS for p in end.values()):
            raise ValueError(mode+' changeover does not reach the installed pose')
        audit=json.loads((CACHE/'solids.json').read_text(encoding='utf-8-sig'))[mode]
        expected={tuple(sorted((a,b))) for a,b,gap in audit['contacts']}
        if bench.edges!=expected:
            raise ValueError((mode,'wrong contacts',sorted(bench.edges^expected)))
        print(mode,len(origins),'in hand',len(edges),'initial contacts',len(expected),'installed',flush=True)
        return origins,edges
    finally:
        close.cache_clear()
        part.cache_clear()


def actual(info,k):
    mode,_,motion,_=info
    sub='Cockpit' if k=='Cockpit_02_E' else mode
    with np.load(CACHE/sub/(k+'.npz')) as z:
        return z['xyz']@motion[:3,:3].T+motion[:3,3]


def match(origins,edges):
    a={k:v for mode,items in origins.items() if mode!='Combined' for k,v in items.items()}
    b=origins['Combined']
    e=set().union(*(g for mode,g in edges.items() if mode!='Combined'))
    other=edges['Combined']
    if set(b)-set(a)!={'Cockpit_02_F'} or len(a)!=125 or len(b)!=115:
        raise ValueError(('Spare and temporary parts differ',set(b)-set(a)))
    parked=sorted(set(a)-set(b))
    if len(parked)!=11 or {p for p in e if not set(p)&set(parked)}!=other:
        raise ValueError(('Unexpected handoff',parked,sorted(e^other)))
    if any(bool(i in parked)!=bool(j in parked) for i,j in e):
        raise ValueError('An unused piece is still attached')
    result=[]
    for k in sorted(components(set(a)&set(b),other)):
        ids=k.split()
        marks=[{book[v][1] for v in ids} for book in (a,b)]
        if any(len(names)!=1 for names in marks):
            raise ValueError(('Unsynchronised group',k,marks))
        changes=[b[v][3]@np.linalg.inv(a[v][3]) for v in ids]
        t=changes[0]
        error=max(float(np.linalg.norm(m-t)) for m in changes)
        if error>EPS or not np.allclose(t[:3,:3].T@t[:3,:3],np.eye(3),rtol=0,atol=EPS) or np.linalg.det(t[:3,:3])<.9999999:
            raise ValueError(('Non-rigid group',k,error))
        deviations=[]
        for v in ids:
            delta=actual(a[v],v)@t[:3,:3].T+t[:3,3]-actual(b[v],v)
            deviations.append(float(np.linalg.norm(delta,axis=1).max()))
        if max(deviations)>1.e-5:
            raise ValueError(('Different parts at transfer',k,max(deviations)))
        result.append(dict(standalone=next(iter(marks[0])),combined=next(iter(marks[1])),
                       count=len(ids),parts=k,rigid_error=format(error,'.7g'),
                       max_vertex_error_BU=format(max(deviations),'.7g'),
                       transform=' '.join(format(x,'.12g') for x in t[:3].ravel())))
    return result,parked

def digest(path):
    return hashlib.sha256((ROOT/path).read_bytes().replace(b'\r\n',b'\n')).hexdigest()


def run(draft=False):
    path='cache/Guide.json' if draft else 'references/data/engineering/assembly/Guide.json'
    guide=json.loads((ROOT/path).read_text(encoding='utf-8'))
    if not draft and guide['inputs']!=fingerprint():
        raise ValueError('Recompile Guide.json')
    lib=json.loads((ROOT/'manifests/Parts.json').read_text(encoding='utf-8'))
    home=layouts({k:p['group'] for k,p in lib['meshes'].items()})
    home['Combined']['Cockpit_02_E']=home['Cockpit']['Cockpit_02_E']
    pages={}
    origins={}
    edges={}
    for mode,book in guide['modes'].items():
        pages[mode]=plan(book)
        origins[mode],edges[mode]=inspect(mode,book,pages[mode],home[mode])
    rows,parked=match(origins,edges)
    groups=[dict(standalone=r['standalone'],combined=r['combined'],keys=r['parts'].split())
            for r in rows if r['count']>1]
    notes=json.loads((ROOT/'configs/guide_notes.json').read_text(encoding='utf-8'))
    if set(notes['groups'])!={g['keys'][0] for g in groups}:
        raise ValueError('Check changeover labels against the retained groups')
    summary=dict(draft=draft,modes=pages,groups=groups,parked=parked)
    files=[path,'manifests/assets.json','configs/guide_notes.json','scripts/changeover.py','scripts/handoffs.py']
    if not draft:
        write_table('Changeover.csv',rows)
        files.append('references/data/engineering/assembly/Changeover.csv')
    summary['inputs']={k:digest(k) for k in files}
    target=ROOT/'cache' if draft else OUT
    (target/'Changeover.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(len(rows),'handoffs,',len(groups),'portable assemblies,',len(parked),'held aside')
    print(sum(map(len,pages.values())),'pages,',sum(len(v) for p in pages.values() for v in p.values()),'operations')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--draft',action='store_true')
    run(parser.parse_args().draft)
