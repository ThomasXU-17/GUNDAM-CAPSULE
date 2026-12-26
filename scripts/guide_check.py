"""Check the serialized guide against the Blender checkpoint meshes.

Travel.csv establishes limits for individual path laws. This additional replay
tests what the user actually sees, including fixtures carried across shots,
the two temporary parts and the coupled motions. Use the full-resolution scans,
not the quantized web meshes. This is sampled validation, not a process fit.
"""
import argparse
import hashlib
import json
from functools import lru_cache
from itertools import combinations
from collections import Counter

from installation import OUT, ROOT, EYE, compile_guide, read_table, transform
from assembly_review import Joint, Slide, assemble, routes, write_table, releases
from actuators import BraceTravel
from guide_ranges import cover
from snap_motion import ratio
from motion_check import CACHE, checked_scan, gap_box, RESERVE
from retainers import squeezed
from solid_mesh import solid, np

KIT = dict(A='Armor', F='Frame', C='Cockpit', M='Combined')


def unpack(values):
    m=EYE.copy()
    m[:3,:]=np.reshape(values,(3,4))
    return m


def law(run):
    if 'center' not in run:
        return Slide(tuple(run['axis']))
    op=Joint(tuple(run['center']),tuple(run['axis']))
    if 'span' in run:
        return BraceTravel(op,run['span'],run['drop'],run['mobile'])
    return op


def fixtures(action):
    return {k:unpack(values) for k,values in action['pose'].items()}


