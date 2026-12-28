"""Sequential exterior trials on first-pass stock or newly reopened assemblies.

Use --assembled with --through, --repeat, --write or --check for the current revision.

Use the first-pass drawing and stock produced by part_blanks.collect and
solid_build.compile_solids without the exterior pass. The first-pass index
and guide must match that kit. Per-instance trials complement (and do not
replace) the full interval, endpoint, deformation and Blender replay.
"""
from pathlib import Path
from functools import lru_cache
from collections import defaultdict
import argparse
import hashlib
import json
import csv
import os
import io

from appearance import machine,digest
from materials import finish_palette
from solid_mesh import ROOT,solid,np,exposed,self_hits,arrays
from solid_check import check_mesh,PROXIMITY,MIN_GAP
from motion_check import gap_box,RESERVE
from assembly_review import routes, releases
from flex_check import flex_cases, check_part
from guide_check import fixtures,law,transform,EYE,ratio,squeezed,KIT
from placements import layouts,canonical
from solid_build import save
from logic_review import rows,load,require,review_frames as indexed_frames

BASE=ROOT/'cache/appearance'
RECORDS=ROOT/'references/data/engineering/appearance'
OUT=BASE/'accepted'
INSTALLED=BASE/'assembled'/'progress.json'
CONFIG=ROOT/'configs/appearance.json'


def review_context():
    """Document sight lines and occlusions separately from the drawing inputs."""
    result={}
    for row in rows('Context',RECORDS):
        key,frame=row['geometry_id'],row['frame']
        group=result.setdefault(key,{})
        require(frame not in group and row['observation'].strip(),key+' context')
        group[frame]=row['observation']
    return result


def review_frames(key,plan,context):
    frames=plan['frames']+list(context.get(key,{}))
    require(len(set(frames))==len(frames),key+' duplicate view')
    require({f[:2] for f in frames}=={'V1','V2','V3','V4'},key+' four views')
    return frames


def order():
    queue=rows('Order',ROOT/'references/data/engineering/logic')
    return sorted(queue,key=lambda r:(int(r['batch']),int(r['order'])))


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()


def write(path,obj):
    s=json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n'
    temp=path.with_suffix('.tmp')
    temp.write_text(s,encoding='utf8',newline='\n')
    os.replace(temp,path)


def mesh(path):
    with np.load(path) as d:
        return {k:d[k] for k in ('v','f','t','pivot')}


