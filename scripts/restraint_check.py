"""Straight pull tests of the reopened assembly with all springs at rest.

Translate a nonempty proper subset parallel to a world axis. If part A would
run into part B at any positive distance, a subset containing A must also
contain B. Every subset with that property contains a sink strongly connected
component. Test each such component to free space. A positive volume adds a
new implication. A clear interval gives a real straight withdrawal.

If all nodes become strongly connected this rules out *every* such subset on
that axis. A clear component is an example and is not a count of all possible
withdrawals. This test ignores the tabletop, loads, contact forces, curved
paths, changes of grip and spring deflection. It complements the guide.
"""
from collections import Counter
import math

from access_check import AXES, outside, proof
from assembly_review import write_table
from installation import read_table
from motion_check import CACHE, checked_scan
from placements import MODEL
from solid_mesh import np, solid, coo_matrix, connected_components
from support_check import MIN_WITNESS, STROKE


def sink_sets(edges):
    keys=sorted(edges)
    index={k:i for i,k in enumerate(keys)}
    pairs=[(index[a],index[b]) for a in keys for b in edges[a]]
    graph=coo_matrix(([1]*len(pairs),([a for a,b in pairs],[b for a,b in pairs])),
                     shape=(len(keys),len(keys)))
    n,labels=connected_components(graph,directed=True,connection='strong')
    groups=[set() for _ in range(n)]
    for k,c in zip(keys,labels):
        groups[c].add(k)
    return sorted([g for g in groups if all(edges[k]<=g for k in g)],key=lambda g:(len(g),sorted(g)))


def attempt(label,items,boxes,keys,d):
    fixed=items.keys()-keys
    try:
        length,n,counts=proof(label,items,boxes,keys,fixed,d)
        return dict(status='clear',part='',blocker='',stroke_BU=length,overlap_BU3=0.,
                    pairs=n,intervals=counts['intervals'],queries=counts['queries'])
    except ValueError as exc:
        details=exc.args[0]
        if not isinstance(details,tuple) or details[0]!=label:
            raise
        _,a,b,lo,hi,_,_=details
        if a not in keys or b not in fixed:
            raise ValueError(('Inconsistent pair',label,a,b))
        # A near miss at machine epsilon is not a mechanical obstruction.
        # Require an actual volumetric witness before inferring A -> B.
        at=outside(boxes,keys,fixed,d)*(lo+hi)*.5
        best=(0.,0.)
        for dt in (0.,.0001,-.0001,.001,-.001,.005,-.005,.012,-.012):
            t=at+dt
            if t<=0:
                continue
            volume=(items[a].translate(t*d)^items[b]).volume()
            if not math.isfinite(volume):
                raise ArithmeticError(label+' invalid probe')
            best=max(best,(volume,t))
            if best[0]>1.e-7:
                break
        volume,t=best
        if volume<=MIN_WITNESS:
            raise ValueError(('Recheck possible tangency',label,a,b,at,volume))
        return dict(status='blocked',part=a,blocker=b,stroke_BU=t,overlap_BU3=volume,
                    pairs='',intervals='',queries='')


