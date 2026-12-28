"""Compile the bilingual installation guide from the mechanical path registry.

One action is a segment of one or more measured paths. Angles and translations
are in Blender's world datum. No GLB coordinates, video keyframes or duplicate
rest meshes live in the script. Exported matrices are row-major, Z up.
"""
import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

from assembly_review import (
    ROOT, OUT, Hinge, Joint, Slide, Compression, assemble, releases, routes, write_table,
)
from actuators import BraceTravel
from carriage import Carriage
from removal import reverse_caption
from motion_check import parameters, fixture_spec, brace_spec
from saddle import Cup
from snap_motion import ramp
from guide_table import action_table
import placements
import numpy as np


def read_table(name):
    with (OUT / (name+'.csv')).open(encoding='utf-8-sig', newline='') as file:
        return list(csv.DictReader(file))


def short(name):
    kit, rest = name.split('_', 1)
    return kit[0]+rest


def ids(value):
    if isinstance(value, str):
        return {dict(A='Armor_', F='Frame_', C='Cockpit_')[s[0]]+s[1:] for s in value.split()}
    return set(value)


def packed(matrix):
    return np.round(matrix[:3, :], 11).reshape(-1).tolist()


def transform(op, amount):
    if isinstance(op, Hinge):
        return placements.at(op.center, op.center,
                             placements.turn(op.axis, math.radians(amount*op.sign)))
    if isinstance(op, Joint):
        return op.matrix(amount)
    if isinstance(op, Slide):
        pre = transform(*op.initial) if op.initial else np.eye(4)
        return placements.translate(*(np.array(op.direction)*amount)) @ pre
    if isinstance(op, BraceTravel):
        rot = op.joint.matrix(op.angle(amount))
        return placements.translate(z=amount) @ rot if op.mobile else rot
    raise TypeError(op)


def axis_data(op):
    if isinstance(op, BraceTravel):
        return dict(**axis_data(op.joint), span=op.span, drop=op.drop, mobile=op.mobile)
    if isinstance(op, Hinge):
        return dict(center=op.center, axis=[op.sign if j==op.axis else 0 for j in range(3)])
    if isinstance(op, Joint):
        return dict(center=op.center, axis=op.direction)
    if isinstance(op, Slide):
        return dict(axis=op.direction)
    raise TypeError(op)


def spring_data(j):
    p = j.shape
    common = dict(id=j.male, mate=j.female, frame=packed(j.world), press=p.press)
    if isinstance(p, Cup):
        return dict(**common, type='cup', radius=p.radius, outer=p.outer, depth=p.depth)
    if isinstance(p, Carriage):
        return dict(**common, type='detent', low=p.back-.046, root=p.root, crest=p.crest,
                    inner=p.outside-p.beam_wall-.002, outer=p.reach+p.barb+.002,
                    height=p.rib_half_height-.003)
    return dict(**common, type='pin', root=p.flex_start,
                crest=p.flex_end, end=p.end+.0001, outer=p.radius+p.lip+.003)


EYE = np.eye(4)
SEAT = placements.cockpit('Combined')['Cockpit_02_A']


def show_pose(poses):
    return {k:packed(v) for k,v in sorted(poses.items()) if not np.allclose(v,EYE,atol=1.e-9)}


def range_signature(entry):
    _, _, unit, moving, fixed, offsets, motion = entry
    return dict(covered='True', unit=unit, moving=' '.join(sorted(moving)),
                fixed=' '.join(sorted(fixed)), maximum=format(max(offsets),'.12g'),
                brace=brace_spec(motion), fixtures=fixture_spec(motion), **parameters(motion))


