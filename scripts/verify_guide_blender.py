"""Run in factory Blender. Compare the live N-panel to the audited world paths."""
import csv
from itertools import chain
from pathlib import Path
import sys

import bpy
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import guide_blender as gui
from carriage import CARRIAGE
from retainers import CATCHES
from saddle import bearings


class Coverage:
    """Expected shots, fits and routes from the audit files, before UI filtering."""
    def __init__(self,draft):
        folder='cache/' if draft else 'references/data/engineering/assembly/'
        guide=gui.data(folder+'Guide.json')['modes']
        mates=gui.data(folder+'Mates.json')['modes']
        cuts=gui.data(folder+'Sections.json')['modes']
        prep=gui.data(folder+'Preparation.json')
        change=gui.data(folder+'Changeover.json')['modes']
        bypass=gui.data('configs/guide_notes.json')['bypass']
        modes=set(gui.BOOKS.values())
        if any(set(d)!=modes for d in (guide,mates,cuts,prep['modes'],prep['access'],change)):
            raise ValueError('Missing or extra assembly in the inspection records')
        self.books=guide
        self.paths={}
        self.packets={}
        self.pairs={False:{},True:{}}
        self.routes={k:{} for k in ('take','merge','split')}
        for mode,book in guide.items():
            pages=book['steps']
            names=[s['id'] for s in pages]
            if len(set(names))!=len(names) or set(names)!=set(mates[mode]) or set(change[mode])-set(names):
                raise ValueError(('Unexpected steps',mode))
            for view,path in prep['access'][mode].items():
                name,i=view.split('.')
                self.paths[mode,name,int(i)-1]=path
            for page in prep['modes'][mode]:
                key=mode,page['id']
                if key in self.packets or page['id'] not in names or not page['actions']:
                    raise ValueError(('Invalid packet',key))
                self.packets[key]=page

            # A temporary canopy in Combined uses the Cockpit hinge cuts.
            # Require every native section to be reached in the manual.
            sections=list(cuts[mode])
            if mode=='Combined':
                sections.extend(c for c in cuts['Cockpit'] if 'Cockpit_02_E' in c['keys'])
            missing=set(range(len(cuts[mode])))
            for prepare,steps in ((False,pages),(True,prep['modes'][mode])):
                for step in steps:
                    key=step['id']
                    rows=[a['mates'] for a in step['actions']] if prepare else mates[mode][key]
                    for i,(a,row) in enumerate(zip(step['actions'],rows,strict=True)):
                        paths={r['path'] for r in a['runs']}
                        for pos,pair in enumerate(row):
                            ids={pair['a'],pair['b']}
                            matches=[n for n,c in enumerate(sections)
                                     if set(c['keys'])==ids and paths.intersection(c['paths'])]
                            if len(matches)>1 or len(ids)!=2 or not ids.issubset(a['shown']):
                                raise ValueError(('Invalid section',mode,key,i,pos))
                            if matches and not prepare:
                                missing.discard(matches[0])
                            expected=dict(pair)
                            if matches:
                                expected['cut']=sections[matches[0]]
                            self.pairs[prepare][mode,key,i,pos]=expected,bool(a.get('cycle'))
            if missing:
                raise ValueError(('No manual shot for section',mode,sorted(missing)))

            # Keep signed C06 entries distinct from the normal door strokes.
            for order,plan in self.routes.items():
                taking=order=='take' or (order=='split')==(mode=='Combined')
                plan[mode]={}
                for page in reversed(pages) if taking else pages:
                    key=page['id']
                    n=len(page['actions'])
                    if order=='take':
                        omit={i for a,b in bypass.get(key,()) for i in range(a,b+1)}
                        ids=[i for i in range(1,n+1) if i not in omit]
                    else:
                        ids=change[mode].get(key,[])
                    if not ids:
                        continue
                    if len(set(ids))!=len(ids) or any(not 1<=abs(i)<=n or (i<0 and key!='C06') for i in ids):
                        raise ValueError(('Invalid route indices',order,key,ids))
                    plan[mode][key]=[(abs(i)-1,taking!=(i<0),i<0) for i in (ids[::-1] if taking else ids)]
        if len(self.paths)!=100 or self.prepared!=52:
            raise AssertionError(('Approach or preparation count',len(self.paths),self.prepared))
        if not draft:
            # The independently recorded access and preparation rows prevent
            # a shortened JSON list from becoming its own coverage target.
            with (ROOT/folder/'Access.csv').open(encoding='utf-8-sig',newline='') as f:
                paths=[(r['mode'],r['view'],r['side']=='stage') for r in csv.DictReader(f)
                       if r['chapter']=='manual' and float(r['axis_gap_BU'])<0]
            if sorted(paths)!=sorted((m,k+'.'+str(i+1),x['before']) for (m,k,i),x in self.paths.items()):
                raise AssertionError('Approach list differs from Access.csv')
            with (ROOT/folder/'Preparation.csv').open(encoding='utf-8-sig',newline='') as f:
                shots=[(r['mode'],r['anchor'],int(r['action']),int(r['pairs']),int(r['unresolved']))
                       for r in csv.DictReader(f)]
            if sorted(shots)!=sorted((m,k,i,len(a['mates']),0) for (m,k),page in self.packets.items()
                                     for i,a in enumerate(page['actions'],1)):
                raise AssertionError('Packet list differs from Preparation.csv')

    @property
    def prepared(self):
        return sum(len(page['actions']) for page in self.packets.values())


