"""Inspect the installation on linked master meshes in an unsaved Blender session.

blender --factory-startup --disable-autoexec --python scripts/guide_blender.py -- --step M36
The file is also included in Blender.zip. It needs only the bundled Python.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

import bpy
from bpy.props import EnumProperty, FloatProperty, IntProperty, StringProperty
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[1]
BOOKS = {'M':'Combined','A':'Armor','F':'Frame','C':'Cockpit'}
TITLES = {'Combined':'合体', 'Armor':'外甲', 'Frame':'内构', 'Cockpit':'驾驶舱'}
EYE = Matrix.Identity(4)
PLAYER = None


def data(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))


def digest(path, text=False):
    body=(ROOT/path).read_bytes()
    if text:
        body=body.replace(b'\r\n',b'\n')
    return hashlib.sha256(body).hexdigest()


def matrix(flat):
    if flat is None:
        return EYE.copy()
    return Matrix((flat[:4],flat[4:8],flat[8:12],(0.,0.,0.,1.)))


def travel(run, t):
    return run['start']*(1.-t)+run['stop']*t


def motion(run,t):
    amount=travel(run,t)
    axis=Vector(run['axis'])
    if 'center' not in run:
        return Matrix.Translation(axis*amount)
    angle=math.radians(amount)
    if 'span' in run:
        span,drop=run['span'],run['drop']
        angle=math.atan2(span,drop-amount)-math.atan2(span,drop)
    c=Vector(run['center'])
    m=Matrix.Translation(c) @ Matrix.Rotation(angle,4,axis) @ Matrix.Translation(-c)
    return Matrix.Translation((0.,0.,amount)) @ m if run.get('mobile') else m


def engagement(action, t):
    points=action.get('cycle',())
    if not points:
        return 0.
    distance=travel(action['runs'][0],t)
    for (a,x),(b,y) in zip(points,points[1:]):
        if distance<=b:
            return x+(y-x)*max(0.,(distance-a)/(b-a))
    return 0.


class SpringGraph:
    """Calculate offsets in object space. No shape keys or local mesh copies."""
    def __init__(self,id,rest,locks):
        self.tree=bpy.data.node_groups.new('Fit '+id,'GeometryNodeTree')
        self.tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        self.tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        self.columns={}
        input_node=self.add('NodeGroupInput')
        self.pos=self.add('GeometryNodeInputPosition').outputs[0]
        self.amount=self.add('ShaderNodeValue').outputs[0]
        self.amount.node.label='Engagement'
        delta=None
        for s in locks:
            local=matrix(s['frame']).inverted() @ rest
            result=self.finger(s,local)
            delta=result if delta is None else self.vec('ADD',delta,result)
        offset=self.vec('SCALE',delta,None,None,self.amount)
        displaced=self.add('GeometryNodeSetPosition',(input_node.outputs[0],None,None,offset))
        self.add('NodeGroupOutput',(displaced.outputs[0],))

    def add(self,kind,values=(),op=None):
        node=self.tree.nodes.new(kind)
        if op:
            node.operation=op
        column=0
        for i,value in enumerate(values):
            if value is None:
                continue
            if isinstance(value,bpy.types.NodeSocket):
                self.tree.links.new(value,node.inputs[i])
                column=max(column,round(value.node.location.x/210)+1)
            else:
                node.inputs[i].default_value=value
        node.location=(column*210,-225*self.columns.get(column,0))
        self.columns[column]=self.columns.get(column,0)+1
        return node

    def vec(self,op,*values):
        n=self.add('ShaderNodeVectorMath',values,op)
        return n.outputs[1 if op=='DOT_PRODUCT' else 0]

    def calc(self,op,*values):
        return self.add('ShaderNodeMath',values,op).outputs[0]

    def finger(self,s,local):
        calc,vec=self.calc,self.vec
        def add(a,b):
            return calc('ADD',a,b)
        def multiply(*args):
            term=args[0]
            for arg in args[1:]:
                term=calc('MULTIPLY',term,arg)
            return term
        def scale(v,t):
            return vec('SCALE',v,None,None,t)
        def length2(x,y):
            return add(multiply(x,x),multiply(y,y))
        def above(x,k):
            return calc('GREATER_THAN',x,k)
        def below(x,k):
            return calc('LESS_THAN',x,k)
        def unit(x):
            return calc('MAXIMUM',0.,calc('MINIMUM',1.,x))
        def bend(u):
            return multiply(.5*s['press'],u,u,calc('SUBTRACT',3.,u))
        x,y,z=[add(vec('DOT_PRODUCT',self.pos,tuple(local[i][:3])),local[i][3]) for i in range(3)]
        inv=local.to_3x3().inverted()
        if s['type']=='cup':
            radius=s['radius']
            r=calc('SQRT',length2(x,y))
            active=multiply(above(r,.63*radius),below(r,s['outer']+.003),
                            above(z,-s['depth']-.001),below(z,.67*radius))
            u=unit(calc('DIVIDE',calc('SUBTRACT',.67*radius,z),1.06*radius))
            radial=vec('ADD',scale(inv.col[0],x),scale(inv.col[1],y))
            return scale(radial,calc('DIVIDE',multiply(bend(u),active),r))
        if s['type']=='detent':
            ay=calc('ABSOLUTE',y)
            active=multiply(below(x,-s['low']),above(x,-s['root']),
                            above(ay,s['inner']),below(ay,s['outer']),
                            below(calc('ABSOLUTE',z),s['height']))
            u=unit(calc('DIVIDE',add(s['root'],x),s['root']-s['crest']))
        else:
            active=multiply(below(z,s['end']),below(length2(x,y),s['outer']**2))
            u=unit(calc('DIVIDE',calc('SUBTRACT',z,s['root']),s['crest']-s['root']))
        return scale(inv.col[1],multiply(-1.,calc('SIGN',y),active,bend(u)))


class InspectionCut:
    """A live half-space on the two displayed instances, downstream of their springs."""
    def __init__(self, side):
        mat=bpy.data.materials.new('Section • '+side)
        mat.diffuse_color=(.075,.32,1.,1.) if side=='A' else (1.,.435,.045,1.)
        self.material=mat
        self.tree=bpy.data.node_groups.new('Inspection • '+side,'GeometryNodeTree')
        self.tree.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
        self.tree.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        def node(kind,x,y=0):
            n=self.tree.nodes.new(kind)
            n.location=(x,y)
            return n
        link=self.tree.links.new
        model=node('NodeGroupInput',-210)
        cube=node('GeometryNodeMeshCube',-640,-160)
        cube.inputs['Size'].default_value=(32.,32.,16.)
        mark=node('GeometryNodeStoreNamedAttribute',-430,-160)
        mark.data_type='BOOLEAN'
        mark.domain='FACE'
        mark.inputs['Name'].default_value='rx78_section'
        mark.inputs['Value'].default_value=True
        link(cube.outputs[0],mark.inputs[0])
        pose=node('GeometryNodeTransform',-210,-160)
        link(mark.outputs[0],pose.inputs[0])
        self.position=pose.inputs['Translation']
        self.rotation=pose.inputs['Rotation']
        cut=node('GeometryNodeMeshBoolean',30)
        cut.operation='INTERSECT'
        cut.solver='MANIFOLD'
        link(pose.outputs[0],cut.inputs[1])
        link(model.outputs[0],cut.inputs[1])
        selection=node('GeometryNodeInputNamedAttribute',40,-270)
        selection.data_type='BOOLEAN'
        selection.inputs['Name'].default_value='rx78_section'
        paint=node('GeometryNodeSetMaterial',270)
        paint.inputs['Material'].default_value=mat
        link(cut.outputs[0],paint.inputs[0])
        link(selection.outputs[0],paint.inputs['Selection'])
        link(paint.outputs[0],node('NodeGroupOutput',500).inputs[0])

    def place(self,local):
        self.position.default_value=local.translation
        self.rotation.default_value=local.to_euler()


def add_inspection_data(guide,path,draft):
    folder='cache/' if draft else 'references/data/engineering/assembly/'
    links=data(folder+'Mates.json')
    cuts=data(folder+'Sections.json')
    preparation=data(folder+'Preparation.json')
    swap=data(folder+'Changeover.json')
    files=[path,'manifests/assets.json','configs/guide_notes.json']
    if not draft:
        files.append(folder+'Changeover.csv')
    if swap['draft']!=draft or any(swap['inputs'].get(f)!=digest(f,True) for f in files):
        raise ValueError('Outdated conversion data')
    if (preparation['draft']!=draft or preparation['inputs'].get(path)!=digest(path,True)
            or preparation['inputs'].get('manifests/assets.json')!=digest('manifests/assets.json',True)):
        raise ValueError('Rebuild the assembly preparations')
    if not draft:
        for name in ('Access.csv','Preparation.csv'):
            if preparation['inputs'].get(folder+name)!=digest(folder+name,True):
                raise ValueError('Outdated preparation record '+name)
    if (links['draft']!=draft or cuts['draft']!=draft
            or links['inputs'].get(path)!=digest(path,True)):
        raise ValueError('Missing or outdated guide inspection data')
    for name in ('manifests/assets.json','configs/dimensions.json','configs/mechanisms.json'):
        if cuts['inputs'].get(name)!=digest(name,True):
            raise ValueError('Cut data differs from '+name)
    for mode,chapter in guide['modes'].items():
        sections=cuts['modes'][mode]
        if mode=='Combined':
            # The canopy and hinges briefly return in their original poses.
            sections=sections+[r for r in cuts['modes']['Cockpit'] if 'Cockpit_02_E' in r['keys']]
        chapter['change']=swap['modes'][mode]
        chapter['packets']={p['id']:p for p in preparation['modes'][mode]}
        for page in chapter['steps']:
            for i,shot in enumerate(page['actions'],1):
                entry=preparation['access'][mode].get(page['id']+'.'+str(i))
                if entry:
                    if entry['leg']['shown']!=shot['shown']:
                        raise ValueError('Changing a fixture during an approach')
                    shot['access']=entry
        for step in chapter['steps']+list(chapter['packets'].values()):
            table=([a['mates'] for a in step['actions']] if 'packet' in step else
                   links['modes'][mode][step['id']])
            for shot,pairs in zip(step['actions'],table,strict=True):
                paths={r['path'] for r in shot['runs']}
                for pair in pairs:
                    keys={pair['a'],pair['b']}
                    cut=next((r for r in sections if keys==set(r['keys'])
                              and not paths.isdisjoint(r['paths'])),None)
                    if cut:
                        pair['cut']=cut
                shot['mates']=pairs


def read_sources(draft=False):
    path='cache/Guide.json' if draft else 'references/data/engineering/assembly/Guide.json'
    guide=data(path)
    ass=data('manifests/assets.json')
    lib=digest('assets/Parts.blend')
    if data('manifests/Parts.json')['sha256']!=lib:
        raise ValueError('Wrong master library')
    if not draft:
        for name in ('manifests/assets.json','manifests/Parts.json','configs/dimensions.json',
                     'configs/mechanisms.json','references/data/engineering/assembly/Travel.csv',
                     'references/data/engineering/assembly/Steps.csv','references/data/engineering/assembly/Retention.csv',
                     'references/data/engineering/assembly/Flexures.csv','references/data/engineering/assembly/FlexTravel.csv',
                     'references/data/engineering/assembly/Supports.csv',
                     'references/data/engineering/assembly/Balance.csv','references/data/engineering/assembly/Restraints.csv',
                     'references/data/engineering/assembly/Withdrawals.csv','references/data/engineering/assembly/Airframe.csv'):
            if digest(name,True)!=guide['inputs'][name]:
                raise ValueError('Guide differs from '+name)
        with (ROOT/'references/data/engineering/assembly/GuideCheck.csv').open(encoding='utf-8-sig',newline='') as stream:
            checks=list(csv.DictReader(stream))
        if (len(checks)!=sum(len(s['actions']) for m in guide['modes'].values() for s in m['steps'])
                or {r['guide_sha256'] for r in checks}!={digest(path,True)}
                or any(int(r['unresolved']) for r in checks)):
            raise ValueError('This guide has not passed replay checks')
    for row in ass:
        if row['parts_sha256']!=lib or row['sha256']!=digest('checkpoints/'+row['scene']+'.blend'):
            raise ValueError('Checkpoint mismatch '+row['scene'])
    add_inspection_data(guide,path,draft)
    return guide['modes']


def reverse_action(item):
    """Invert a joint stroke, including the access leg and contact endpoint."""
    result=dict(item,label=item['reverse'],reverse=item['label'],
                runs=[dict(r,start=r['stop'],stop=r['start']) for r in item['runs']],
                mates=[dict(m,at='start' if m['at']=='stop' else 'stop') for m in item['mates']])
    if item.get('access'):
        extra=item['access']
        path=dict(extra,before=not extra['before'],leg=reverse_action(extra['leg']))
        if 'label' in extra:
            path.update(label=extra['reverse'],reverse=extra['label'])
        result['access']=path
    return result


def path_page(page,indices,taking,notes,change):
    actions=[]
    for n in indices[::-1] if taking else indices:
        original=abs(n)-1
        shot=page['actions'][original]
        if n<0:
            # These two moves retain the door hinges. Show only the unit in
            # the hand, just as in the free-air test in changeover.py.
            group={'Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R'}
            side=shot['runs'][0]['moving'][0][-1]
            text=notes['doors'][side]
            shot=dict(shot,label=text[:2],reverse=text[2:],
                      shown=[k for k in shot['shown'] if k in group],
                      pose={k:v for k,v in shot['pose'].items() if k in group},
                      mates=[m for m in shot['mates'] if {m['a'],m['b']}<=group])
            shot.pop('access',None)
        inverse=taking!=(n<0)
        actions.append(dict(reverse_action(shot) if inverse else shot,
                            origin=original,inverse=inverse))
    key=page['id']
    title=notes['titles'][key] if taking else page['title']
    tip=notes['tips'].get(key,notes['defaultTip']['text']) if taking else page['tip']
    if change:
        tip=notes['changeTips'].get(key,tip)
        if key in notes['changeTitles']:
            words=notes['changeTitles'][key]
            title=words[2:] if taking else words[:2]
    return dict(page,title=title,tip=tip,actions=actions,taking=taking,
                done=actions[-1]['shown'] if taking else page['done'])


def compile_orders(books):
    """Reuse the same joint laws, poses and cross sections in every order."""
    notes=data('configs/guide_notes.json')
    orders={'book':books,'take':{},'merge':{},'split':{}}
    for mode,book in books.items():
        for order in ('take','merge','split'):
            change=order!='take'
            taking=not change or (order=='split')==(mode=='Combined')
            steps=[]
            for page in (reversed(book['steps']) if taking else book['steps']):
                name=page['id']
                if change:
                    ids=book['change'].get(name)
                else:
                    skip=notes['bypass'].get(name,[])
                    ids=[i for i in range(1,len(page['actions'])+1)
                         if not any(a<=i<=b for a,b in skip)]
                if ids:
                    steps.append(path_page(page,ids,taking,notes,change))
            packets={}
            if not change:
                for key,p in book['packets'].items():
                    actions=[dict(reverse_action(a),origin=i,inverse=True)
                             for i,a in reversed(list(enumerate(p['actions'])))]
                    packets[key]=dict(p,actions=actions,pose=p['loose'],taking=True,
                                      tip=['在手中托住组件，依次拆回散件。',
                                           'Support the unit and release each fitting in turn.'])
            orders[order][mode]=dict(book,steps=steps,packets=packets)
    return orders


def direction(order):
    if order=='merge':
        return ('Armor','Frame','Cockpit','Combined')
    if order=='split':
        return ('Combined','Cockpit','Frame','Armor')
    return ('Combined',)


def load_parts(scene):
    """Read the actual, unrounded checkpoint transforms. Make one object per instance."""
    library=(ROOT/'assets/Parts.blend').resolve()
    poses,parts={},{}
    for mode in BOOKS.values():
        records=data('manifests/'+mode+'.json')
        with bpy.data.libraries.load(str(ROOT/'checkpoints'/(mode+'.blend')),link=False) as (_,dst):
            dst.objects=[r['name'] for r in records]
        matrices={}
        for info,source in zip(records,dst.objects):
            key=info['id']
            if source is None or source['part_id']!=key or source.parent or source.modifiers:
                raise ValueError('Unexpected instance '+key)
            mesh=source.data
            if (not mesh.library or Path(bpy.path.abspath(mesh.library.filepath)).resolve()!=library
                    or mesh.name!=info['geometry_id']):
                raise ValueError('Disconnected master '+key)
            matrices[key]=source.matrix_basis.copy()
            obj=parts.get(key)
            if obj is None:
                obj=bpy.data.objects.new(key,mesh)
                parts[key]=obj
                obj['part_id']=key
                obj['geometry_id']=mesh.name
                scene.collection.objects.link(obj)
            elif obj.data!=mesh:
                raise ValueError('Multiple meshes for '+key)
        poses[mode]=matrices
        # Only the just-appended temporary object records. Keep linked mesh data.
        bpy.data.batch_remove(dst.objects)
    poses['Combined']['Cockpit_02_E']=poses['Cockpit']['Cockpit_02_E'].copy()
    return poses,parts


class Player:
    def __init__(self,books):
        self.orders=compile_orders(books)
        # Keep enum strings alive while the panel is open, including when
        # switching languages or passing a boundary between booklets.
        self.all_options={key:[
            {m:[(s['id'],s['id']+'  '+s['title'][lang],s['title'][1-lang],i)
                for i,s in enumerate(chapter['steps'])] for m,chapter in chapters.items()}
            for lang in (0,1)] for key,chapters in self.orders.items()}
        self.use_order('book')
        self.scene=bpy.data.scenes.new('RX-78-2  |  Assembly')
        self.scene.unit_settings.system='METRIC'
        self.scene.unit_settings.length_unit='MILLIMETERS'
        scale=data('configs/dimensions.json')
        anchor=scale['references'][scale['anchor']]
        self.scene.unit_settings.scale_length=(scale['sizes'][scale['default_size']]*
                                               anchor['physical_mm']/anchor['reference_bu']/1000.)
        self.poses,self.parts=load_parts(self.scene)
        bpy.context.window.scene=self.scene
        self.layer=self.scene.view_layers[0]
        self.layer.update()
        self.flex=[]
        self.graphs={}
        self.shown=set(self.parts)
        self.mode='Combined'
        self.step=self.index=0
        self.preparing=False
        self.extending=False
        self.english=False
        self.reversed=False
        self.current=None
        self.start={}
        self.which=0
        self.flip=False
        self.cutters=[]
        self.halves=[]
        self.standard=self.style='detail'

    def use_order(self,order):
        self.order=order
        self.books=self.orders[order]
        self.options=self.all_options[order]
        self.reversed=False

    def step_by(self,offset,focus=True):
        step=self.step+offset
        mode=self.mode
        if self.order in ('merge','split') and not 0<=step<len(self.steps):
            modes=direction(self.order)
            pos=modes.index(mode)+offset
            if not 0<=pos<len(modes):
                if pos==len(modes):
                    self.show(self.mode,self.step,result=True,focus=focus)
                return
            mode=modes[pos]
            step=0 if offset>0 else len(self.books[mode]['steps'])-1
            self.reversed=False
        self.show(mode,step%len(self.books[mode]['steps']),focus=focus)

    def booklet(self,focus=True):
        """Return to the printed step at the same joint displacement."""
        if self.order=='book':
            return
        page=self.page
        mode=self.mode
        i=next(n for n,s in enumerate(self.orders['book'][mode]['steps']) if s['id']==page['id'])
        shot=page['actions'][-1 if self.result else self.index]
        inverse=shot['inverse']
        reverse=inverse!=self.reversed
        progress=1.-self.t if inverse else self.t
        self.use_order('book')
        self.reversed=reverse
        self.show(mode,i,shot['origin'],focus=False,prepare=self.preparing,approach=self.extending)
        self.seek(progress)
        if focus:
            self.layer.update()
            self.fit()

    @property
    def route_position(self):
        modes=direction(self.order)
        count=[len(self.books[m]['steps']) for m in modes]
        return sum(count[:modes.index(self.mode)])+self.step+1,sum(count)

    @property
    def steps(self):
        return self.books[self.mode]['steps']

    @property
    def packet(self):
        return self.books[self.mode]['packets'].get(self.steps[self.step]['id'])

    @property
    def page(self):
        return self.packet if self.preparing else self.steps[self.step]

    @property
    def pair(self):
        mates=self.current.get('mates')
        return mates[self.which] if mates else None

    def visibility(self,visible):
        for key in visible ^ self.shown:
            obj=self.parts[key]
            obj.hide_set(key not in visible,view_layer=self.layer)
            obj.hide_render=key not in visible
        self.shown=visible

    def leave_section(self):
        for obj,mod,graph in self.cutters:
            obj.modifiers.remove(mod)
        self.cutters=[]
        self.plane=None

    def view(self,style,*,flip=False,focus=True):
        self.leave_section()
        pair=self.pair
        if style in ('pair','cut') and not pair:
            style='detail'
        if style=='cut' and not pair.get('cut'):
            style='pair'
        self.style=style
        self.flip=flip
        if style in ('pair','cut'):
            self.visibility({pair['a'],pair['b']})
        else:
            self.visibility(set(self.start))
            self.standard=style
        if style=='cut':
            if not self.halves:
                self.halves=[InspectionCut(s) for s in ('A','B')]
            cut=pair['cut']
            anchor=pair['b']
            self.plane=self.start[anchor] @ matrix(cut['local'][anchor])
            self.box=self.plane @ Matrix.Translation((0.,0.,8. if flip else -8.))
            for key,graph in zip(cut['keys'],self.halves):
                obj=self.parts[key]
                mod=obj.modifiers.new('Inspection only','NODES')
                mod.node_group=graph.tree
                mod.show_render=False
                self.cutters.append((obj,mod,graph))
            self.position_cut()
        if focus:
            self.layer.update()
            self.fit()

    def position_cut(self):
        for obj,mod,graph in self.cutters:
            graph.place(obj.matrix_basis.inverted() @ self.box)

    def peak(self):
        cycle=self.current['cycle']
        peak=max(q for x,q in cycle)
        times=[x for x,q in cycle if q==peak]
        distance=(times[0]+times[-1])*.5
        run=self.current['runs'][0]
        self.seek((distance-run['start'])/(run['stop']-run['start']))

    def configure_springs(self):
        for part,mod,graph in self.flex:
            part.modifiers.remove(mod)
        self.flex=[]
        joints={}
        for name in self.current.get('locks',[]):
            j=self.books[self.mode]['springs'][name]
            joints.setdefault(j['id'],[]).append((name,j))
        for key,items in joints.items():
            group=self.mode,tuple(k for k,s in items)
            if group not in self.graphs:
                self.graphs[group]=SpringGraph(key,self.poses[self.mode][key],[s for k,s in items])
            graph=self.graphs[group]
            obj=self.parts[key]
            mod=obj.modifiers.new('Snap fit','NODES')
            mod.node_group=graph.tree
            self.flex.append((obj,mod,graph))

    def show(self,mode,step,index=0,*,result=False,focus=True,prepare=False,approach=False):
        self.leave_section()
        self.preparing=prepare
        self.which=0
        self.flip=False
        self.style=self.standard
        self.mode=mode
        self.step=step
        self.index=index
        self.result=result
        self.current=self.page['actions'][index]
        if result:
            if self.page.get('taking') and not prepare:
                end=self.page['actions'][-1]
                self.current={k:end[k] for k in ('shown','runs','pose','view')}
            else:
                self.current={'shown':self.page['done'],'runs':[],'pose':self.page['pose'],'view':'front'}
        self.extending=approach
        if approach:
            if 'access' not in self.current:
                raise ValueError('This action has no additional approach')
            self.current=self.current['access']['leg']
        self.configure_springs()
        visible=set(self.current['shown'])
        self.visibility(visible)
        self.start={k:matrix(self.current['pose'].get(k)) @ self.poses[mode][k] for k in visible}
        for key,m in self.start.items():
            self.parts[key].matrix_world=m
        self.seek(1. if self.reversed or result else 0.)
        if focus:
            self.layer.update()
            self.fit()

    def seek(self,t):
        self.t=max(0.,min(1.,t))
        for run in self.current['runs']:
            m=motion(run,self.t)
            for key in run['moving']:
                self.parts[key].matrix_world=m @ self.start[key]
        self.press=engagement(self.current,self.t)
        for part,mod,graph in self.flex:
            graph.amount.default_value=self.press
        self.position_cut()

    def framing(self):
        if self.style=='cut':
            # Aim at the same bearing surface as the web player.
            look=self.plane.to_3x3() @ Vector((.16,.19,-1. if self.flip else 1.))
            rotation=(-look).to_track_quat('-Z','Y')
            centre=rotation.inverted() @ self.plane.translation
            radius=Vector((.57,.42,.5))*self.pair['cut']['width']
            return rotation,centre-radius,centre+radius
        look=Vector(self.books[self.mode]['views'][self.current['view']])
        rotation=(-look).to_track_quat('-Z','Y')
        frame=rotation.inverted().to_matrix()
        points=[]
        detail=[]
        runs={k:r for r in self.current['runs'] for k in r['moving']}
        focus=set(self.current.get('focus',()))
        for k in sorted(self.shown):
            base=self.start[k]
            bounds=[Vector(c) for c in self.parts[k].bound_box]
            op=runs.get(k)
            n=1 if not op or 'center' not in op else max(8,math.ceil(abs(op['stop']-op['start'])/12))
            matrices=[base] if not op else [motion(op,i/n) @ base for i in range(n+1)]
            for m in matrices:
                current=[frame @ (m @ p) for p in bounds]
                points.extend(current)
                if k in focus or op:
                    detail.extend(current)

        def limits(points):
            return (Vector(tuple(map(min,zip(*points)))),Vector(tuple(map(max,zip(*points)))))
        low,high=limits(points)
        if self.style=='detail' and detail:
            lo,hi=limits(detail)
            centre=(lo+hi)*.5
            # Keep enough neighbouring structure to identify the socket.
            pad,minimum=(1.14,.23) if focus else (1.42,.39)
            for i in range(2):
                span=high[i]-low[i]
                width=max(minimum*span,pad*(hi[i]-lo[i]))
                if width<span:
                    low[i]=max(low[i],min(high[i]-width,centre[i]-.5*width))
                    high[i]=low[i]+width
        return rotation,low,high

    def fit(self):
        if bpy.app.background:
            return
        rotation,low,high=self.framing()
        for area in bpy.context.screen.areas:
            if area.type!='VIEW_3D':
                continue
            space=area.spaces.active
            region=space.region_3d
            window=next(r for r in area.regions if r.type=='WINDOW')
            if min(window.width,window.height)<80:
                continue
            # Use the actual overlapping regions, accounting for DPI, the
            # user's N-panel width and layouts where panels do not overlap.
            left=bottom=0.
            right,top=float(window.width),float(window.height)
            for r in area.regions:
                if min(r.width,r.height)<3:
                    continue
                if r.type=='UI' and space.show_region_ui:
                    right=min(right,r.x-window.x)
                elif r.type=='TOOLS' and space.show_region_toolbar:
                    left=max(left,r.x+r.width-window.x)
                elif r.type in ('HEADER','TOOL_HEADER'):
                    y=r.y-window.y
                    if y<window.height/2:
                        bottom=max(bottom,y+r.height)
                    else:
                        top=min(top,y)
            width=max(96.,right-left)
            height=max(96.,top-bottom)
            region.view_rotation=rotation
            region.view_perspective='ORTHO'
            region.view_location=rotation @ ((low+high)*.5)
            region.view_distance=max(.25,*(high-low))
            region.update()
            # In ortho the matrix gives an exact linear scale in pixels/BU.
            # Shift the orbit centre so that the complete stroke, including
            # the open wings, stays inside the usable part of the viewport.
            sx=abs(region.window_matrix[0][0])*window.width/2
            sy=abs(region.window_matrix[1][1])*window.height/2
            if sx>0. and sy>0.:
                size=high-low
                zoom=1.105*max(sx*size.x/width,sy*size.y/height)
                x=(window.width-left-right)*.5*zoom/sx
                y=(window.height-top-bottom)*.5*zoom/sy
                region.view_distance*=zoom
                region.view_location+=rotation @ Vector((x,y,0.))
            region.update()
            area.tag_redraw()

def is_inspecting(context):
    return (PLAYER is not None and getattr(context,'scene',None) is not None
            and context.scene.get('rx78_fit_view') and context.scene==PLAYER.scene)


def step_choices(self,context):
    if not PLAYER:
        return []
    return PLAYER.options[int(PLAYER.english)][PLAYER.mode]


def set_step(self,index):
    if is_inspecting(bpy.context) and 0<=index<len(PLAYER.steps):
        PLAYER.show(PLAYER.mode,index)


def set_percent(self,value):
    if is_inspecting(bpy.context) and not PLAYER.result:
        PLAYER.seek(1.-value/100. if PLAYER.reversed else value/100.)


def percent(self):
    if not PLAYER:
        return 0.
    return 100.*(1.-PLAYER.t if PLAYER.reversed and not PLAYER.result else PLAYER.t)


class RX78_OT_guide(bpy.types.Operator):
    bl_idname='rx78.inspect_fit'
    bl_label='Inspect assembly'
    bl_options={'INTERNAL'}
    kind:StringProperty()
    index:IntProperty()

    @classmethod
    def poll(cls,context):
        return bool(is_inspecting(context) and context.mode=='OBJECT')

    def execute(self,context):
        p=PLAYER
        command=self.kind
        if command in BOOKS.values():
            p.reversed=False
            p.show(command,0)
        elif command=='step':
            p.step_by(self.index)
        elif command=='book':
            p.booklet()
        elif command in ('take','merge','split'):
            p.use_order(command)
            p.show(p.mode if command=='take' else direction(command)[0],0)
        elif command=='prepare' and p.packet:
            p.reversed=False
            p.show(p.mode,p.step,prepare=not p.preparing)
        elif command=='phase' and not p.result and 'access' in p.page['actions'][p.index]:
            if p.extending!=bool(self.index):
                p.show(p.mode,p.step,p.index,approach=bool(self.index))
        elif command=='shot':
            p.show(p.mode,p.step,self.index,prepare=p.preparing)
        elif command=='seek':
            p.seek(float(self.index) if not p.reversed else 1.-float(self.index))
        elif command=='result':
            p.show(p.mode,p.step,result=True,prepare=p.preparing)
        elif command=='focus':
            p.fit()
        elif command in ('detail','overview','pair','cut'):
            p.view(p.standard if command==p.style and command in ('pair','cut') else command)
        elif command=='flip':
            p.view('cut',flip=not p.flip)
        elif command=='mate':
            p.which=(p.which+self.index)%len(p.current['mates'])
            p.view('cut' if p.style=='cut' else 'pair',flip=p.flip)
        elif command=='touch':
            p.seek(0. if p.pair['at']=='start' else 1.)
        elif command=='peak':
            p.peak()
        elif command=='language':
            p.english=not p.english
        elif command=='reverse':
            if p.result:
                p.show(p.mode,p.step,len(p.page['actions'])-1,prepare=p.preparing)
                p.seek(1.)
                p.reversed=True
            else:
                p.reversed=not p.reversed
        context.view_layer.update()
        for area in context.screen.areas:
            if area.type=='VIEW_3D':
                area.tag_redraw()
        return {'FINISHED'}


class RX78_PT_guide(bpy.types.Panel):
    bl_label='RX-78-2   /   Installation'
    bl_idname='RX78_PT_guide'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='RX-78-2'

    @classmethod
    def poll(cls,context):
        return bool(is_inspecting(context))

    def draw(self,context):
        p=PLAYER
        ui=self.layout
        ui.enabled=context.mode=='OBJECT'
        def tr(zh,en):
            return en if p.english else zh
        def btn(parent,label,command,index=0,active=False,icon='NONE'):
            b=parent.operator('rx78.inspect_fit',text=label,icon=icon,depress=active)
            b.kind=command
            b.index=index
        def paragraph(parent,text):
            import unicodedata
            line=''
            width=0
            limit=max(18,int((context.region.width-50)/max(6,7*context.preferences.system.ui_scale)))
            for word in (text.split(' ') if p.english else text):
                if p.english:
                    word+=' '
                cost=sum(2 if unicodedata.east_asian_width(x) in ('W','F','A') else 1 for x in word)
                if width+cost>limit and line:
                    parent.label(text=line)
                    line=''
                    width=0
                line+=word
                width+=cost
            if line:
                parent.label(text=line)
        r=ui.row(align=True)
        btn(r,tr('English','中文'),'language')
        btn(r,tr('取景','Fit view'),'focus',icon='VIEWZOOM')
        r=ui.row(align=True)
        btn(r,tr('动作局部','Detail'),'detail',active=p.style=='detail')
        btn(r,tr('全貌','Full view'),'overview',active=p.style=='overview')
        for pair in (('Combined','Armor'),('Frame','Cockpit')):
            r=ui.row(align=True)
            for mode in pair:
                btn(r,tr(TITLES[mode],mode),mode,active=p.mode==mode)
        r=ui.row(align=True)
        btn(r,tr('原册','Booklet'),'book',active=p.order=='book')
        btn(r,tr('拆卸顺序','Disassemble'),'take',active=p.order=='take')
        r=ui.row(align=True)
        btn(r,tr('三套 → 合体','To bust'),'merge',active=p.order=='merge')
        btn(r,tr('合体 → 三套','To kits'),'split',active=p.order=='split')
        if p.order in ('merge','split'):
            pos,total=p.route_position
            cue=tr('拆开','Remove') if p.page.get('taking') else tr('组装','Fit')
            ui.label(text=f"{pos} / {total}    {cue}   {tr(TITLES[p.mode],p.mode)}",icon='SORTTIME')
        ui.prop(context.window_manager,'rx78_book_step',text='')
        if p.packet:
            title=p.packet['title'][int(p.english)]
            task=tr('拆回散件  ','Separate  ') if p.order=='take' else tr('散件预装  ','Preassemble  ')
            caption=tr('返回 ','Back to ')+p.page['id'] if p.preparing else task+title
            btn(ui,caption,'prepare',active=p.preparing,icon='MOD_BUILD')
        r=ui.row(align=True)
        btn(r,tr('上一步','Prev.'),'step',-1,icon='TRIA_LEFT')
        btn(r,tr('下一步','Next'),'step',1,icon='TRIA_RIGHT')
        r=ui.row(align=True)
        btn(r,tr('反向','Reverse'),'reverse',active=p.reversed,icon='ARROW_LEFTRIGHT')
        btn(r,tr('完成状态','Result'),'result',active=p.result,icon='CHECKMARK')
        if not p.result:
            item=p.current
            panel=ui.box()
            if item.get('bench'):
                panel.label(text=tr('另取组件或调整摆放','Reposition the subassembly'),icon='ORIENTATION_VIEW')
            path=p.page['actions'][p.index].get('access')
            cue=item
            if path:
                before=path['before']!=p.reversed
                r=panel.row(align=True)
                joint=tr('接口动作','Joint')
                for n,extra in enumerate([before,not before],1):
                    title=(tr('移近','Approach') if before else tr('移出','Clear')) if extra else joint
                    btn(r,str(n)+'  '+title,'phase',int(extra),active=p.extending==extra)
                if not p.extending and path.get('label'):
                    cue=path
            paragraph(panel,cue['reverse' if p.reversed else 'label'][int(p.english)])
            panel.prop(context.window_manager,'rx78_fit_percent',slider=True,text=tr('行程','Travel'))
            r=panel.row(align=True)
            btn(r,tr('起点','Start'),'seek',0)
            family=p.pair.get('cut',{}).get('family') if p.style in ('pair','cut') else None
            sync={'belly':tr('上销让位','Upper catch'), 'key':tr('前扣让位','Front catch')}.get(family)
            if item.get('cycle'):
                btn(r,sync or tr('最大让位','Peak flex'),'peak')
            btn(r,tr('终点','End'),'seek',1)
            run=item['runs'][0]
            value=travel(run,p.t)
            if 'reading' in run:
                offset,factor=run['reading']
                value=offset+value*factor
            label=(f'{value:.1f}°' if run['unit']=='deg' else
                   f'{value*self.scene_scale(p):.2f} mm')
            if p.flex:
                locks=[p.books[p.mode]['springs'][k] for k in item['locks']]
                selected=next((j for j in locks if p.pair and
                               {j['id'],j['mate']}=={p.pair['a'],p.pair['b']}),None)
                if selected or len(locks)==1:
                    d=(selected or locks[0])['press']*p.press*self.scene_scale(p)
                    label+=('   '+sync+' ≈ ' if sync else tr('   让位约 ','   Flex ≈ '))+f'{d:.3f} mm'
                else:
                    label+=tr('   让位 ','   Flex ')+f'{100*p.press:.1f}%'
            panel.label(text=label,icon='DRIVER_DISTANCE')
            if p.style in ('pair','cut'):
                panel.label(text=p.pair['a'],icon='ORIENTATION_VIEW')
                panel.label(text=p.pair['b'],icon='MESH_DATA')
            else:
                for run in item['runs']:
                    key=run['moving'][0]
                    others=len(run['moving'])-1
                    panel.label(text=key+(f'   + {others}' if others else ''),icon='MESH_DATA')
            if p.pair:
                pair=p.pair
                cut=pair.get('cut')
                keys=cut['keys'] if cut else (pair['a'],pair['b'])
                ids=' ↔ '.join(k[0]+k[k.index('_')+1:] for k in keys)
                n=len(item['mates'])
                r=panel.row(align=True)
                if n>1:
                    btn(r,'','mate',-1,icon='TRIA_LEFT')
                r.label(text=f'{p.which+1}/{n}   '+ids)
                if n>1:
                    btn(r,'','mate',1,icon='TRIA_RIGHT')
                r=panel.row(align=True)
                btn(r,tr('只看两件','Pair'),'pair',active=p.style=='pair')
                btn(r,tr('对合端','Contact'),'touch')
                if cut:
                    btn(r,tr('剖切','Cut'),'cut',active=p.style=='cut')
                if p.style=='cut':
                    btn(panel,tr('查看另一侧','Flip side'),'flip',active=p.flip)
        else:
            ui.label(text=tr('当前显示 ','Shown ')+str(len(p.shown)),icon='CHECKMARK')
        ui.label(text=(task+p.page['title'][int(p.english)] if p.preparing else tr('分解动作','Actions')))
        col=ui.column(align=True)
        for i,item in enumerate(p.page['actions']):
            title=item['reverse' if p.reversed else 'label'][int(p.english)]
            btn(col,f'{i+1:02d}    '+title,'shot',i,active=i==p.index and not p.result)
        tips=ui.box().column(align=True)
        tips.label(text=tr('说明书 • 第 ','Manual • p. ')+p.page['pages']+tr(' 页',''))
        paragraph(tips,p.page['tip'][int(p.english)])
        ui.label(text=tr('几何演示，未实物试装','Nominal geometry, no print test'),icon='INFO')

    @staticmethod
    def scene_scale(player):
        return 1000.*player.scene.unit_settings.scale_length


def register():
    for cls in (RX78_OT_guide,RX78_PT_guide):
        old=getattr(bpy.types,cls.__name__,None)
        if old:
            bpy.utils.unregister_class(old)
        bpy.utils.register_class(cls)
    wm=bpy.types.WindowManager
    wm.rx78_book_step=EnumProperty(name='Step',items=step_choices,
                                  get=lambda self:PLAYER.step,set=set_step,options={'SKIP_SAVE'})
    wm.rx78_fit_percent=FloatProperty(name='Position',min=0.,max=100.,precision=2,step=10,
                                     subtype='PERCENTAGE',get=percent,set=set_percent,options={'SKIP_SAVE'})


def workspace():
    for area in bpy.context.screen.areas:
        if area.type!='VIEW_3D':
            continue
        space=area.spaces.active
        space.show_region_ui=True
        space.overlay.show_floor=space.overlay.show_axis_x=space.overlay.show_axis_y=False
        space.overlay.show_cursor=False
        space.shading.type='SOLID'
        space.shading.color_type='MATERIAL'
        space.shading.show_cavity=True
        space.shading.cavity_type='BOTH'
        if not bpy.app.background:
            def activate(area=area):
                try:
                    region=next(r for r in area.regions if r.type=='UI')
                    if hasattr(region,'active_panel_category'):
                        region.active_panel_category='RX-78-2'
                    area.tag_redraw()
                except (StopIteration,AttributeError,ReferenceError,RuntimeError):
                    pass
                if PLAYER and is_inspecting(bpy.context):
                    PLAYER.fit()
            bpy.app.timers.register(activate,first_interval=.6)


def start(step=None,shot=1,draft=False,pair=None,cut=False,prepare=False,approach=False,order='book'):
    global PLAYER
    if bpy.data.filepath or bpy.data.is_dirty:
        raise RuntimeError('Start a fresh inspection with blender --factory-startup -P scripts/guide_blender.py')
    books=read_sources(draft)
    if not bpy.app.background and bpy.context.preferences.view.show_splash:
        # In a factory-startup inspector the splash would hide the parts.
        # Restore the in-memory preference after Blender has finished startup.
        bpy.context.preferences.view.show_splash=False
        def restore_splash():
            bpy.context.preferences.view.show_splash=True
        bpy.app.timers.register(restore_splash,first_interval=2.5)
    PLAYER=Player(books)
    PLAYER.use_order(order)
    mode=BOOKS[step[0]] if step else direction(order)[0]
    chapter=PLAYER.books[mode]
    steps=chapter['steps']
    if step:
        index=next((n for n,s in enumerate(steps) if s['id']==step),None)
        if index is None:
            raise ValueError(f'{step} is not used in the selected route')
    else:
        index=len(steps)-1 if order=='book' else 0
    page=chapter['packets'].get(step) if prepare else steps[index]
    if not page or not 1<=shot<=len(page['actions']):
        raise ValueError('Invalid preparation step or action')
    PLAYER.scene['rx78_fit_view']=True
    register()
    workspace()
    PLAYER.show(mode,index,shot-1,result=step is None and order=='book',prepare=prepare,approach=approach)
    if cut or pair is not None:
        which=(1 if pair is None else pair)-1
        if not 0<=which<len(PLAYER.current.get('mates',())):
            raise ValueError('Choose a matching pair in the selected step and action')
        PLAYER.which=which
        if cut and not PLAYER.pair.get('cut'):
            raise ValueError('No cutaway at the selected matching pair')
        PLAYER.seek(0. if PLAYER.pair['at']=='start' else 1.)
        PLAYER.view('cut' if cut else 'pair')
    print('RX-78-2 inspection ready. In the 3D viewport press N and choose RX-78-2.',flush=True)
    return PLAYER


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--step',help='A01-A17, F01-F12, C01-C13, M01-M36')
    parser.add_argument('--shot',type=int,default=1)
    parser.add_argument('--prepare',action='store_true',help='Build the packet for the selected step from loose parts')
    parser.add_argument('--approach',action='store_true',help='Open the extra travel to or from a clear position')
    parser.add_argument('--pair',type=int,help='Isolate this pair, counted from 1')
    parser.add_argument('--cut',action='store_true',help='Section the selected pair')
    order=parser.add_mutually_exclusive_group()
    order.add_argument('--take',dest='order',action='store_const',const='take',help='Disassemble this booklet')
    order.add_argument('--merge',dest='order',action='store_const',const='merge',help='Move three kits into one bust')
    order.add_argument('--split',dest='order',action='store_const',const='split',help='Return the bust to three kits')
    parser.set_defaults(order='book')
    parser.add_argument('--draft',action='store_true')
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    start(args.step,args.shot,args.draft,args.pair,args.cut,args.prepare,args.approach,args.order)