class Bench:
    def __init__(self,reference,replay=False,*,assembled=False):
        self.home=reference
        self.masters=load(reference/'manifests/Parts.json')['meshes']
        self.poses=layouts({k:x['group'] for k,x in self.masters.items()})
        self.required=defaultdict(set)
        self.sources={Path(r['file']).stem:r for r in rows('Frames',ROOT/'references/data/observations/video')}
        # A first-pass comparison may be an immutable pre-migration snapshot.
        engineering = reference/'references/data/engineering'
        if not engineering.is_dir() and reference.resolve() != ROOT:
            engineering = reference/'references'
        for r in rows('Contacts',engineering/'print'):
            self.required[r['mode'],r['a']].add(r['b'])
            self.required[r['mode'],r['b']].add(r['a'])
        self.guide=load(engineering/'assembly/Guide.json')['modes']
        preparation=load(engineering/'assembly/Preparation.json')
        self.prep=preparation['modes']
        self.ops={}
        self.flex=defaultdict(list)
        for m,book in self.guide.items():
            group={s['id']:set(s['done']) for s in book['steps']}
            for e in routes(m,group):
                self.ops[m,e[1]]=e[-1]
            for step,name,member,items,_ in flex_cases(routes(m,group)):
                self.flex[m,member].append((step,name,items))
        if assembled:
            run,=preparation['access']['Cockpit']['C01.2']['leg']['runs']
            require((run['source'],run['path'],run['moving'],run['axis'])==
                    ('C01','clearance C01.2',['Cockpit_02_F'],[0.,-1.,0.]),'C01 sight approach')
            self.ops['Cockpit',run['path']]=law(run)
        self.context=review_context() if assembled else {}
        self.assembled=assembled
        progress=INSTALLED if assembled else BASE/'progress.json'
        self.done=load(progress) if progress.exists() else []
        require(len(self.done)<=len(order()),'Too many trials')
        self.baseline=self.done if replay else None
        if replay:self.done=[]
        self.current={}
        self.accepted={a['master'] for a in self.done}
        self.plans=load(CONFIG)
        self.trials=order()
        for saved,row in zip(self.done,self.trials,strict=False):
            k=row['geometry_id']
            require(row['part_id']==saved['id'] and fingerprint(self.plans[k])==saved['plan_hash'],k+' changed. Revalidate from this point.')
        (INSTALLED.parent if assembled else OUT).mkdir(parents=True,exist_ok=True)

    @lru_cache(None)
    def original(self,k):
        raw=mesh(BASE/'stock'/(k+'.npz'))
        with np.load(BASE/'blanks'/(k+'.npz')) as ar:pal=ar['palette'].tolist()
        require(digest(**raw,palette=pal)==self.masters[k]['sha256'],'stock mismatch '+k)
        return raw,pal

    @lru_cache(None)
    def shape(self,k):
        if k in self.current:return self.current[k]
        if k not in self.accepted:return self.original(k)[0]
        return mesh(OUT/(k+'.npz'))

    def placed(self,mode,k):
        return self._placed(mode,k,canonical(k) in self.accepted or canonical(k) in self.current)

    @lru_cache(None)
    def _placed(self,mode,k,updated):
        data=self.shape(canonical(k))
        A=self.poses[mode][k]
        v=data['v']@A[:3,:3].T+A[:3,3]
        return solid(v,data['f']),v,data['f']

    @lru_cache(None)
    def world(self,mode,k):
        # Read the exact float32 affine map actually evaluated in Blender.
        # Pivot translations round independently of the vertex coordinates.
        location=self.home/'cache/print_audit'/mode/(k+'.npz')
        with np.load(location) as z:
            original=z['local_xyz']
            coords=z['xyz']
        basis=np.column_stack((original,np.ones(len(original))))
        transform=np.linalg.lstsq(basis,coords,rcond=None)[0].astype('f4').astype(float)
        require(np.max(np.abs(basis@transform-coords))<1.e-10,'inconsistent scan '+k)
        return transform

    def rest(self,mode,k):
        body,v,f=self.placed(mode,k)
        check_mesh(k,v,f)
        if self.assembled:
            world=v
        else:
            d=self.shape(canonical(k))
            M=self.world(mode,k)
            world=(d['v']-d['pivot'])@M[:3]+M[3]
        x=world.astype('f4').astype(float)
        if len(np.unique(x,axis=0))!=len(x) or len(self_hits(x,f)):
            raise ValueError(k+' '+mode+' float32 scan crossing')
        # Rigid replay alone cannot certify the deforming skin between samples.
        if self.flex[mode,k]:
            pts,tris,_=arrays(solid(world,f))
            for step,name,items in self.flex[mode,k]:
                try:
                    check_part(pts,tris,items)
                except ValueError as error:
                    raise ValueError((mode,k,step,name,'flexure')) from error
        nearby={}
        for other in self.poses[mode]:
            if other==k:continue
            b,q,tri=self.placed(mode,other)
            sep=gap_box(body.bounding_box(),b.bounding_box())
            if sep>PROXIMITY:continue
            distance=body.min_gap(b,PROXIMITY*1.01)
            if (not np.isfinite(distance) or distance<MIN_GAP or
                    (sep<=0. and (exposed((v,f),(q,tri)) or not (body^b).is_empty()))):
                raise ValueError((k,mode,'overlap or numerical gap',other,distance))
            if distance<=PROXIMITY:nearby[other]=distance
        needed=self.required[mode,k]
        require(set(nearby)==needed,(k,mode,'rest contact change',set(nearby)^needed))
        return nearby

    def replay(self,mode,k):
        """Five poses in both directions. Include stationary neighbours and
        registered snap compression, also when the changed part is a fixture.
        Non-moving surfaces already checked at rest are not re-tested here."""
        @lru_cache(None)
        def stock(other):
            return self.placed('Cockpit' if other=='Cockpit_02_E' else mode,other)[0]
        @lru_cache(256)
        def flex(other,catches,amount):
            b=stock(other)
            for lock in catches:
                b=squeezed(b,lock,amount)
            return b
        seen=set()
        shots=near=0
        minimum=float('inf')
        pages=self.guide[mode]['steps']+self.prep[mode]
        for page in pages:
            for i,a in enumerate(page['actions'],1):
                if k not in a['shown']:continue
                shots+=1
                fixed=fixtures(a)
                ops=[(r,law(r)) for r in a['runs']]
                active={q for r,_ in ops for q in r['moving']}
                springs=defaultdict(list)
                for r,_ in ops:
                    for joint in releases(self.ops[KIT[r['source'][0]],r['path']]):
                        if not a.get('free'):
                            springs[joint.male].append(joint)
                require(bool(springs)==bool(a.get('locks')),page['id']+' latch')
                targets=set(a['shown'])-{k} if k in active else active
                for t in (0.,.25,.5,.75,1.):
                    poses=dict(fixed)
                    for r,op in ops:
                        amount=r['start']*(1-t)+r['stop']*t
                        step=transform(op,amount)
                        for j in r['moving']:
                            poses[j]=step@fixed.get(j,EYE)
                    load_fraction=ratio(a['cycle'],amount) if springs else 0.
                    def at(j):
                        body=flex(j,tuple(springs[j]),load_fraction) if springs.get(j) and load_fraction else stock(j)
                        return body.transform(poses[j][:3]) if j in poses else body
                    item=at(k)
                    for j in targets:
                        if j==k:continue
                        if not load_fraction:
                            pos=(j,poses.get(k,EYE).tobytes(),poses.get(j,EYE).tobytes())
                            if pos in seen:continue
                            seen.add(pos)
                        other=at(j)
                        if gap_box(item.bounding_box(),other.bounding_box())>PROXIMITY:continue
                        near+=1
                        gap=item.min_gap(other,PROXIMITY*1.01)
                        if not np.isfinite(gap) or gap<=RESERVE or (item^other).volume()>1.e-11:
                            raise ValueError((mode,page['id'],i,t,k,j,'approach blocked',gap))
                        minimum=min(gap,minimum)
        return shots,near,minimum

    def evidence(self,key,plan):
        for frame in review_frames(key,plan,self.context):
            r=self.sources[frame]
            require(r['source']==frame[:2],frame+' wrong source')
            require((ROOT/'references/data/originals/videos'/r['file']).is_file(),frame)
        require(plan['feature'] and plan['preserve'],key+' evidence')

    def advance(self):
        row=self.trials[len(self.done)]
        key=row['geometry_id']
        k=row['part_id']
        plan=self.plans[key]
        raw,stock=self.original(key)
        pal=finish_palette(stock,plan)
        self.evidence(key,plan)
        previous=solid(raw['v'],raw['f']).volume()
        if key not in self.accepted:
            folder=BASE/'blanks'
            if 'drawing_sha256' in plan:
                # This replacement came through the normal machining path
                # with the original neighbour gauges and seat locations.
                raw=mesh(BASE/'revised'/(key+'.npz'))
                folder=BASE/'forms'
                with np.load(folder/(key+'.npz')) as ar:
                    require(ar['palette'].tolist()==stock,key+' palette changed')
                require(digest(**raw,palette=stock)==plan['drawing_sha256'],key+' incorrect new drawing')
            self.current[key]=machine(key,raw,pal,plan['ops'],folder)
            self.shape.cache_clear()
        out=self.shape(key)
        current=solid(out['v'],out['f']).volume()
        now=digest(**out,palette=pal)
        checks={}
        for member in sorted({k}|({a for a in self.trials_ids if canonical(a)==key} if key not in self.accepted else set())):
            for mode,poses in self.poses.items():
                if member not in poses:continue
                rests=self.rest(mode,member)
                shots,near,distance=self.replay(mode,member)
                checks[mode+'/'+member]=dict(rest=rests,shots=shots,near=near,gap=None if not np.isfinite(distance) else distance)
        require(checks,k)
        if key not in self.accepted and self.baseline is None:
            save(OUT/(key+'.npz'),**out)
        result=dict(id=k,master=key,plan_hash=fingerprint(plan),mesh=now,checks=checks,
                    faces=len(out['f']),removed_pct=(1-current/previous)*100)
        if self.baseline is not None:
            previous=self.baseline[len(self.done)]
            require(all(result[c]==previous[c] for c in ('id','master','plan_hash','mesh','faces')),k+' trial changed')
            require(set(checks)==set(previous['checks']),k+' missing mode')
            for choice,measures in checks.items():
                before=previous['checks'][choice]
                require(all(measures[f]==before[f] for f in ('shots','near')),choice+' missing pose')
                require(set(measures['rest'])==set(before['rest']),choice+' changed contacts')
                require(np.isclose(measures['gap'] or 0,before['gap'] or 0,atol=1.e-10,rtol=0),choice+' changed motion gap')
        self.done.append(result)
        self.accepted.add(key)
        if self.baseline is None:write(BASE/'progress.json',self.done)
        print(len(self.done),k,'PASS',len(plan['ops']),len(out['f']),round(result['removed_pct'],5),
              'shots',sum(q['shots'] for q in checks.values()),flush=True)

    @property
    def trials_ids(self):
        return [a['part_id'] for a in self.trials]