def vertices(mesh):
    points=np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.vertices.foreach_get('co',points)
    return points.reshape(-1,3).astype(float)


def graph_check(player, joints):
    """Compare Geometry Nodes vertex by vertex to the native flexure function."""
    motion=player.current
    required={joints[player.mode,name].male for name in motion['locks']}
    if len(player.flex)!=len(required) or {o['part_id'] for o,_,_ in player.flex}!=required:
        raise ValueError(('Missing live spring',player.page['id'],player.index+1))
    maximum=0.
    samples=0
    for p in (0.,.45,1.):
        run=motion['runs'][0]
        stop=max(motion['cycle'],key=lambda point:point[1])[0]
        value=stop*p
        player.seek((value-run['start'])/(run['stop']-run['start']))
        player.layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        for obj,mod,graph in player.flex:
            key=obj['part_id']
            if not obj.data.library:
                raise ValueError('Measurement should use a linked mesh')
            live=vertices(obj.evaluated_get(dg).data)
            original=vertices(obj.data)
            home=np.asarray(player.poses[player.mode][key])
            world=original @ home[:3,:3].T+home[:3,3]
            simulated=original.copy()
            for name in motion['locks']:
                j=joints[player.mode,name]
                if j.male!=key:
                    continue
                r,o=j.world[:3,:3],j.world[:3,3]
                local=(world-o) @ r
                delta=(j.shape.deflect(local,player.press)-local) @ r.T
                simulated+=delta @ home[:3,:3]
            if not np.isfinite(live).all() or simulated.shape!=live.shape:
                raise ValueError('Invalid evaluated mesh '+key)
            error=float(np.linalg.norm(live-simulated,axis=1).max())
            if error>2.e-6 or (p==1. and np.max(np.abs(live-original))<1.e-5):
                raise ValueError((player.page['id'],player.index+1,key,p,'wrong tip displacement',error))
            maximum=max(maximum,error)
            samples+=len(live)
    return maximum,samples


