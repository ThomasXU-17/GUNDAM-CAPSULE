"""Strictly sequential exterior trials on the fitted, unplaced drawing solids.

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
from logic_review import rows,load,require

BASE=ROOT/'cache/appearance'
RECORDS=ROOT/'references/data/engineering/appearance'
OUT=BASE/'accepted'
CONFIG=ROOT/'configs/appearance.json'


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
    def __init__(self,reference,replay=False):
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
        self.prep=load(engineering/'assembly/Preparation.json')['modes']
        self.ops={}
        self.flex=defaultdict(list)
        for m,book in self.guide.items():
            group={s['id']:set(s['done']) for s in book['steps']}
            for e in routes(m,group):
                self.ops[m,e[1]]=e[-1]
            for step,name,member,items,_ in flex_cases(routes(m,group)):
                self.flex[m,member].append((step,name,items))
        self.done=load(BASE/'progress.json') if (BASE/'progress.json').exists() else []
        self.baseline=self.done if replay else None
        if replay:self.done=[]
        self.current={}
        self.accepted={a['master'] for a in self.done}
        self.plans=load(CONFIG)
        self.trials=order()
        for saved,row in zip(self.done,self.trials,strict=False):
            k=row['geometry_id']
            require(row['part_id']==saved['id'] and fingerprint(self.plans[k])==saved['plan_hash'],k+' changed. Revalidate from this point.')
        OUT.mkdir(parents=True,exist_ok=True)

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

    def advance(self):
        row=self.trials[len(self.done)]
        key=row['geometry_id']
        k=row['part_id']
        plan=self.plans[key]
        raw,stock=self.original(key)
        pal=finish_palette(stock,plan)
        for frame in plan['frames']:
            r=self.sources[frame]
            require((ROOT/'references/data/originals/videos'/r['file']).is_file(),frame)
        require({f[:2] for f in plan['frames']}=={'V1','V2','V3','V4'},'four views')
        require(plan['feature'] and plan['preserve'],key+' evidence')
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


def certificate(write_result):
    logic=ROOT/'references/data/engineering/logic'
    evidence={r['part_id']:r for r in rows('Parts',logic)}
    audit={r['part_id']:r for r in rows('Review',logic)}
    changes={r['geometry_id']:r for r in rows('Delta',logic)}
    flex=defaultdict(list)
    for r in rows('FlexTravel'):
        require(r['covered']=='True' and int(r['intervals'])>0,'incomplete deformation')
        flex[r['part']].append(r)
    sources={Path(r['file']).stem:r for r in rows('Frames',ROOT/'references/data/observations/video')}
    records=[]
    for seq,record,trial,plan in reconcile():
        k,m=record['part_id'],trial['master']
        entry,check,change=evidence[k],audit[k],changes[m]
        require(trial['mesh']==change['new_sha256'],k+' stale geometry comparison')
        checks={name.split('/')[0]:c for name,c in trial['checks'].items() if name.endswith('/'+k)}
        require(checks,k+' not tested')
        cells=[]
        for frame in plan['frames']:
            s=sources[frame]
            cells.append(frame+'@'+s['time_mm_ss_mmm']+' '+s['card']+
                         ('/ID' if k in s['related_part_ids'].split() else '/context'))
        require({f[:2] for f in plan['frames']}=={'V1','V2','V3','V4'},k+' missing evidence')
        def value(c):
            return ('%.10g'%c['gap']) if c['gap'] is not None else 'outside proximity'
        records.append(dict(sequence=seq,order=record['order'],batch=record['batch'],part_id=k,
            geometry_id=m,pages=entry['pages'],frames=' | '.join(cells),feature=plan['feature'],
            preserve=plan['preserve'],change=change['change'],operations=' '.join(o[0] for o in plan['ops']),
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
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--through',type=int,help='inclusive position in batch order')
    group.add_argument('--repeat',action='store_true',help='independently redraw and retest without overwriting results')
    group.add_argument('--library',action='store_true',help='match trials against the rebuilt library')
    group.add_argument('--write',action='store_true',help='write Pass.csv after logic_review')
    group.add_argument('--check',action='store_true',help='check Pass.csv after logic_review')
    args=parser.parse_args()
    if args.library:
        print(len(list(reconcile())),'ordered trials match Blender')
    elif args.write or args.check:
        certificate(args.write)
    else:
        test=Bench(args.reference,replay=args.repeat)
        if args.repeat:args.through=len(test.trials)
        require(1<=args.through<=len(test.trials),'Invalid position')
        while len(test.done)<args.through:
            test.advance()
