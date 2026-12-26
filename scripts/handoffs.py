"""Check the junctions between the measured motions and workbench setups.

Parts can be put aside, and a loose rigid group can be carried to the next
fixture. Neither operation may break an existing close fit out of view.
All displacements *within* a shot are checked separately by guide_check.
A bench transfer is a change of setup, not a certified trajectory in space.
"""
import argparse
from functools import lru_cache
import hashlib
from itertools import combinations
import json

from guide_check import EYE, fixtures, law, transform, unpack
from assembly_review import OUT, ROOT, write_table
from installation import fingerprint
from motion_check import CACHE, checked_scan, gap_box
from solid_check import PROXIMITY
from solid_mesh import np, solid

EPS = 2.e-8


def snapshot(shot, endpoint):
    poses=fixtures(shot)
    for r in shot['runs']:
        delta=transform(law(r),r[endpoint])
        for k in r['moving']:
            poses[k]=delta @ poses.get(k,EYE)
    return {k:poses.get(k,EYE) for k in shot['shown']}


def boundary(members,edges):
    return [(a,b) for a,b in sorted(edges) if (a in members)!=(b in members)]


def components(keys,edges):
    todo=set(keys)
    groups=[]
    while todo:
        group={min(todo)}
        while True:
            more={j for a,b in edges if a in group or b in group for j in (a,b) if j in todo}
            if more<=group:
                break
            group.update(more)
        todo-=group
        groups.append(' '.join(sorted(group)))
    return groups


def relocation(earlier,current,edges):
    """One six-DOF rigid transform, no hidden disjoint changes of pose."""
    moved=sorted(k for k in current if k in earlier and
                 np.linalg.norm(current[k]-earlier[k])>EPS)
    broken=boundary(moved,edges)
    if broken:
        raise ValueError(('still connected at departure',broken))
    if not moved:
        return None
    rel=[current[k] @ np.linalg.inv(earlier[k]) for k in moved]
    delta=rel[0]
    rot=delta[:3,:3]
    drift=max(float(np.linalg.norm(p-delta)) for p in rel)
    if (not np.all(np.isfinite(rel)) or np.linalg.norm(rot.T@rot-np.eye(3))>EPS
            or abs(np.linalg.det(rot)-1)>EPS or drift>EPS):
        raise ValueError(('change within a carried assembly',moved,drift))
    return moved,delta,drift


class Workbench:
    def __init__(self,mode,contacts):
        self.mode=mode
        self.last={}
        self.source={}
        self.edges=set()
        self.contacts=contacts
        self.pairs=set()
        self.rows=[]

    def observe(self,poses,mark):
        hidden=boundary(poses,self.edges)
        if hidden:
            raise ValueError((mark,'attached neighbour out of view',hidden))
        changed={k for k in poses if k not in self.last or
                 np.linalg.norm(poses[k]-self.last[k])>EPS}
        inverse={}
        for a,b in combinations(sorted(poses),2):
            pair=(a,b)
            if pair in self.pairs and a not in changed and b not in changed:
                continue
            self.pairs.add(pair)
            if a not in inverse:
                inverse[a]=np.linalg.inv(poses[a])
            relative=tuple((inverse[a]@poses[b])[:3].round(10).ravel())
            if self.contacts(a,b,relative):
                self.edges.add(pair)
            else:
                self.edges.discard(pair)
        # Invalidate dormant pairs if either end was moved on another bench.
        # A relationship outside the present fixture is not a new contact.
        self.pairs={pair for pair in self.pairs if not (
            any(k in changed for k in pair) and not all(k in poses for k in pair))}
        self.last.update(poses)
        self.source.update({k:mark for k in poses})

    def check(self,step,shot,start,end):
        mark=step+'.'+str(shot or 'end')
        try:
            change=relocation(self.last,start,self.edges)
        except ValueError as exc:
            raise ValueError((mark,str(exc))) from exc
        if change:
            moved,delta,error=change
            before={pair for pair in self.edges if pair[0] in moved}
            previous=' '.join(sorted({self.source[k] for k in moved}))
        self.observe(start,mark)
        if change:
            crossing=boundary(moved,self.edges)
            after={pair for pair in self.edges if pair[0] in moved}
            if crossing or before!=after:
                raise ValueError((mark,'fit changes during transfer',crossing,sorted(before^after)))
            groups=components(moved,before)
            self.rows.append(dict(mode=self.mode,step=step,shot=shot,from_views=previous,
                 moved=len(moved),groups=len(groups),parts=' | '.join(groups),
                 retained_pairs=len(before),crossing=len(crossing),limit_BU=PROXIMITY,
                 transform=' '.join(format(x,'.12g') for x in delta[:3].ravel()),
                 rigid_error=format(error,'.7g')))
        self.observe(end,mark)


def review(mode,chapter):
    scan=checked_scan(mode)
    @lru_cache(None)
    def body(k):
        sub='Cockpit' if k=='Cockpit_02_E' else mode
        with np.load(CACHE/sub/(k+'.npz')) as data:
            return solid(data['xyz'],data['triangles'])

    @lru_cache(None)
    def contacts(a,b,relative):
        first=body(a)
        second=body(b).transform(np.reshape(relative,(3,4)))
        if gap_box(first.bounding_box(),second.bounding_box())>PROXIMITY:
            return False
        return first.min_gap(second,PROXIMITY*1.01)<=PROXIMITY

    bench=Workbench(mode,contacts)
    try:
        for s in chapter['steps']:
            for i,a in enumerate(s['actions'],1):
                bench.check(s['id'],i,snapshot(a,'start'),snapshot(a,'stop'))
            final={k:unpack(s['pose'][k]) if k in s['pose'] else EYE for k in s['done']}
            bench.check(s['id'],0,final,final)
        installed={p['id'] for p in scan['parts'] if p['installed']}
        if set(final)!=installed or any(np.linalg.norm(p-EYE)>EPS for p in final.values()):
            raise ValueError(mode+' does not finish at the checked assembly')
        audit=json.loads((CACHE/'solids.json').read_text(encoding='utf-8-sig'))[mode]
        expected={tuple(sorted((a,b))) for a,b,gap in audit['contacts']}
        if bench.edges!=expected:
            raise ValueError((mode,'contact graph differs at rest',sorted(bench.edges^expected)))
        print(mode,len(bench.rows),'rigid transfers,',len(bench.edges),'final close pairs',flush=True)
        return bench.rows
    finally:
        contacts.cache_clear()
        body.cache_clear()


def run(draft=False):
    path=ROOT/'cache/Guide.json' if draft else OUT/'Guide.json'
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    data=json.loads(raw)
    if not draft and data['inputs']!=fingerprint():
        raise ValueError('Regenerate Guide.json')
    rows=[r for mode,chapter in data['modes'].items() for r in review(mode,chapter)]
    digest=hashlib.sha256(raw).hexdigest()
    for row in rows:
        row['guide_sha256']=digest
    if not draft:
        write_table('Transfers.csv',rows)
    print(len(rows),'workbench transfers,',sum(r['moved'] for r in rows),'part placements')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--draft',action='store_true')
    run(ap.parse_args().draft)