def inspect_packets(p,joints,expected):
    n=0
    links=0
    verts=0
    peak=0.
    def world():
        p.layer.update()
        return {k:np.asarray(p.parts[k].matrix_world).copy() for k in p.shown}
    for mode,book in p.books.items():
        if set(book['packets'])!={k for m,k in expected.packets if m==mode}:
            raise AssertionError(('Missing preparation page',mode))
        for key,page in book['packets'].items():
            ref=expected.packets[mode,key]
            if page['done']!=ref['done'] or len(page['actions'])!=len(ref['actions']):
                raise AssertionError(('Incomplete preparation',key))
            i=next(i for i,s in enumerate(book['steps']) if s['id']==key)
            p.show(mode,i,focus=False)
            first=world()
            bpy.ops.rx78.inspect_fit(kind='prepare')
            if p.page!=page or not p.preparing:
                raise ValueError('Failed to enter packet '+key)
            previous=None
            for j,entry in enumerate(page['actions']):
                bpy.ops.rx78.inspect_fit(kind='shot',index=j)
                start=world()
                if (set(start)!=set(first) or set(start)!=set(ref['done']) or p.page!=page
                        or p.index!=j or p.current!=entry or entry['runs']!=ref['actions'][j]['runs']):
                    raise ValueError('Wrong parts for '+key)
                if previous:
                    for k in start:
                        np.testing.assert_allclose(start[k],previous[k],rtol=0.,atol=3.e-6)
                        links+=1
                if entry.get('locks'):
                    error,count=graph_check(p,joints)
                    peak=max(peak,error)
                    verts+=count
                p.seek(1.)
                previous=world()
                n+=1
            bpy.ops.rx78.inspect_fit(kind='result')
            restored=world()
            for k in first:
                np.testing.assert_allclose(previous[k],restored[k],rtol=0.,atol=3.e-6)
                np.testing.assert_allclose(first[k],restored[k],rtol=0.,atol=3.e-6)
                links+=1
            bpy.ops.rx78.inspect_fit(kind='prepare')
            if p.page!=book['steps'][i] or p.index or p.preparing:
                raise ValueError('Failed to return to manual '+key)
    if n!=expected.prepared:
        raise AssertionError('Missing preparation actions')
    print('Verified',n,'preparation actions,',links,'continuous placements,',verts,
          'spring vertices. Max error',peak,'BU',flush=True)


def inspect_paths(p,expected):
    remaining=dict(expected.paths)
    placements=0
    peak=0.
    p.reversed=False

    def world():
        p.layer.update()
        if {k for k,obj in p.parts.items() if obj.visible_get()}!=p.shown:
            raise ValueError('Wrong visible members in the extended stroke')
        poses={k:np.asarray(p.parts[k].matrix_world).copy() for k in p.shown}
        if not all(np.isfinite(t).all() for t in poses.values()):
            raise ValueError('Non-finite approach transform')
        return poses

    for mode,book in p.books.items():
        for i,page in enumerate(book['steps']):
            for j,a in enumerate(page['actions']):
                path=a.get('access')
                if not path:
                    continue
                tag=mode,page['id'],j
                if remaining.pop(tag,None)!=path:
                    raise ValueError(('Unexpected approach',tag))
                p.show(mode,i,j,focus=False)
                p.seek(0. if path['before'] else 1.)
                anchor=world()
                if abs(p.press)>1.e-8:
                    raise ValueError('Approach would drag a loaded spring')
                bpy.ops.rx78.inspect_fit(kind='phase',index=1)
                if not p.extending or p.flex or p.current!=path['leg']:
                    raise ValueError('Failed to show the extra stroke')
                p.seek(1. if path['before'] else 0.)
                join=world()
                p.seek(0. if path['before'] else 1.)
                far=world()
                run,=path['leg']['runs']
                axis=np.array(run['axis'])*max(run['start'],run['stop'])
                if set(join)!=set(anchor) or set(join)!=set(far) or set(anchor)!=set(path['leg']['shown']):
                    raise ValueError('Lost visible members in the extended stroke')
                for key,t in anchor.items():
                    peak=max(peak,float(np.max(np.abs(t-join[key]))))
                    goal=t.copy()
                    if key in run['moving']:
                        goal[:3,3]+=axis
                    peak=max(peak,float(np.max(np.abs(goal-far[key]))))
                    placements+=1
                bpy.ops.rx78.inspect_fit(kind='phase',index=0)
                if p.extending or p.current!=a:
                    raise ValueError('Did not return to the joint')
    if remaining or placements!=sum(len(x['leg']['shown']) for x in expected.paths.values()) or peak>=4.e-6:
        raise AssertionError((sorted(remaining),placements,peak))
    print('Verified',len(expected.paths),'approaches,',placements,'placements. Max error',peak,'BU')