class Assembled(Bench):
    """Replay the actual reopened kit after co-machining a set of interfaces.

    The original Bench applies one exterior program at a time to the 0.3.2
    stock. In a linked revision that would put new pins into old sockets and
    duplicate newly separated pieces. Never use that staging cache here.
    """
    def __init__(self,replay=False):
        super().__init__(ROOT,replay,assembled=True)
        from motion_check import checked_scan
        stamp={}
        for mode,poses in self.poses.items():
            doc=checked_scan(mode)
            require(set(poses)==set(doc['arrays_sha256']),mode+' instance coverage')
            require(doc['parts_sha256']==load(ROOT/'manifests/Parts.json')['sha256'],
                    mode+' wrong library')
            stamp[mode]=doc['arrays_sha256']
        require(self.context.keys()<=self.masters.keys(),'Unknown master in Context.csv')
        self.stamp=fingerprint([stamp,self.guide,self.prep,self.plans,self.trials,self.context])
        for a in self.baseline if replay else self.done:
            require(a['source']==self.stamp,'Stale installed trial. Use --assembled --restart.')
        self.inspect={}

    @lru_cache(None)
    def placed(self,mode,k):
        with np.load(ROOT/'cache/print_audit'/mode/(k+'.npz')) as data:
            v,f,local=data['xyz'],data['triangles'],data['local_xyz']
        master=canonical(k)
        spec=self.masters[master]
        require(v.shape==(spec['vertices'],3) and f.shape==(spec['faces'],3),k+' dimensions')
        pose=self.poses[mode][k]
        design=(local+spec['pivot'])@pose[:3,:3].T+pose[:3,3]
        require(np.max(abs(design-v))<1.e-6,k+' world placement')
        signature=hashlib.sha256(local.tobytes()+f.tobytes()).hexdigest()
        require(self.inspect.setdefault(master,signature)==signature,master+' inconsistent library')
        return solid(v,f),v,f

    def advance(self):
        row=self.trials[len(self.done)]
        key=row['geometry_id']
        k=row['part_id']
        require(key==canonical(k),k+' master')
        plan=self.plans[key]
        self.evidence(key,plan)
        spec=self.masters[key]
        checks={}
        for mode,poses in self.poses.items():
            if k not in poses:continue
            rests=self.rest(mode,k)
            shots,near,gap=self.replay(mode,k)
            checks[mode+'/'+k]=dict(rest=rests,shots=shots,near=near,
                                      gap=gap if np.isfinite(gap) else None)
        require(checks,k+' no placement')
        result=dict(id=k,master=key,source=self.stamp,plan_hash=fingerprint(plan),
                    mesh=spec['sha256'],faces=spec['faces'],checks=checks)
        if self.baseline is not None:
            before=self.baseline[len(self.done)]
            require(before.keys()==result.keys() and before['checks'].keys()==checks.keys(),k)
            for field in result.keys()-{'checks'}:
                require(before[field]==result[field],(k,field))
            for name,c in checks.items():
                earlier=before['checks'][name]
                require(earlier['shots']==c['shots'] and earlier['near']==c['near']
                        and earlier['rest'].keys()==c['rest'].keys(),name+' missing pose or contact')
                require(np.isclose(c['gap'] or 0.,earlier['gap'] or 0.,atol=1.e-10,rtol=0),
                        name+' changed gap')
        self.done.append(result)
        if self.baseline is None:write(INSTALLED,self.done)
        print(len(self.done),k,'reopened',spec['faces'],'shots',
              sum(q['shots'] for q in checks.values()),flush=True)

    def reconcile(self):
        require(set(self.masters)==set(self.plans),'Master coverage')
        for seq,(record,trial) in enumerate(zip(self.trials,self.done,strict=True),1):
            k=record['part_id']
            key=record['geometry_id']
            require(k==trial['id'] and key==trial['master'] and key==canonical(k),k)
            require(fingerprint(self.plans[key])==trial['plan_hash'],k+' changed program')
            require(self.masters[key]['sha256']==trial['mesh'] and
                    self.masters[key]['faces']==trial['faces'],k+' changed master')
            require(set(trial['checks'])=={m+'/'+k for m,v in self.poses.items() if k in v},
                    k+' missing replay')
            yield seq,record,trial,self.plans[key]