class Guide:
    """Resolve references, carry non-home poses forward, and filter future parts."""
    def __init__(self, mode, groups, steps, paths):
        self.mode, self.groups, self.steps, self.paths = mode, groups, steps, paths
        self.history = {}
        self.current = None
        self.state = {}
        self.book = []
        self.springs = {}
        self.used = set()
        self.visible = set()

    def begin(self, code, title, zh, en, base='', view='front'):
        self.finish()
        step = self.steps[code]
        if step['mode'] != self.mode or code in self.history:
            raise ValueError(code)
        self.code = code
        self.view = view
        self.visible = set()
        self.state = {key:m for parent in step['join'].split()
                      for key,m in self.history[parent].items()}
        self.state.update({key:EYE for key in ids(base)})
        self.current = dict(id=code, title=[step['label'],title], tip=[zh,en],
                            pages=step['pages'], add=step['parts'].split(),
                            join=step['join'].split(), actions=[])
        self.book.append(self.current)

    def finish(self):
        if self.current is None:
            return
        code = self.code
        final = self.groups[code]
        if not self.current['actions'] or not final <= set(self.state):
            raise ValueError((code,'missing at end',final-self.state.keys()))
        # A stowed extra can carry over for one step without being counted.
        if set(self.state)-final != ids({'C01':'C02_B C02_G','M07':'C02_E C02_C C02_D'}.get(code,'')):
            raise ValueError((code,'unexpected',self.state.keys()-final))
        if code=='M20':
            # The free rail on the bench has not yet been seated over the
            # left post. Use the exact separation checked by mechanism_check.
            _,_,_,rails,_,offsets,slide = self.paths[self.mode]['close left frame']
            for key in rails:
                self.state[key] = transform(slide,max(offsets))
        self.history[code] = dict(self.state)
        # Keep the pre-fitted console and walls visible between C01/C02
        # and M07/M08. The list of newly assigned parts remains in 'add'.
        self.current.update(done=sorted(self.state), pose=show_pose(self.state))
        if set(self.state)-final:
            self.current['temporary']=sorted(set(self.state)-final)
        self.current = None

    def play(self, path, zh, en, view=None, *, base='', out=False, bounds=None, hide='',
             drop=False, cut=False, game=False, group='', carry='', focus='', omit='', free_linkage=False):
        """One shot. A cut repositions a subassembly on a separate work surface.

        Repositioning between shots is never turned into an unchecked motion.
        Multiple paths in a shot share an identical displacement parameter.
        """
        mode = self.mode
        requests = path.split('|')
        records = []
        for name in requests:
            origin = 'Cockpit' if name.startswith('C:') else mode
            rec = self.paths[origin][name.removeprefix('C:')]
            if isinstance(rec[-1],Compression):
                raise ValueError('The release is driven by its corresponding insertion')
            self.used.add((origin,rec[1]))
            records.append((origin, rec))
        self.state.update({key:EYE for key in ids(base)})
        active, fixed, strokes, locks = set(), set(), [], []
        setup = {}
        stationary = {}
        profiles = []
        for source, (code, name, unit, moving, targets, offsets, op) in records:
            moving = moving - ids(omit)
            if not moving or not ids(omit)<=self.paths[source][name][3]:
                raise ValueError('Unknown omitted part '+omit)
            if active & moving:
                raise ValueError(name+' has repeated moving parts')
            limit = max(offsets)
            if bounds is not None:
                start, stop = bounds
            else:
                start, stop = (0.,limit) if out else (limit,0.)
            if min(start,stop)<0 or max(start,stop)>limit+1.e-9 or start==stop:
                raise ValueError((name,start,stop,limit))
            law = axis_data(op)
            # Cockpit saves its two belly doors already open. Show the
            # physical angle from closed when engaging the service notch.
            if name.startswith(('index leaf ','access door ')):
                law['reading']=[90,1 if name.startswith('index leaf ') else -1]
            moving_pose = {k:EYE for k in moving}
            holds = {}
            if isinstance(op,(Slide,Joint)):
                for keys,pose,t in op.setup:
                    for k in keys:
                        moving_pose[k] = transform(pose,t) @ moving_pose[k]
                if isinstance(op,Slide) and op.initial:
                    for k in moving_pose:
                        moving_pose[k] = transform(*op.initial) @ moving_pose[k]
                for keys,pose,t in ((op.stationary,) if op.stationary else ()) + op.fixtures:
                    for k in keys:
                        holds[k] = transform(pose,t) @ holds.get(k,EYE)
            # M07 and M08 reuse the flight deck. Translate its measured
            # trajectories into the combined frame before the walls turn.
            if source!=mode:
                if source!='Cockpit' or self.code not in ('M07','M08') or releases(op):
                    raise ValueError('Only the unlatched flight deck is transferred')
                if 'center' in law:
                    law['center'] = placements.point(SEAT,law['center']).tolist()
                poses = placements.cockpit('Combined')
                for k in moving|targets:
                    base_pose = SEAT if k!='Cockpit_02_E' else EYE
                    offset = np.linalg.inv(poses.get(k,base_pose))
                    if k in moving:
                        moving_pose[k] = SEAT @ moving_pose[k] @ offset
                    else:
                        holds[k] = SEAT @ holds.get(k,EYE) @ offset
            for release in releases(op):
                # At M16 the free strut is shortened on the bench. The foot
                # only flexes later as it actually encounters the plinth.
                if free_linkage:
                    if release.female!='Cockpit_01' or release.male not in moving:
                        raise ValueError('Unexpected free catch '+name)
                    continue
                key = release.pin+' '+release.male+' '+release.female
                self.springs[key] = spring_data(release)
                locks.append(key)
                profiles.append(ramp(release))
            stationary.update(holds)
            setup.update(moving_pose)
            active.update(moving)
            fixed.update(targets)
            strokes.append(dict(source=code, path=name, moving=sorted(moving), unit=unit,
                                start=start, stop=stop, **law))
        # Carry the previous shot's non-neutral pose if the current operation
        # is an independent motion, e.g. the opposite arm is still open.
        visible = (fixed & self.state.keys() | ids(carry)) - ids(hide) | active
        if free_linkage:
            if (self.code!='M16' or not out or len(strokes)!=3 or len(active)!=3 or
                    not active<=self.state.keys() or locks or hide or carry or
                    not all(r['path'].startswith('brace ') for r in strokes)):
                raise ValueError('Invalid free strut '+path)
            visible=active
        elif len(visible-active)==0 or not visible-active <= self.state.keys():
            raise ValueError((self.code,path,'missing reference',visible-active))
        start_poses, end_poses = {}, {}
        for k in visible-active:
            start_poses[k] = end_poses[k] = stationary.get(k,self.state[k])
        for run,(_,entry) in zip(strokes, records):
            op = entry[-1]
            if isinstance(op,Slide):
                op = Slide(tuple(run['axis']))
            elif isinstance(op,(Joint,Hinge)):
                op = Joint(tuple(run['center']),tuple(run['axis']))
            for k in run['moving']:
                start_poses[k] = transform(op,run['start']) @ setup[k]
                end_poses[k] = transform(op,run['stop']) @ setup[k]
        mismatch = {k for k in visible & self.visible if k in self.state and
                    not np.allclose(self.state[k],start_poses[k],atol=2.e-8)}
        if mismatch and not cut:
            raise ValueError((self.code, path, 'unexpected reposition', sorted(mismatch)))
        payload = dict(label=[zh,en], reverse=reverse_caption(strokes[0]), view=view or self.view, runs=strokes,
                       shown=sorted(visible), pose=show_pose({**start_poses,**setup}))
        if locks:
            payload['locks'] = sorted(set(locks))
            if any(p!=profiles[0] for p in profiles):
                raise ValueError('Incompatible simultaneous catches')
            sweep = {tuple(sorted((r['start'],r['stop']))) for r in strokes}
            if len(sweep)!=1 or min(sweep)[0]!=0. or min(sweep)[1]<profiles[0][-1][0]:
                raise ValueError((self.code,path,'insufficient release distance',sweep))
            payload['cycle'] = profiles[0]
        if free_linkage:
            payload['free'] = True
        if game:
            payload['demo'] = True
        if cut:
            payload['bench'] = True
        if focus:
            chosen = ids(focus)
            if not chosen <= visible:
                raise ValueError((self.code,focus,chosen-visible))
            payload['focus'] = sorted(chosen)
        if group:
            payload['group'] = group
        self.current['actions'].append(payload)
        self.visible = visible
        self.state.update(end_poses)
        if drop:
            for k in active:
                self.state.pop(k)

