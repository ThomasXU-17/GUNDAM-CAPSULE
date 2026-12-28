"""Cross-check the v0.3.8 to v0.3.9 handover against the approved assembly.

Read the old library manifest and four placement lists from --baseline.
The CSV records only uses of the affected part IDs. Placement invariants
are checked for *all* four full kits, even pieces outside the revision.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from revision_report import ROOT, OUT, compile_rows

MODES=('Armor','Frame','Cockpit','Combined')
ASSEMBLY=OUT.parent/'assembly'
PILOT='Cockpit_02_H'
SEAT='Cockpit_02_A'
RAILS={'Cockpit_11','Cockpit_12'}


def need(ok,why):
    if not ok:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_bytes())


def table(name,folder=ASSEMBLY):
    with (folder/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def digest(p):
    return sha256(p.read_bytes().replace(b'\r\n',b'\n')).hexdigest()


def assembly(root,mode,masters):
    items={}
    for row in read(root/'manifests'/(mode+'.json')):
        pid,key=row['id'],row['geometry_id']
        need(pid not in items and key in masters,pid)
        rot=Rotation.from_euler('xyz',row['rotation_xyz'])
        # The centroid changes with the solid. Reconstruct where the drawing
        # origin goes in the kit instead of comparing the two mesh origins.
        at=np.asarray(row['origin'])-rot.apply(masters[key]['pivot'])
        items[pid]=(key,rot,at,row['installed'])
    return items


def placements(baseline):
    a=read(baseline/'manifests/Parts.json')
    b=read(ROOT/'manifests/Parts.json')
    for folder,book in ((baseline,a),(ROOT,b)):
        need(sha256((folder/book['library']).read_bytes()).hexdigest()==book['sha256'],
             'Library has changed '+str(folder))
    before={k:v['sha256'] for k,v in a['meshes'].items()}
    old={r['geometry_id']:r['new_sha256'] for r in table('Pass-v0.3.8',OUT.parent/'appearance')}
    need(before==old and len(before)==113,'Wrong baseline')
    after={k:v['sha256'] for k,v in b['meshes'].items()}
    scope={r['geometry_id']:r for r in table('Scope',OUT)}
    need(set(after)==set(before)|{PILOT} and
         {k for k,h in after.items() if before.get(k)!=h}==set(scope),'Unexpected master set')
    need(len(scope)==41 and all(r['old_sha256']==before.get(k,'') and
         r['new_sha256']==after[k] for k,r in scope.items()),'Unreviewed mesh change')
    updated={}
    for mode in MODES:
        prior=assembly(baseline,mode,a['meshes'])
        current=assembly(ROOT,mode,b['meshes'])
        added={PILOT} if mode in ('Cockpit','Combined') else set()
        need(set(current)==set(prior)|added,mode+' missing or extra part')
        residual=[]
        for pid,(key,rot,at,shown) in current.items():
            oldkey,r0,t0,s0=prior[SEAT if pid==PILOT else pid]
            need(shown==s0 and key==(PILOT if pid==PILOT else oldkey),pid+' assignment')
            label='retained'
            if mode=='Cockpit' and pid in RAILS:
                # The two pins stay at the same locations on the base.
                r0=Rotation.from_euler('z',np.pi)*r0
                t0=np.array([-3.313 if pid=='Cockpit_11' else 3.313,-.464,0.])
                label='Z 180 deg'
            elif pid==PILOT:
                label='seat datum'
            error=float(np.linalg.norm(at-t0))
            # The manifests round origins to five places and angles to six.
            need((rot*r0.inv()).magnitude()<1.e-6 and error<2.e-5,(mode,pid,error))
            residual.append(error)
            if shown:updated[mode,pid]=(key,label)
        print(mode,len(prior),'existing placements,',len(added),'new. Max residual',
              format(max(residual),'.8g'),'BU')
    return updated,scope


def indexes():
    guide=read(ASSEMBLY/'Guide.json')
    fingerprint=digest(ASSEMBLY/'Guide.json')
    for file,h in guide['inputs'].items():
        need(digest(ROOT/file)==h,'Stale input '+file)
    actions=table('Actions')
    proof={(r['mode'],r['step'],int(r['shot'])):r for r in table('GuideCheck')}
    need(len(proof)==len(actions)==376 and all(
        r['guide_sha256']==fingerprint and int(r['unresolved'])==0 and
        int(r['poses'])==17 for r in proof.values()),'Guide replay not certified')
    reverse=read(ROOT/'configs/guide_notes.json')['bypass']
    conversion=read(ASSEMBLY/'Changeover.json')
    prep=read(ASSEMBLY/'Preparation.json')
    for packet in (prep,conversion):
        need(not packet['draft'] and
             packet['inputs']['references/data/engineering/assembly/Guide.json']==fingerprint,
             'Uncertified derived book')
    active=defaultdict(list)
    moving_back=defaultdict(list)
    moving_kit=defaultdict(list)
    moves=defaultdict(list)
    for mode,book in guide['modes'].items():
        for step in book['steps']:
            sid=step['id']
            leave={n for left,right in reverse.get(sid,[]) for n in range(left,right+1)}
            for n,action in enumerate(step['actions'],1):
                check=proof.pop((mode,sid,n))
                need(check['paths']==' | '.join(run['path'] for run in action['runs']),(mode,sid,n))
                need(all(action['label']) and all(action['reverse']),(mode,sid,n,'Missing instruction'))
                for pid in sorted({k for run in action['runs'] for k in run['moving']}):
                    key=mode,pid
                    label=sid+'.'+str(n)
                    active[key].append(label)
                    if n not in leave:moving_back[key].append(label)
                    if any(abs(i)==n for i in conversion['modes'][mode].get(sid,[])):
                        moving_kit[key].append(label)
        for step in prep['modes'][mode]:
            for n,action in enumerate(step['actions'],1):
                for pid in sorted({k for run in action['runs'] for k in run['moving']}):
                    moves[mode,pid].append(step['id']+'.'+str(n))
    need(not proof,'Unmatched replay rows')
    return active,moving_back,moving_kit,moves

def reports(baseline):
    placed,scope=placements(baseline)
    cases=defaultdict(list)
    for row,_ in compile_rows():
        for pid in row['parts'].split():cases[pid].append(row['recommendation'])
    need(len(cases)==51,'Part list has changed')
    for (mode,pid),(key,_) in placed.items():
        if key in scope:
            need(set(scope[key]['recommendations'].split())<=set(cases[pid]),
                 (mode,pid,'Missing link to the recommendation'))
    near=defaultdict(list)
    for r in table('Contacts',OUT.parent/'print'):
        for src,dst in (('a','b'),('b','a')):
            near[r['mode'],r[src]].append((float(r['gap_BU']),r['nominal_gap_mm'],r[dst]))
    paths=defaultdict(Counter)
    travel=table('Travel')
    need(len(travel)==len({(r['mode'],r['path']) for r in travel})==418,'Travel coverage')
    for r in travel:
        need(r['covered']=='True' and int(r['intervals'])>0,r['path'])
        for side in ('moving','fixed'):
            for pid in r[side].split():paths[r['mode'],pid][side]+=1
    active,back,change,prep=indexes()
    order=table('Order',OUT.parent/'logic')
    positions={r['part_id']:i for i,r in enumerate(order)}
    need(len(positions)==len(order)==126,'Order rows')
    intro={}
    for r in table('Steps'):
        for pid in r['parts'].split():
            key=(r['mode'],pid)
            need(key not in intro,key)
            intro[key]=r
    for key in sorted(placed,key=lambda k:(positions[k[1]],MODES.index(k[0]))):
        mode,pid=key
        if pid not in cases:continue
        master,pose=placed[key]
        step=intro[key]
        gap,mm,other=min(near[key])
        need(gap>.0001 and paths[key].total()>0,key)
        yield dict(part_id=pid,geometry_id=master,mode=mode,
                   change=scope.get(master,{}).get('operation','保留'),placement=pose,
                   step=step['step'],pages=step['pages'],closest_at_rest=other,
                   static_gap_BU=format(gap,'.10g'),nominal_gap_mm=mm,
                   moving_ranges=paths[key]['moving'],fixed_ranges=paths[key]['fixed'],
                   forward=' '.join(active[key]),reverse_in_forward_numbers=' '.join(back[key][::-1]),
                   conversion_in_forward_numbers=' '.join(change[key]),
                   preparation=' '.join(prep[key]),recommendations=' '.join(cases[pid]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    rows=list(reports(args.baseline))
    need(Counter(r['mode'] for r in rows)==dict(Armor=19,Frame=18,Cockpit=14,Combined=49),
         'Incorrect number of placements')
    target=OUT/'Usage.csv'
    buffer=io.StringIO()
    writer=csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    if args.write:
        target.write_text(buffer.getvalue(),encoding='utf-8',newline='\n')
    else:
        need(target.read_text(encoding='utf-8-sig')==buffer.getvalue(),'Stale usage list')
    print('Checked',len(rows),'uses of',len({r['part_id'] for r in rows}),'affected and retained IDs')


if __name__=='__main__':
    main()