def inspect_sections(p,expected,prepare=False):
    """Read the evaluated GN cap, across both sides of each fitted pair."""
    identities={k:o.data for k,o in p.parts.items()}
    links,views,nodes=set(),0,0
    pairs=0
    max_plane=0.
    pending=dict(expected.pairs[prepare])
    required_links=set()
    required_views=set()
    caps=set()
    for tag,(pair,cycle) in pending.items():
        if 'cut' in pair:
            cut=pair['cut']
            required_links.add((tag[0],tuple(cut['keys']),cut['family']))
            required_views.add(tag)
            for phase in ('normal','flipped','peak') if cycle else ('normal','flipped'):
                caps.update((tag,phase,key) for key in cut['keys'])

    def sample(tag,phase):
        nonlocal max_plane,nodes
        p.layer.update()
        if p.style!='cut' or p.flip!=(phase!='normal') or len(p.cutters)!=2:
            raise ValueError(('Missing cut',tag,phase))
        dg=bpy.context.evaluated_depsgraph_get()
        for obj,mod,graph in p.cutters:
            key=obj.name
            caps.remove((tag,phase,key))
            if obj.data!=identities[key] or mod.show_render:
                raise ValueError(('Persistent cut',key))
            evaluated=obj.evaluated_get(dg)
            mesh=evaluated.data
            slot=next((i for i,m in enumerate(mesh.materials) if m and m.original==graph.material),None)
            labels=np.empty(len(mesh.polygons),dtype=np.int32)
            mesh.polygons.foreach_get('material_index',labels)
            if (slot is None or labels.size==0 or labels.max()>=len(mesh.materials)
                    or not np.any(labels==slot)):
                raise ValueError((p.page['id'],p.index+1,key,p.t,p.flip,'empty cap or bad material'))
            centres=np.empty((len(labels),3),dtype=np.float32)
            mesh.polygons.foreach_get('center',centres.ravel())
            cap=centres[labels==slot]
            plane=np.asarray(p.plane.inverted() @ obj.matrix_world,dtype=float)
            error=float(np.abs(cap @ plane[2,:3]+plane[2,3]).max())
            if not np.isfinite(error) or error>2.e-5:
                raise ValueError((p.page['id'],p.index+1,key,p.t,p.flip,'inaccurate cut',error))
            max_plane=max(error,max_plane)
            nodes+=1
    for mode,book in p.books.items():
        for index,manual in enumerate(book['steps']):
            page=book['packets'].get(manual['id']) if prepare else manual
            if not page:
                continue
            for shot,entry in enumerate(page['actions']):
                if not entry['mates']:
                    continue
                p.show(mode,index,shot,focus=False,prepare=prepare)
                for pos,pair in enumerate(entry['mates']):
                    tag=mode,page['id'],shot,pos
                    if pending.pop(tag,None)!=(pair,bool(entry.get('cycle'))):
                        raise ValueError(('Wrong pair or section',tag))
                    pairs+=1
                    p.which=pos
                    p.view('pair',focus=False)
                    p.layer.update()
                    if ({k for k,obj in p.parts.items() if obj.visible_get()}!={pair['a'],pair['b']}
                            or p.shown!={pair['a'],pair['b']}):
                        raise ValueError(('Pair mismatch',mode,index,shot,pos))
                    if 'cut' not in pair:
                        continue
                    required_views.remove(tag)
                    p.seek(0. if pair['at']=='start' else 1.)
                    links.add((mode,tuple(pair['cut']['keys']),pair['cut']['family']))
                    for flip in (False,True):
                        p.view('cut',flip=flip,focus=False)
                        sample(tag,'flipped' if flip else 'normal')
                    if entry.get('cycle'):
                        p.peak()
                        if abs(p.press-max(q for x,q in entry['cycle']))>1.e-7:
                            raise ValueError('Missed peak')
                        sample(tag,'peak')
                    views+=1
                p.view('detail',focus=False)
                if p.shown!=set(entry['shown']) or p.cutters:
                    raise ValueError(('Failed to restore',mode,index,shot))
        print(mode,views,'live views so far',flush=True)
    if pending or links!=required_links or required_views or caps:
        raise ValueError(('Incomplete pair coverage',sorted(pending),required_links^links,required_views,caps))
    print('Verified',pairs,'isolated pairs across all four assemblies')
    print('Verified',views,'cutaways,',nodes,'evaluated caps. Max plane error',max_plane,'BU',flush=True)