def fingerprint():
    """Invalidate the guide when model, sequence or motion evidence changes."""
    names = ['manifests/assets.json','manifests/Parts.json','configs/mechanisms.json',
             'configs/model.json','configs/dimensions.json','scripts/assembly_review.py',
             'scripts/placements.py','scripts/insertions.py','scripts/actuators.py','scripts/cradle.py',
             'scripts/hinges.py','scripts/head_display.py','scripts/helmet_links.py','scripts/retainers.py','scripts/saddle.py',
             'scripts/carriage.py','scripts/lift_off.py',
             'references/data/engineering/assembly/Steps.csv','references/data/engineering/assembly/Travel.csv',
             'references/data/engineering/assembly/Retention.csv','references/data/engineering/assembly/Flexures.csv',
             'references/data/engineering/assembly/FlexTravel.csv','scripts/flex_check.py',
             'references/data/engineering/assembly/Supports.csv','references/data/engineering/assembly/Balance.csv','scripts/support_check.py',
             'references/data/engineering/assembly/Restraints.csv','references/data/engineering/assembly/Withdrawals.csv',
             'references/data/engineering/assembly/Airframe.csv','scripts/restraint_check.py',
             'scripts/installation.py','scripts/guide_table.py','scripts/guide_plan.py','scripts/removal.py','scripts/guide_check.py','scripts/guide_ranges.py','scripts/handoffs.py',
             'scripts/motion_check.py','scripts/mechanism_check.py','scripts/snap_motion.py']
    return {name:hashlib.sha256((ROOT/name).read_bytes().replace(b'\r\n',b'\n')).hexdigest()
            for name in names}


