"""Restore each factory subassembly from individual printed pieces.

All 8 entries start from loose physical instances. Reverse only the required
motions from the four illustrated booklets. When the source booklet differs,
carry its complete fixture with one rigid transform. At the end every instance
must have the exact starting pose of its target instruction.
"""
import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json

from access_check import PACKETS, body, check, fixtures
from approaches import extend
from assembly_review import assemble, routes, write_table
from guide_check import KIT, check_mode, law, unpack
from handoffs import Workbench, PROXIMITY, snapshot
from installation import (EYE, ROOT, OUT, axis_data, fingerprint, ids, read_table,
                          show_pose)
from mates import produce
from motion_check import checked_scan, gap_box
from placements import layouts
from solid_mesh import np


# (receiving step, packet) in manual order. The sight is on the pilot at
# C01 and separate at M07. The kit only ever needs one physical C02_F.
TARGETS={
    'Armor': [('A01','crown'),('A02','shell')],
    'Frame': [('F01','base')],
    'Cockpit': [('C01','seat')],
    'Combined': [('M01','base'),('M07','seat'),('M24','crown'),('M25','shell')]
}
SOURCE={'shell':'M25','crown':'A01','base':'F01','seat':'M07'}
TITLES={
    'shell':['A01 · 头甲与两侧活动臂','A01 · Shell and side links'],
    'crown':['A02 · 头顶骨架与顶盖','A02 · Crown and cover'],
    'base':['F03 · 折叠中座和连杆','F03 · Folded cradle and links'],
    'seat':['C02 · 驾驶舱预装件','C02 · Cockpit unit']
}
TIPS={
    'shell':['先让活动臂保持展开，套上后盖和两片侧甲。后箍复位后再合拢。已预装可直接返回说明书。',
             'Keep the links open while fitting the hatch and sides. Refit the rear band before closing. Skip this if already fitted.'],
    'crown':['先合空骨架。顶盖竖起时对正扁轴，放平后接前盖。若直接组装，可跳到面柱插入动作。',
             'Join the empty halves, fit the upright cover on its flats, lower it and add the cap. For direct assembly start where the face post enters.'],
    'base':['左右连杆单独套在下轴。折下中座后，再把两臂平推到轴端。蓝灰球座保持在中座内。',
            'Seat each link on its own lower pin. Fold the centre and slide the arms onto the shaft. Keep the blue-grey socket in the centre.'],
    'C01':['驾驶员前倾入座，靠稳后接左右壁、舱盖、控制台和瞄准镜。先不贴 09。此处恢复开包状态，独立展示时会再取下瞄准镜。',
           'Seat the pilot first, then fit the walls, canopy, console and sight. Leave decal 09 off. This restores the packed unit. C01 removes the sight for display.'],
    'M07':['前倾放入驾驶员，靠稳后平装两侧壁，竖起舱盖套入扁轴。装好控制台，另留瞄准镜和仪表贴，在 M07 再装。',
           'Seat the pilot, then fit both walls horizontally. Fit the canopy upright and insert the console. Keep the sight and decal for M07.']
}


def recipe(anchor,kind):
    """References use the original step and one-based shot, in reverse."""
    if kind=='crown':
        return [(anchor,i,None) for i in (4,3,2,1)]
    if kind=='shell':
        return ([('M25',10,'A01_Frame A01_Arm_R'),
                 ('M25',8,'A01_Frame A01_Arm_R A01_Arm_L')]+[('M25',i,None) for i in (6,5,4)]
                +[(anchor,i,None) for i in (3,2,1)])
    if kind=='base':
        return [('F01',i,None) for i in (8,5,3,2,1)]
    if kind!='seat':
        raise ValueError(kind)
    walls=[('M07',5,'C02_A C02_H'),('M07',4,'C02_A C02_H'),
           ('M08',5,'C02_A C02_H C02_C'),('M08',2,'C02_A C02_H C02_C C02_D'),
           ('M08',1,'C02_A C02_H C02_C C02_D C02_E')]
    if anchor=='C01':
        return walls+[(s,i,None) for s in ('C02','C01') for i in (2,1)]
    return walls+[('M07',i,None) for i in (3,2,1)]