def reconcile():
    items=load(BASE/'progress.json')
    plans=load(CONFIG)
    masters=load(ROOT/'manifests/Parts.json')['meshes']
    require(set(plans)==set(masters),'Master coverage')
    for seq,(record,trial) in enumerate(zip(order(),items,strict=True),1):
        k=record['part_id']
        m=record['geometry_id']
        body=mesh(OUT/(m+'.npz'))
        with np.load(BASE/'blanks'/(m+'.npz')) as blob:
            pal=finish_palette(blob['palette'].tolist(),plans[m])
        require(k==trial['id'] and m==trial['master'] and fingerprint(plans[m])==trial['plan_hash'],k)
        require(digest(**body,palette=pal)==masters[m]['sha256']==trial['mesh'],k+' mesh mismatch')
        require(len(body['f'])==masters[m]['faces']==trial['faces'],k+' triangle count')
        yield seq,record,trial,plans[m]


def certificate(write_result,assembled=False):
    logic=ROOT/'references/data/engineering/logic'
    evidence={r['part_id']:r for r in rows('Parts',logic)}
    audit={r['part_id']:r for r in rows('Review',logic)}
    changes={r['geometry_id']:r for r in rows('Delta',logic)}
    flex=defaultdict(list)
    for r in rows('FlexTravel'):
        require(r['covered']=='True' and int(r['intervals'])>0,'incomplete deformation')
        flex[r['part']].append(r)
    frames=indexed_frames() if assembled else rows('Frames',ROOT/'references/data/observations/video')
    sources={Path(r['file']).stem:r for r in frames}
    records=[]
    context=review_context() if assembled else {}
    trials=Assembled().reconcile() if assembled else reconcile()
    for seq,record,trial,plan in trials:
        k,m=record['part_id'],trial['master']
        entry,check,change=evidence[k],audit[k],changes[m]
        require(trial['mesh']==change['new_sha256'],k+' stale geometry comparison')
        checks={name.split('/')[0]:c for name,c in trial['checks'].items() if name.endswith('/'+k)}
        require(checks,k+' not tested')
        cells=[]
        for frame in review_frames(m,plan,context):
            s=sources[frame]
            cells.append(frame+'@'+s['time_mm_ss_mmm']+' '+s['card']+
                         ('/ID' if k in s['related_part_ids'].split() and frame not in context.get(m,{}) else '/context'))
        def value(c):
            return ('%.10g'%c['gap']) if c['gap'] is not None else 'outside proximity'
        records.append(dict(sequence=seq,order=record['order'],batch=record['batch'],part_id=k,
            geometry_id=m,pages=entry['pages'],frames=' | '.join(cells),feature=plan['feature'],
            preserve=plan['preserve'],change=change['change'],operations=(change['detail'] if assembled else ' '.join(o[0] for o in plan['ops'])),
            checked_together=' '.join(trial['checks']),preview_actions=sum(c['shots'] for c in checks.values()),
            preview_approaches=sum(c['near'] for c in checks.values()),
            preview_near_gap_BU=' | '.join(mode+'='+value(c) for mode,c in checks.items()),
            final_nearest_mm=check['nearest_at_rest_mm'],paths=check['path_count_as_moving_or_fixed'],
            final_moving_poses=check['poses_when_moving'],handover=check['hand_over'],
            flex_cases=len(flex[k]),flex_intervals=sum(int(r['intervals']) for r in flex[k]),
            old_sha256=change['old_sha256'],new_sha256=trial['mesh'],plan_sha256=trial['plan_hash']))
    output=io.StringIO()
    writer=csv.DictWriter(output,fieldnames=list(records[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(records)
    path=RECORDS/'Pass.csv'
    if write_result:path.write_text(output.getvalue(),encoding='utf8',newline='\n')
    require(path.read_text(encoding='utf-8-sig')==output.getvalue(),'Stale Pass.csv')
    print(len(records),'sequential trials reconciled with the final library and action reports')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference',type=Path,default=ROOT)
    parser.add_argument('--assembled',action='store_true',help='Use verified Blender scans of all linked parts')
    parser.add_argument('--restart',action='store_true',help='Restart the assembled trial log from position 1')
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--through',type=int,help='inclusive position in batch order')
    group.add_argument('--repeat',action='store_true',help='independently redraw and retest without overwriting results')
    group.add_argument('--library',action='store_true',help='match trials against the rebuilt library')
    group.add_argument('--write',action='store_true',help='write Pass.csv after logic_review')
    group.add_argument('--check',action='store_true',help='check Pass.csv after logic_review')
    args=parser.parse_args()
    if args.restart:
        if not args.assembled or args.through is None or not 1<=args.through<=len(order()):
            parser.error('--restart requires --assembled --through N with N in the batch order')
        INSTALLED.unlink(missing_ok=True)
    if args.assembled and args.reference!=ROOT:
        parser.error('--assembled uses the current library')
    if args.library:
        trials=Assembled().reconcile() if args.assembled else reconcile()
        print(len(list(trials)),'ordered trials match Blender')
    elif args.write or args.check:
        certificate(args.write,args.assembled)
    else:
        test=Assembled(args.repeat) if args.assembled else Bench(args.reference,replay=args.repeat)
        if args.repeat:
            args.through=len(test.trials)
            require(len(test.baseline)==args.through,'Incomplete baseline')
        require(1<=args.through<=len(test.trials),'Invalid position')
        while len(test.done)<args.through:
            test.advance()