def compile_guide(draft=False, select=None):
    from guide_plan import chapters, VIEWS
    rows = read_table('Steps')
    indexed = {r['step']:r for r in rows}
    evidence = {} if draft else {(r['mode'],r['path']):r for r in read_table('Travel')}
    groups, paths = {}, defaultdict(dict)
    result = {}
    for mode in placements.MODEL['modes']:
        subset = [s for s in rows if s['mode']==mode]
        if draft:
            g = {}
            for s in subset:
                g[s['step']] = set(s['parts'].split()).union(*(g[k] for k in s['join'].split()))
        else:
            manifest = json.loads((ROOT/'manifests'/(mode+'.json')).read_text(encoding='utf-8-sig'))
            g,_ = assemble(mode,subset,dict(parts=manifest,pairs=[],surface_only=[]))
        groups[mode] = g
        for entry in routes(mode,g):
            name = entry[1]
            if name in paths[mode]:
                raise ValueError('Ambiguous path '+name)
            paths[mode][name] = entry
            if not draft:
                match = evidence[mode,name]
                if (match['step']!=entry[0] or int(match['intervals'])<1 or
                        any(match[k]!=v for k,v in range_signature(entry).items())):
                    raise ValueError(f'Recheck path {mode} {name}')
    for mode in select or placements.MODEL['modes']:
        guide = Guide(mode,groups[mode],indexed,paths)
        chapters[mode](guide)
        guide.finish()
        if list(guide.history)!=list(groups[mode]):
            raise ValueError('Missing or misplaced step in '+mode)
        if guide.book[-1]['pose']:
            raise ValueError('Not at home in '+mode)
        for page in guide.book:
            for action in page['actions']:
                if action['view'] not in VIEWS:
                    raise ValueError(f"Unknown camera in {page['id']}")
        result[mode] = dict(steps=guide.book, springs=guide.springs, views=VIEWS)
        print(mode, len(guide.book),'steps,',sum(len(s['actions']) for s in guide.book),'actions,',
              len(guide.used),'paths,',len(guide.springs),'springs')
    return dict(inputs={} if draft else fingerprint(),modes=result)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--draft',action='store_true',help='Write an unchecked working copy under cache.')
    args = parser.parse_args()
    out = ROOT/'cache/Guide.json' if args.draft else OUT/'Guide.json'
    data = compile_guide(args.draft)
    out.write_text(json.dumps(data,allow_nan=False,ensure_ascii=False,separators=(',',':'))+'\n',
                   encoding='utf-8',newline='\n')
    if not args.draft:
        write_table('Actions.csv',list(action_table(data)))
    print(out)