def check_mode(mode,chapter,paths,frames):
    # For any given sample only a few components move. Cache static meshes
    # within this mode and skip pairs already tested at the same relative pose.
    @lru_cache(None)
    def mesh(part):
        kit='Cockpit' if part=='Cockpit_02_E' else mode
        with np.load(CACHE/kit/(part+'.npz')) as data:
            return solid(data['xyz'],data['triangles'])

    @lru_cache(360)
    def body(part,locks,matrix,preload):
        item=mesh(part)
        for catch in locks:
            item=squeezed(item,catch,preload)
        return item.transform(unpack(matrix)[:3]) if matrix else item

    def key(part,pose,locks=(),preload=1.):
        return (part,locks,tuple(pose[:3].round(10).ravel()) if pose is not EYE else (),
                preload if locks else 0.)

    unchanged=set()
    def inspect(objects,changing,counters,sample):
        for a,b in combinations(sorted(objects),2):
            i,j=objects[a],objects[b]
            # Already checked in solid_check; this exception never applies
            # to the reserved sight or an off-kit temporary canopy.
            if (not any(i[1:]+j[1:]) and
                    (mode!='Combined' or 'Cockpit_02_E' not in (a,b)) and
                    (mode!='Cockpit' or 'Cockpit_02_F' not in (a,b))):
                continue
            if not changing.intersection((a,b)):
                if (i,j) in unchanged:
                    continue
                unchanged.add((i,j))
            obj,target=body(*i),body(*j)
            counters['pairs']+=1
            x,y=obj.bounding_box(),target.bounding_box()
            if gap_box(x,y)>RESERVE:
                continue
            counters['near']+=1
            gap=obj.min_gap(target,4*RESERVE)
            contained=(all(x[d]>=y[d] and x[d+3]<=y[d+3] for d in range(3)) or
                       all(y[d]>=x[d] and y[d+3]<=x[d+3] for d in range(3)))
            if gap<=RESERVE or contained:
                overlap=(obj^target).volume()
                if gap<=RESERVE or overlap>1.e-11:
                    raise ValueError((mode,step['id'],index,sample,a,b,gap,overlap))

    for step in chapter['steps']:
        for index,action in enumerate(step['actions'],1):
            fixt=fixtures(action)
            ops=[]
            entries=[]
            springs={}
            moving=set()
            for run in action['runs']:
                path=paths[KIT[run['source'][0]],run['path']]
                if not set(run['moving'])<=path[3]:
                    raise ValueError('Unexpected operation '+run['path'])
                moving.update(run['moving'])
                entries.append(path)
                ops.append((run,law(run)))
                for catch in releases(path[-1]):
                    if action.get('free'):
                        if (step['id']!='M16' or catch.female!='Cockpit_01' or
                                catch.female in action['shown'] or catch.male not in action['shown']):
                            raise ValueError('Unexpected catch on a free linkage')
                        continue
                    springs.setdefault(catch.male,[]).append(catch)
            if bool(springs)!=bool(action.get('locks')):
                raise ValueError('Catch state differs from serialized action')
            if any((r['start']==0.,r['stop']==0.) != (ops[0][0]['start']==0.,ops[0][0]['stop']==0.)
                   for r,op in ops):
                raise ValueError('Mismatched end stops')
            counters=Counter()
            for f in range(frames):
                # Both directions cover the same interval. At the home stop
                # the catches are in the undeformed, engaged configuration.
                poses=dict(fixt)
                t=f/(frames-1)
                for run,op in ops:
                    amount=run['start']*(1.-t)+run['stop']*t
                    mat=transform(op,amount)
                    for k in run['moving']:
                        poses[k]=mat@fixt.get(k,EYE)
                preload=ratio(action['cycle'],amount) if springs else 0.
                items={k:key(k,poses.get(k,EYE),tuple(springs.get(k,())) if preload else (),preload)
                       for k in action['shown']}
                inspect(items,moving,counters,f)
            def held(k):
                return body(*key(k,fixt.get(k,EYE),tuple(springs.get(k,()))))
            coverage = cover(step['id']+' #'+str(index),mode,action,entries,ops,
                             fixt,springs,mesh,held)
            # A non-symmetric position for checking the independent Three.js
            # implementation, including signed axes and coupled struts.
            probe=[]
            for run,op in ops:
                m=transform(op,.63*run['start']+.37*run['stop'])
                probe.extend(format(x,'.11g') for x in m[:3].ravel())
            yield dict(mode=mode,step=step['id'],shot=index,
                       paths=' | '.join(r['path'] for r in action['runs']),
                       visible=len(action['shown']),moving=len(moving),
                       poses=frames,compared=counters['pairs'],near=counters['near'],
                       **coverage,probe_37=' '.join(probe),unresolved=0)
        # Check the on-screen step result including deliberately parked members.
        index=0
        end=fixtures(step)
        inspect({k:key(k,end.get(k,EYE)) for k in step['done']},set(),Counter(),0)
        print(mode,step['id'],len(step['actions']),'actions clear',flush=True)
    body.cache_clear()
    mesh.cache_clear()


def run(draft=False,frames=11):
    path=ROOT/'cache/Guide.json' if draft else OUT/'Guide.json'
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    digest=hashlib.sha256(raw).hexdigest()
    data=json.loads(raw)
    if data!=json.loads(json.dumps(compile_guide(draft))):
        raise ValueError('Run scripts/installation.py first')
    paths={}
    steps=read_table('Steps')
    for mode in data['modes']:
        group,_=assemble(mode,[s for s in steps if s['mode']==mode],checked_scan(mode))
        for entry in routes(mode,group):
            paths[mode,entry[1]]=entry
    checks=[]
    for mode,chapter in data['modes'].items():
        checks.extend(check_mode(mode,chapter,paths,frames))
    print({k:sum(r[k] for r in checks) for k in ('travel_pairs','extra_pairs','release_pairs','intervals','queries','cycle_pairs','cycle_intervals','cycle_queries')})
    if not draft:
        if digest!=hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest():
            raise ValueError('Guide changed during verification')
        for r in checks:
            r['guide_sha256']=digest
        write_table('GuideCheck.csv',checks)
    print(len(checks),'actions,',sum(r['poses'] for r in checks),'poses clear')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',action='store_true')
    args=parser.parse_args()
    run(args.draft,5 if args.draft else 17)
