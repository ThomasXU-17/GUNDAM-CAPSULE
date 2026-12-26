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


def vertices(mesh):
    points=np.empty(3*len(mesh.vertices),dtype=np.float32)
    mesh.vertices.foreach_get('co',points)
    return points.reshape(-1,3).astype(float)


def graph_check(player, joints):
    """Compare Geometry Nodes vertex by vertex to the native flexure function."""
    motion=player.current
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


def inspect_packets(p,joints):
    n=0
    links=0
    verts=0
    peak=0.
    def world():
        p.layer.update()
        return {k:np.asarray(p.parts[k].matrix_world).copy() for k in p.shown}
    for mode,book in p.books.items():
        for key,page in book['packets'].items():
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
                if set(start)!=set(first) or p.page!=page or p.index!=j:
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
    if n!=47:
        raise AssertionError('Missing preparation actions')
    print('Verified',n,'preparation actions,',links,'continuous placements,',verts,
          'spring vertices. Max error',peak,'BU',flush=True)


def inspect_paths(p):
    count=0
    placements=0
    peak=0.
    p.reversed=False

    def world():
        p.layer.update()
        return {k:np.asarray(p.parts[k].matrix_world).copy() for k in p.shown}

    for mode,book in p.books.items():
        for i,page in enumerate(book['steps']):
            for j,a in enumerate(page['actions']):
                path=a.get('access')
                if not path:
                    continue
                p.show(mode,i,j,focus=False)
                p.seek(0. if path['before'] else 1.)
                anchor=world()
                if abs(p.press)>1.e-8:
                    raise ValueError('Approach would drag a loaded spring')
                bpy.ops.rx78.inspect_fit(kind='phase',index=1)
                if not p.extending or p.flex:
                    raise ValueError('Failed to show the extra stroke')
                p.seek(1. if path['before'] else 0.)
                join=world()
                p.seek(0. if path['before'] else 1.)
                far=world()
                run=path['leg']['runs'][0]
                axis=np.array(run['axis'])*max(run['start'],run['stop'])
                if set(join)!=set(anchor) or set(join)!=set(far):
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
                count+=1
    if count!=100 or peak>=4.e-6:
        raise AssertionError((count,placements,peak))
    print('Verified',count,'approaches,',placements,'placements. Max error',peak,'BU')


def inspect_sections(p,prepare=False):
    """Read the evaluated GN cap, across both sides of each fitted pair."""
    identities={k:o.data for k,o in p.parts.items()}
    links,views,nodes=set(),0,0
    pairs=0
    max_plane=0.
    def sample():
        nonlocal max_plane,nodes
        p.layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        for obj,mod,graph in p.cutters:
            key=obj.name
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
                    pairs+=1
                    p.which=pos
                    p.view('pair',focus=False)
                    p.layer.update()
                    if ({k for k,obj in p.parts.items() if obj.visible_get()}!={pair['a'],pair['b']}
                            or p.shown!={pair['a'],pair['b']}):
                        raise ValueError(('Pair mismatch',mode,index,shot,pos))
                    if 'cut' not in pair:
                        continue
                    p.seek(0. if pair['at']=='start' else 1.)
                    links.add((mode,tuple(pair['cut']['keys']),pair['cut']['family']))
                    for flip in (False,True):
                        p.view('cut',flip=flip,focus=False)
                        sample()
                    if entry.get('cycle'):
                        p.peak()
                        if abs(p.press-max(q for x,q in entry['cycle']))>1.e-7:
                            raise ValueError('Missed peak')
                        sample()
                    views+=1
                p.view('detail',focus=False)
                if p.shown!=set(entry['shown']) or p.cutters:
                    raise ValueError(('Failed to restore',mode,index,shot))
        print(mode,views,'live views so far',flush=True)
    expected=(63,18,32,136) if prepare else (477,98,181,902)
    if (pairs,len(links),views,nodes)!=expected:
        raise ValueError((pairs,len(links),views,nodes))
    print('Verified',pairs,'isolated pairs across all four assemblies')
    print('Verified',views,'cutaways,',nodes,'evaluated caps. Max plane error',max_plane,'BU',flush=True)