def close(a,b):
    return np.allclose(a,b,rtol=0.,atol=2.e-8)


def arrange(actions,target):
    """Place each bench fixture where the following action will need it."""
    future=dict(target)
    for shot in reversed(actions):
        stop=snapshot(shot,'stop')
        shifts=[future[k]@np.linalg.inv(at) for k,at in stop.items()]
        shift=shifts[0]
        if any(not close(t,shift) for t in shifts):
            raise ValueError(('Relative motion at handoff',shot['label']))
        if not close(shift,EYE):
            if (not close(shift[:3,:3],np.eye(3)) or shot.get('locks')
                    or any('center' in r for r in shot['runs'])):
                raise ValueError('Transfer must commute with linear insertion')
            shot['pose']=show_pose({k:shift@(unpack(shot['pose'][k]) if k in shot['pose'] else EYE)
                                    for k in shot['shown']})
        for k in target.keys()-stop.keys():
            shot['shown'].append(k)
            shot['pose'].update(show_pose({k:future[k]}))
        shot['shown'].sort()
        future.update(snapshot(shot,'start'))
    bench={}
    for shot in actions:
        start=snapshot(shot,'start')
        if any(not close(at,start[k]) for k,at in bench.items()):
            raise ValueError('A placed component moved between shots')
        bench=snapshot(shot,'stop')