def extend(mode,rows,items,scale):
    boxes={k:b.bounding_box() for k,b in items.items()}
    full=set(boxes)
    log=[]
    summary=[]
    for index,d in enumerate(AXES):
        axis=('+' if index<3 else '-')+'XYZ'[index%3]
        column=('plus_' if index<3 else 'minus_')+'xyz'[index%3]
        edges={r['part']:set(r[column].split()) for r in rows}
        if set(edges)!=full or any(abs(float(r['stroke_BU'])-STROKE)>1.e-10 for r in rows):
            raise ValueError(('Recompute Supports.csv',mode))
        singles=sum(not dest for dest in edges.values())
        initial=sum(map(len,edges.values()))
        free=set()
        while True:
            groups=sink_sets(edges)
            chosen=next((keys for keys in groups if frozenset(keys) not in free),None)
            if not chosen or chosen==full:
                break
            label=mode+' '+axis+' '+','.join(sorted(chosen))
            result=attempt(label,items,boxes,chosen,d)
            if result['status']=='blocked':
                a,b=result['part'],result['blocker']
                if b in edges[a]:
                    raise ValueError('Repeated implication '+label)
                edges[a].add(b)
            else:
                free.add(frozenset(chosen))
            entry=dict(mode=mode,axis=axis,size=len(chosen),members=' '.join(sorted(chosen)),
                       stroke_mm=format(scale*result['stroke_BU'],'.10g'),**result)
            for k in ('stroke_BU','overlap_BU3'):
                entry[k]=format(entry[k],'.12g')
            log.append(entry)
        single_results=sum(r['size']==1 and r['axis']==axis for r in log)
        if singles!=single_results:
            raise ValueError((mode,axis,'Missing individual probe',singles,single_results))
        if not free and groups!=[full]:
            raise ValueError((mode,axis,'Incomplete graph proof'))
        out=dict(mode=mode,axis=axis,installed=len(full),initial_links=initial,
                 single_probes=singles,added_links=sum(map(len,edges.values()))-initial,
                 single_exits=sum(len(g)==1 for g in free),group_exits=sum(len(g)>1 for g in free),
                 rigidly_held=not free)
        summary.append(out)
        print(mode,axis,out['added_links'],'additional stops',sorted(map(len,free)),'clear',flush=True)
    return log,summary


def audit(mode,records):
    scan=checked_scan(mode)
    items={}
    for entry in scan['parts']:
        if not entry['installed']:
            continue
        k=entry['id']
        with np.load(CACHE/mode/(k+'.npz')) as raw:
            items[k]=solid(raw['xyz'],raw['triangles'])
    return extend(mode,[r for r in records if r['mode']==mode],items,scan['mm_per_bu'])


def airframe():
    """The flight assembly must stay together without the display post.

    Evaluate the actual frame at C09 with the small doors shut, then with
    both open for C13. A post must not mask a loose plate or wheel well.
    """
    from assembly_review import assemble, routes
    from solid_mesh import arrays
    from solid_check import clearance
    from support_check import intersections
    mode='Cockpit'
    scan=checked_scan(mode)
    steps=[r for r in read_table('Steps') if r['mode']==mode]
    groups,_=assemble(mode,steps,scan)
    chart={op[1]:op for op in routes(mode,groups)}
    flight=groups['C09']
    if flight!=chart['airframe +Z'][3] or flight & groups['C12']:
        raise ValueError('Wrong aircraft group')
    base={}
    for key in sorted(flight):
        with np.load(CACHE/mode/(key+'.npz')) as raw:
            base[key]=solid(raw['xyz'],raw['triangles'])
    for step in ('C09','C13'):
        items=base.copy()
        if step=='C09':
            for side in ('L','R'):
                _,_,_,part,_,offsets,close=chart['access door '+side]
                key,=part
                items[key]=close(base[key],max(offsets))
        label=mode+' '+step
        static,_=clearance(label,{k:(v,*arrays(v)[:2]) for k,v in items.items()})
        rows=[]
        for k,h in intersections(items).items():
            stops={('plus_' if a[0]=='+' else 'minus_')+a[1].lower():' '.join(sorted(h[a])) for a in h}
            rows.append(dict(part=k,stroke_BU=STROKE,**stops))
        log,axes=extend(label,rows,items,scan['mm_per_bu'])
        exits=[r for r in log if r['status']=='clear']
        if exits:
            raise ValueError((label,'Incomplete capture',exits))
        for row in axes:
            yield dict(row,mode=mode,step=step,doors='closed' if step=='C09' else 'open',**static)


def main():
    probes=read_table('Supports')
    records=[]
    summary=[]
    for mode in MODEL['modes']:
        rows,axes=audit(mode,probes)
        records.extend(rows)
        summary.extend(axes)
    write_table('Withdrawals.csv',records)
    write_table('Restraints.csv',summary)
    write_table('Airframe.csv',list(airframe()))
    print('Extra probes',Counter((r['size']==1,r['status']) for r in records))
    print('All subsets blocked',sum(r['rigidly_held'] for r in summary),'of',len(summary),'axes')


if __name__=='__main__':
    main()