def inspect_orders(p):
    """All reverse and conversion strokes must play on the original masters."""
    expected={'take':(78,325,100),'merge':(71,256,83),'split':(71,256,83)}
    book=p.orders['book']
    sequences={}
    total=0
    peak=0.
    for order in expected:
        p.use_order(order)
        seq=[]
        pages=actions=paths=0
        modes=gui.BOOKS.values() if order=='take' else gui.direction(order)
        for mode in modes:
            originals={s['id']:s for s in book[mode]['steps']}
            if order!='take' and pages:
                p.step_by(1,focus=False)
                if p.mode!=mode or p.step!=0:
                    raise ValueError('Missing change of book '+mode)
            for i,page in enumerate(p.books[mode]['steps']):
                key=page['id']
                pages+=1
                for j,a in enumerate(page['actions']):
                    p.show(mode,i,j,focus=False)
                    if order!='take' and p.route_position!=(pages,71):
                        raise AssertionError('Wrong route position')
                    seq.append((key,a['origin'],a['inverse']))
                    original=originals[key]['actions'][a['origin']]
                    if p.current['label']!=original['reverse' if a['inverse'] else 'label']:
                        if key!='C06' or len(p.shown)!=3:
                            raise ValueError('Wrong inverse label '+key)
                    if original.get('access'):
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
                        if p.shown!=set(stroke['shown']):
                            if key!='C06' or p.shown!={'Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R'}:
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
        if (pages,actions,paths)!=expected[order]:
            raise ValueError((order,pages,actions,paths))
        sequences[order]=seq
        print('Verified',order,pages,'steps,',actions,'joint strokes,',paths,'clearance strokes',flush=True)
    if sequences['merge']!=[(k,i,not b) for k,i,b in sequences['split'][::-1]]:
        raise AssertionError('Changeover is not reversible')
    p.use_order('take')
    unpacked=0
    for mode,b in p.books.items():
        for key,pack in b['packets'].items():
            i=next(i for i,s in enumerate(b['steps']) if s['id']==key)
            original=book[mode]['packets'][key]
            for j,a in enumerate(pack['actions']):
                p.show(mode,i,j,prepare=True,focus=False)
                if a['label']!=original['actions'][-j-1]['reverse']:
                    raise AssertionError('Wrong loose-piece action')
                unpacked+=1
            p.show(mode,i,result=True,prepare=True,focus=False)
            p.layer.update()
            for k in p.shown:
                goal=gui.matrix(original['loose'].get(k)) @ p.poses[mode][k]
                np.testing.assert_allclose(np.asarray(p.parts[k].matrix_world),np.asarray(goal),atol=4.e-6)
    assert unpacked==47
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
    rows={}
    if not draft:
        with (ROOT/'references/assembly/GuideCheck.csv').open(encoding='utf-8-sig',newline='') as fp:
            rows={(r['step'],int(r['shot'])):r for r in csv.DictReader(fp)}
    joints={(j.mode,j.pin+' '+j.male+' '+j.female):j
            for j in chain(CATCHES,bearings('Frame'),bearings('Combined'),[CARRIAGE])}
    masters={k:o.data for k,o in p.parts.items()}
    total=0
    steps=0
    count=0
    vertices_checked=0
    maximum=0.
    for mode in gui.BOOKS.values():
        for i,page in enumerate(p.books[mode]['steps']):
            for j,entry in enumerate(page['actions']):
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
    inspect_orders(p)
    inspect_paths(p)
    inspect_packets(p,joints)
    inspect_sections(p,prepare=True)
    inspect_sections(p)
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
    if (steps,total,len(masters),len(set(masters.values())))!=(78,357,123,111):
        raise AssertionError('Review coverage for the new inventory')


if __name__=='__main__':
    test('--draft' in sys.argv)