class Directions:
    def __init__(self,books,paths):
        self.books=books
        self.pages={step['id']:step for b in books.values() for step in b['steps']}
        self.paths=paths
        parts=json.loads((ROOT/'manifests/Parts.json').read_text(encoding='utf-8-sig'))
        self.poses=layouts({k:d['group'] for k,d in parts['meshes'].items()})

    def datum(self,mode,k):
        return self.poses['Cockpit' if k=='Cockpit_02_E' else mode][k]

    def initial(self,anchor):
        return snapshot(self.pages[anchor]['actions'][0],'start')

    def place(self,anchor,kind):
        """Absolute fixture motion, independent of the part chosen as reference."""
        donor=SOURCE[kind]
        given=self.initial(donor)
        target=self.initial(anchor)
        common=sorted(given.keys() & target.keys())
        if not (PACKETS[kind]-set(common))<=ids('C02_F'):
            raise ValueError((anchor,'Incomplete packet'))
        operations=[]
        for k in common:
            a=given[k] @ self.datum(KIT[donor[0]],k)
            b=target[k] @ self.datum(KIT[anchor[0]],k)
            operations.append(b@np.linalg.inv(a))
        mat=operations[0]
        if (any(not close(t,mat) for t in operations)
                or not close(mat[:3,:3].T@mat[:3,:3],np.eye(3))
                or not close(np.linalg.det(mat[:3,:3]),1.)):
            raise ValueError((anchor,'Part moved within a transferred packet'))
        return mat

    def action(self,mode,shift,source,index,members):
        donor=KIT[source[0]]
        action=deepcopy(self.pages[source]['actions'][index-1])
        chosen=ids(members) if members else set(action['shown'])
        if not chosen<=set(action['shown']):
            raise ValueError((source,index,'Not in source fixture',chosen-set(action['shown'])))
        action.update(shown=sorted(chosen),label=action['reverse'],reverse=action['label'],
                      originPage=source,originShot=index)
        # A parked component can obscure the angle used in the booklet.
        # Keep the tip visible while the other pieces remain on this bench.
        path=action['runs'][0]['path']
        if path.startswith('link pivot '):
            action['view']='front'
        elif path=='instrument panel':
            action['view']='over'
        elif path=='crown bearing R':
            action['view']='right'
        if source=='F01' and index==2:
            # Both arms are clear. This is a free turn above the workbench.
            action['label']=['把中座转到折叠角度，左右臂先留在外侧',
                             'Turn the cradle to its folded angle with both arms clear']
            action['reverse']=['双臂拉开后，立起中座','Raise the cradle with the arms apart']
        action.pop('demo',None)
        action.pop('bench',None)
        if 'focus' in action:
            action['focus']=[k for k in action['focus'] if k in chosen]
        world=EYE if donor==mode else shift
        transforms={}
        for k in chosen:
            at=unpack(action['pose'][k]) if k in action['pose'] else EYE
            if donor!=mode:
                at=world @ at @ self.datum(donor,k) @ np.linalg.inv(self.datum(mode,k))
            transforms[k]=at
        action['pose']=show_pose(transforms)
        for r in action['runs']:
            if not set(r['moving'])<=chosen:
                raise ValueError('Missing moving member of '+source)
            r['start'],r['stop']=r['stop'],r['start']
            for field in ('axis','center'):
                if field in r and donor!=mode:
                    r[field]=(world[:3,:3]@r[field]+(world[:3,3] if field=='center' else 0.)).tolist()
            # The two side catches must use the spring of the local instance.
            # Snap back to the registered law only if it is the very same axis.
            entry=self.paths.get((mode,r['path']))
            if entry is not None:
                local=axis_data(entry[-1])
                if all(close(r[k],v) for k,v in local.items()) and set(r['moving'])<=entry[3]:
                    r.update(source=entry[0],**local)
                elif KIT[r['source'][0]]==mode or action.get('locks'):
                    raise ValueError((mode,source,'Unexpected local axis',r,local))
        for lock in action.get('locks',[]):
            if lock not in self.books[mode]['springs']:
                raise ValueError((source,'Missing local spring',lock))
        return action

    def return_sight(self,actions,access):
        """Keep the loose sight clear of the pilot, then reverse C01.2 in full."""
        item=extend([r for r in access if r['view']=='C01.2'],self.books)['Cockpit']['C01.2']
        leg=deepcopy(item['leg'])
        run,=leg['runs']
        lower=actions[-2]
        if (item['before'] or run['moving']!=['Cockpit_02_F']
                or run['axis']!=[0.,-1.,0.] or run['start']!=0.
                or lower['runs'][0]['path']!='remove sight'):
            raise ValueError('Check front access for the loose sight at C01')
        leg.update(label=leg['reverse'],reverse=leg['label'],originPage='C01',originShot=2)
        run['start'],run['stop']=run['stop'],run['start']
        lower.update(label=item['reverse'],reverse=item['label'])
        actions.insert(-2,leg)
        # This clearance stroke belongs to Access, not Travel. Leave the
        # previously certified fixed set empty to recheck every pair here.
        self.paths['Cockpit',run['path']]=('C01',run['path'],'BU',set(run['moving']),
                                            set(),[0.,run['start']],law(run))

    def page(self,mode,anchor,kind,access=()):
        shift=self.place(anchor,kind)
        actions=[self.action(mode,shift,*item) for item in recipe(anchor,kind)]
        if anchor=='C01':
            self.return_sight(actions,access)
        target=self.initial(anchor)
        expected=PACKETS[kind]-(ids('C02_F') if anchor=='M07' else set())
        arrange(actions,target)
        actual=snapshot(actions[-1],'stop')
        if (set(target)!=expected or set(actual)!=expected
                or any(not close(actual[k],t) for k,t in target.items())):
            raise ValueError((anchor,'Cannot start the manual with this assembly'))
        if set().union(*(a['shown'] for a in actions))!=expected:
            raise ValueError((anchor,'Extra parts outside the packet'))
        return dict(id=anchor,packet=kind,title=TITLES[kind],tip=TIPS[anchor if kind=='seat' else kind],
                    add=sorted(expected),join=[],pages=self.pages[anchor]['pages'],
                    actions=actions,pose=show_pose(target),loose=show_pose(snapshot(actions[0],'start')),
                    done=sorted(target))

def positions(mode,page):
    def touch(k,l,rel):
        x=body(mode,k)
        y=body(mode,l).transform(np.reshape(rel,(3,4)))
        if gap_box(x.bounding_box(),y.bounding_box())>PROXIMITY:
            return False
        return x.min_gap(y,PROXIMITY*1.01)<=PROXIMITY
    bench=Workbench(mode,touch)
    for i,(_,start,end,_) in enumerate(fixtures([page]),1):
        if set(start)!=set(page['done']):
            raise ValueError('A member disappeared during preparation')
        if i==1:
            bench.observe(start,page['id']+'.first')
            if bench.edges:
                raise ValueError(('Already fitted at the start of preparation',bench.edges))
        bench.check(page['id'],i,start,end)
    if bench.rows:
        raise ValueError('No jumps allowed in a preparation sequence')
    from handoffs import components
    if len(components(page['done'],bench.edges))!=1:
        raise ValueError(('Packet did not finish connected',page['id']))


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest()