def inspect_orders(p,expected):
    """All reverse and conversion strokes must play on the original masters."""
    book=p.orders['book']
    sequences={}
    total=0
    peak=0.
    directions={'take':tuple(gui.BOOKS.values()),'merge':('Armor','Frame','Cockpit','Combined'),
                'split':('Combined','Cockpit','Frame','Armor')}
    for order,plan in expected.routes.items():
        p.use_order(order)
        seq=[]
        pages=actions=paths=0
        size=sum(len(chapter) for chapter in plan.values())
        strokes=sum(len(ids) for chapter in plan.values() for ids in chapter.values())
        legs=sum((mode,key,i) in expected.paths and not free for mode,chapter in plan.items()
                 for key,ids in chapter.items() for i,_,free in ids)
        if (size,strokes)!=((78,330) if order=='take' else (72,263)):
            raise AssertionError(('Unexpected audited route',order,size,strokes))
        if (set(p.books)!=set(plan) or
                (order!='take' and tuple(gui.direction(order))!=directions[order])):
            raise AssertionError(('Invalid assembly sequence',order))
        for mode in directions[order]:
            originals={s['id']:s for s in book[mode]['steps']}
            if [s['id'] for s in p.books[mode]['steps']]!=list(plan[mode]):
                raise AssertionError(('Missing or misordered pages',order,mode))
            if order!='take' and pages:
                p.step_by(1,focus=False)
                if p.mode!=mode or p.step!=0:
                    raise ValueError('Missing change of book '+mode)
            for i,page in enumerate(p.books[mode]['steps']):
                key=page['id']
                pages+=1
                for j,(a,(origin,inverse,free)) in enumerate(zip(page['actions'],plan[mode][key],strict=True)):
                    if (a['origin'],a['inverse'])!=(origin,inverse):
                        raise ValueError(('Unexpected source action',order,key,j))
                    p.show(mode,i,j,focus=False)
                    if p.current!=a or p.page['id']!=key or p.index!=j:
                        raise ValueError(('Unexpected active shot',order,key,j))
                    if order!='take' and p.route_position!=(pages,size):
                        raise AssertionError('Wrong route position')
                    seq.append((key,a['origin'],a['inverse']))
                    original=originals[key]['actions'][a['origin']]
                    if free:
                        side=original['runs'][0]['moving'][0][-1]
                        words=gui.data('configs/guide_notes.json')['doors'][side]
                        label=words[2:] if inverse else words[:2]
                    else:
                        label=original['reverse' if inverse else 'label']
                    if p.current['label']!=label:
                        raise ValueError('Wrong inverse label '+key)
                    if ('access' in a)!=((mode,key,origin) in expected.paths and not free):
                        raise ValueError('Missing or extra approach '+key)
                    if 'access' in a:
                        leg=original['access']
                        if a['access']['before']!=(leg['before']!=a['inverse']):
                            raise ValueError('Leg in wrong order '+key)
                        paths+=1
                    for extra in ([False,True] if 'access' in a else [False]):
                        if extra:
                            p.show(mode,i,j,approach=True,focus=False)
                        stroke=original['access']['leg'] if extra else original
                        t=.63 if a['inverse'] else .37
                        p.seek(t)
                        p.layer.update()
                        shown={'Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R'} if free else set(stroke['shown'])
                        if p.shown!=shown:
                            raise AssertionError('Visibility mismatch '+key)
                        if abs(p.press-gui.engagement(stroke,.37))>1.e-8:
                            raise ValueError('Wrong spring position '+key)
                        visible={k for k,o in p.parts.items() if o.visible_get()}
                        if visible!=p.shown:
                            raise ValueError('Wrong visible set '+key)
                        motion={k:gui.motion(r,.37) for r in stroke['runs'] for k in r['moving']}
                        for k in p.shown:
                            goal=motion.get(k,gui.EYE) @ (gui.matrix(stroke['pose'].get(k)) @ p.poses[mode][k])
                            err=np.abs(np.asarray(goal)-np.asarray(p.parts[k].matrix_world)).max()
                            if not np.isfinite(err) or err>5.e-6:
                                raise ValueError((order,key,j,k,err))
                            peak=max(peak,err)
                            total+=1
                    actions+=1
                p.show(mode,i,result=True,focus=False)
                p.layer.update()
                if p.flex or p.shown!=set(page['done']):
                    raise AssertionError('Wrong result '+key)
        if (pages,actions,paths)!=(size,strokes,legs):
            raise ValueError((order,pages,actions,paths))
        sequences[order]=seq
        print('Verified',order,pages,'steps,',actions,'joint strokes,',paths,'clearance strokes',flush=True)
    if sequences['merge']!=[(k,i,not b) for k,i,b in sequences['split'][::-1]]:
        raise AssertionError('Changeover is not reversible')
    p.use_order('take')
    unpacked=0
    for mode,b in p.books.items():
        if set(b['packets'])!={k for m,k in expected.packets if m==mode}:
            raise AssertionError(('Wrong reverse preparation pages',mode))
        for key,pack in b['packets'].items():
            i=next(i for i,s in enumerate(b['steps']) if s['id']==key)
            original=book[mode]['packets'][key]
            for j,(a,source) in enumerate(zip(pack['actions'],reversed(original['actions']),strict=True)):
                p.show(mode,i,j,prepare=True,focus=False)
                if (a['label']!=source['reverse'] or p.current!=a or not a['inverse']
                        or a['origin']!=len(original['actions'])-j-1 or p.shown!=set(source['shown'])):
                    raise AssertionError('Wrong loose-piece action')
                unpacked+=1
            p.show(mode,i,result=True,prepare=True,focus=False)
            p.layer.update()
            if p.shown!=set(expected.packets[mode,key]['done']):
                raise AssertionError(('Lost loose pieces',mode,key))
            for k in p.shown:
                goal=gui.matrix(original['loose'].get(k)) @ p.poses[mode][k]
                np.testing.assert_allclose(np.asarray(p.parts[k].matrix_world),np.asarray(goal),atol=4.e-6)
    assert unpacked==expected.prepared
    op=bpy.ops.rx78.inspect_fit
    wm=bpy.context.window_manager
    op(kind='merge')
    assert p.page['id']=='A17'
    wm.rx78_book_step='A01'
    op(kind='step',index=1)
    assert p.page['id']=='F12'
    op(kind='step',index=-1)
    assert p.page['id']=='A01'
    wm.rx78_book_step='A16'
    op(kind='cut')
    op(kind='peak')
    t=p.t
    part=p.parts['Armor_31']
    position=np.asarray(part.matrix_world).copy()
    flex=p.press
    op(kind='book')
    assert p.order=='book' and p.reversed and p.index==4 and not p.cutters
    assert abs(p.t+t-1.)<1.e-7 and flex>0 and abs(p.press-flex)<1.e-7
    np.testing.assert_allclose(np.asarray(part.matrix_world),position,atol=1.e-6)
    op(kind='split')
    assert p.page['id']=='M36'
    op(kind='Cockpit')
    wm.rx78_book_step='C06'
    assert len(p.shown)==3
    op(kind='take')
    assert p.page['id']=='C13'
    op(kind='book')
    p.reversed=False
    print('Verified',total,'alternate world matrices and',unpacked,'loose-piece reversals. Max error',peak,'BU')