def main(draft=False):
    guide=(ROOT/'cache' if draft else OUT)/'Guide.json'
    data=json.loads(guide.read_text(encoding='utf8'))
    scripts=['access_check','approaches','prepare_kit','mates','guide_check','guide_ranges','handoffs']
    sources=[guide,OUT/'Interfaces.csv',ROOT/'manifests/assets.json',
             *(ROOT/'scripts'/(s+'.py') for s in scripts)]
    def inputs():
        return {p.relative_to(ROOT).as_posix():digest(p) for p in sources}
    stamp=inputs()
    if not draft and data['inputs']!=fingerprint():
        raise ValueError('Recompile the guide before checking preparation')
    paths={}
    table=read_table('Steps')
    for mode in data['modes']:
        groups,_=assemble(mode,[s for s in table if s['mode']==mode],checked_scan(mode))
        for e in routes(mode,groups):
            paths[mode,e[1]]=e
    directions=Directions(data['modes'],paths)
    access=[]
    record=[]
    prepared={}
    for mode,book in data['modes'].items():
        standard=check(mode,book['steps'])
        print(mode,len(standard),'manual approaches or departures',flush=True)
        access.extend(standard)
        pages=[directions.page(mode,anchor,kind,standard) for anchor,kind in TARGETS[mode]]
        for page in pages:
            positions(mode,page)
            access.extend(check(mode,[page],prep=True))
        work=dict(steps=pages,springs=book['springs'])
        proof={(r['step'],r['shot']):r for r in check_mode(mode,work,paths,5 if draft else 17)}
        marks=produce(mode,work)
        for page in pages:
            key=page['id']
            for i,a in enumerate(page['actions'],1):
                row=proof[key,i]
                a['mates']=marks[key][i-1]
                path=a['runs'][0]['path']
                if path=='clearance C01.2' and (row['extra_pairs']!=7 or row['travel_pairs']!=0):
                    raise ValueError('Missing independent sight clearance tests')
                free=((a['originPage']=='F01' and a['originShot']==2)
                      or path in ('pilot lift','clearance C01.2'))
                if bool(a['mates'])==free:
                    raise ValueError((key,i,'Unexpected preassembly contact state'))
                record.append(dict(mode=mode,anchor=key,packet=page['packet'],action=i,
                                   reference=a['originPage']+'.'+str(a['originShot']),
                                   insert=a['label'][0],remove=a['reverse'][0],
                                   members=' '.join(page['done']),pairs=len(a['mates']),
                                   **{k:row[k] for k in ('poses','compared','intervals','cycle_intervals','unresolved')},
                                   label_en=a['label'][1],reverse_en=a['reverse'][1]))
        prepared[mode]=pages
    extensions=extend(access,data['modes'])
    if stamp!=inputs():
        raise ValueError('Preparation inputs changed during replay')
    for row in access+record:
        row['guide_sha256']=stamp[guide.relative_to(ROOT).as_posix()]
    print('Access',Counter(r['chapter']=='manual' for r in access),flush=True)
    print(len(record),'loaded actions',sum(r['pairs'] for r in record),'pairs',flush=True)
    print('Preparation measurements',{k:sum(r[k] for r in record) for k in
          ('poses','compared','intervals','cycle_intervals')},flush=True)
    if not draft:
        write_table('Access.csv',access)
        write_table('Preparation.csv',record)
        for name in ('Access.csv','Preparation.csv'):
            stamp['references/data/engineering/assembly/'+name]=digest(OUT/name)
    output=dict(draft=draft,inputs=stamp,modes=prepared,access=extensions)
    guide.with_name('Preparation.json').write_text(
        json.dumps(output,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n',
        encoding='utf8',newline='\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',action='store_true')
    main(parser.parse_args().draft)