def test(draft):
    p=gui.start(draft=draft)
    coverage=Coverage(draft)
    rows={}
    if not draft:
        with (ROOT/'references/data/engineering/assembly/GuideCheck.csv').open(encoding='utf-8-sig',newline='') as fp:
            rows={(r['step'],int(r['shot'])):r for r in csv.DictReader(fp)}
        if set(rows)!={(s['id'],i+1) for b in coverage.books.values() for s in b['steps']
                       for i in range(len(s['actions']))}:
            raise AssertionError('Wrong or missing guide probes')
    joints={(j.mode,j.pin+' '+j.male+' '+j.female):j
            for j in chain(CATCHES,bearings('Frame'),bearings('Combined'),[CARRIAGE])}
    masters={k:o.data for k,o in p.parts.items()}
    total=0
    steps=0
    count=0
    vertices_checked=0
    maximum=0.
    for mode in gui.BOOKS.values():
        pages=p.books[mode]['steps']
        for i,(page,ref) in enumerate(zip(pages,coverage.books[mode]['steps'],strict=True)):
            if any(page[k]!=ref[k] for k in ('id','done','pose')):
                raise AssertionError(('Wrong step or final assembly',mode,i))
            for j,(entry,original) in enumerate(zip(page['actions'],ref['actions'],strict=True)):
                if {k:v for k,v in entry.items() if k not in ('mates','access')}!=original:
                    raise AssertionError(('Changed manual shot',mode,i,j))
                p.show(mode,i,j,focus=False)
                p.seek(.37)
                p.layer.update()
                if {k for k,o in p.parts.items() if o.visible_get()}!=set(entry['shown']):
                    raise AssertionError((mode,i,j,'wrong visibility'))
                if not draft:
                    row=rows[page['id'],j+1]
                    probe=np.asarray(row['probe_37'].split(),dtype=float).reshape(-1,3,4)
                    for run,expected in zip(entry['runs'],probe,strict=True):
                        for key in run['moving']:
                            actual=p.parts[key].matrix_world
                            goal=expected @ np.asarray(p.start[key])
                            np.testing.assert_allclose(np.asarray(actual)[:3],goal,rtol=0.,atol=5.e-6)
                            count+=1
                if entry.get('locks'):
                    peak,n=graph_check(p,joints)
                    maximum=max(maximum,peak)
                    vertices_checked+=n
                total+=1
            p.show(mode,i,result=True,focus=False)
            p.layer.update()
            if (p.flex or {k for k,o in p.parts.items() if o.visible_get()}!=set(page['done'])):
                raise ValueError('Incorrect step assembly '+page['id'])
            steps+=1
        for key in p.shown:
            np.testing.assert_allclose(np.asarray(p.parts[key].matrix_world),
                                       np.asarray(p.poses[mode][key]),atol=1.e-6)
        print('Blender',mode,len(p.shown),'installed',flush=True)
    inspect_orders(p,coverage)
    inspect_paths(p,coverage)
    inspect_packets(p,joints,coverage)
    inspect_sections(p,coverage,prepare=True)
    inspect_sections(p,coverage)
    wm=bpy.context.window_manager
    bpy.ops.rx78.inspect_fit(kind='Combined')
    wm.rx78_book_step='M36'
    bpy.ops.rx78.inspect_fit(kind='shot',index=2)
    wm.rx78_fit_percent=42.
    if p.page['id']!='M36' or p.index!=2 or abs(p.t-.42)>1.e-6:
        raise ValueError('Sidebar controls did not select the slide')
    bpy.ops.rx78.inspect_fit(kind='pair')
    bpy.ops.rx78.inspect_fit(kind='mate',index=1)
    bpy.ops.rx78.inspect_fit(kind='cut')
    bpy.ops.rx78.inspect_fit(kind='flip')
    if (p.style!='cut' or not p.flip or len(p.cutters)!=2 or p.which!=1
            or abs(p.t-.42)>1.e-6 or p.shown!={'Cockpit_02_A','Cockpit_02_C'}):
        raise ValueError('Wrong native live section or stroke')
    bpy.ops.rx78.inspect_fit(kind='peak')
    if abs(p.press-.75)>1.e-7:
        raise ValueError('Peak flex did not reach the specified value')
    bpy.ops.rx78.inspect_fit(kind='touch')
    if p.press!=0. or p.t!=0.:
        raise ValueError('Seated stop not restored')
    bpy.ops.rx78.inspect_fit(kind='overview')
    if p.shown!=set(p.current['shown']) or p.cutters:
        raise ValueError('Inspection state survived exit')
    bpy.ops.rx78.inspect_fit(kind='detail')
    wm.rx78_fit_percent=42.
    bpy.ops.rx78.inspect_fit(kind='reverse')
    if abs(wm.rx78_fit_percent-58.)>1.e-4:
        raise ValueError('Reverse changed the slide position')
    bpy.ops.rx78.inspect_fit(kind='seek',index=1)
    if p.t!=0.:
        raise ValueError('Reverse could not reach seated stop')
    bpy.ops.rx78.inspect_fit(kind='result')
    if (not p.result or p.flex or any(o.modifiers or o.data!=masters[k] or not o.data.library
                                      for k,o in p.parts.items())):
        raise ValueError('Preview left a modifier or changed the mesh library')
    print('Verified',steps,'steps,',total,'shots,',count,'world matrices,',vertices_checked,
          'evaluated vertices. Max GN error',maximum,'BU')
    print('Verified',len(masters),'instances,',len(set(masters.values())),'linked meshes, slider and reversal')
    if (steps,total,len(masters),len(set(masters.values())))!=(78,410,126,114):
        raise AssertionError('Review coverage for the new inventory')


if __name__=='__main__':
    test('--draft' in sys.argv)
