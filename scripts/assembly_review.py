"""Map the print audit to the manual's subassemblies and sample rigid motions.

Run verify.py in Blender first. Only the generated CSVs in
references/data/engineering/assembly and the ignored print_audit cache are written.
"""
import sys

# insertions, actuators and hinges import the path types by module name.
# Running this file directly must expose those same classes to isinstance.
if __name__ == '__main__':
    sys.modules['assembly_review'] = sys.modules[__name__]

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
import csv
import json
import math

import print_audit as audit
import placements
from retainers import CATCHES, Catch, latch, squeezed
from carriage import CARRIAGE
from print_audit import np
from solid_check import clusters, required_interfaces

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'references/data/engineering/assembly'


def write_table(filename, rows):
    with (OUT / filename).open('w', encoding='utf-8-sig', newline='') as stream:
        fields=list(rows[0]) if rows else [
            'mode','step','pages','label','status','a','b','step_a','step_b',
            'intersection_BU3','pct_smaller']
        writer = csv.DictWriter(stream, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def assemble(mode, steps, doc):
    """Each step consumes its inputs. A pair belongs to their first common assembly."""
    active, groups, introduced, together = {}, {}, {}, {}
    for row in steps:
        step = row['step']
        if step in groups:
            raise ValueError(f'Duplicate step {step}')
        group = set()
        for previous in row['join'].split():
            group.update(active.pop(previous))
        for part in row['parts'].split():
            if part in introduced:
                raise ValueError(f'Duplicate part {part} at {step}')
            introduced[part] = step
            group.add(part)
        if not group:
            raise ValueError(f'Empty assembly at {step}')
        groups[step] = active[step] = group
        for pair in combinations(sorted(group), 2):
            together.setdefault(pair, row)
    manifest = json.loads((ROOT / 'manifests' / f'{mode}.json').read_text(encoding='utf-8-sig'))
    expected = {p['id'] for p in manifest if p['installed']}
    scanned = {p['id'] for p in doc['parts'] if p['installed']}
    if len(active) != 1 or expected != scanned or expected != set(introduced):
        raise ValueError((mode, active.keys(), expected ^ scanned, expected ^ set(introduced)))
    contacts = []
    for pair in doc['pairs'] + [dict(a=a, b=b) for a, b in doc['surface_only']]:
        a, b = pair['a'], pair['b']
        stage = together[tuple(sorted((a, b)))]
        solid = 'intersection' in pair
        contacts.append(dict(mode=mode, step=stage['step'], pages=stage['pages'],
                             label=stage['label'], status='volume' if solid else 'surface_review',
                             a=a, b=b, step_a=introduced[a], step_b=introduced[b],
                             intersection_BU3=format(pair['intersection'], '.10g') if solid else '',
                             pct_smaller=format(pair['pct_smaller'], '.10g') if solid else ''))
    order = {s['step']: i for i, s in enumerate(steps)}
    contacts.sort(key=lambda p: order[p['step']])
    print(mode, len(expected), 'installed;', Counter(p['status'] for p in contacts), flush=True)
    return groups, contacts


@dataclass(frozen=True)
class Hinge:
    """A rotation in degrees about one fixed, signed world axis."""
    center: tuple
    axis: int = 0
    sign: int = 1

    def __call__(self, body, value):
        angles = [0., 0., 0.]
        angles[self.axis] = self.sign * value
        return body.translate(tuple(-x for x in self.center)).rotate(angles).translate(self.center)

    def speed(self, points):
        r = points - self.center
        r[:, self.axis] = 0.
        return float(np.linalg.norm(r, axis=1).max()) * math.pi / 180 * abs(self.sign)


@dataclass(frozen=True)
class Joint:
    """Rotation about a datum in a tilted subassembly."""
    center: tuple
    direction: tuple
    stationary: tuple = ()
    fixtures: tuple = ()
    setup: tuple = ()
    release: Catch = None

    def __post_init__(self):
        if not math.isclose(math.hypot(*self.direction),1.,abs_tol=1.e-8):
            raise ValueError('Rotation axis must be a unit vector')

    def matrix(self, value):
        v=np.asarray(self.direction)
        arc=math.radians(value)
        r=np.eye(4)
        x,y,z=v
        k=np.array([[0.,-z,y],[z,0.,-x],[-y,x,0.]])
        r[:3,:3]+=math.sin(arc)*k+(1.-math.cos(arc))*(k @ k)
        return placements.at(self.center,self.center,r)

    def __call__(self,body,value):
        return body.transform(self.matrix(value)[:3])

    def speed(self,points):
        tangent=np.cross(points-self.center,self.direction)
        return float(np.linalg.norm(tangent,axis=1).max())*math.pi/180.


@dataclass(frozen=True)
class Slide:
    """A linear stroke, optionally after a fixed rotation (the landing strut)."""
    direction: tuple
    initial: tuple = ()
    # Some strokes occur after another subassembly has reached its stop.
    # Store (part IDs, hinge, angle) explicitly to reproduce that state.
    stationary: tuple = ()
    release: Catch = None
    fixtures: tuple = ()
    # Initial poses within the moving assembly, e.g. the first M09
    # longeron waiting on the end of the pin, or both chest flaps raised.
    setup: tuple = ()

    def __call__(self, body, value):
        if self.initial:
            hinge, angle = self.initial
            body = hinge(body, angle)
        return body.translate(tuple(value * d for d in self.direction))

    def speed(self, points):
        return math.hypot(*self.direction)


@dataclass(frozen=True)
class Compression:
    """Clearance at the socket as a split end closes, before the slide."""
    catch: Catch

    def __call__(self, body, value):
        return squeezed(body,self.catch,value)

    def speed(self, points):
        return self.catch.shape.press


def releases(motion):
    if not isinstance(motion,(Slide,Joint)) or not motion.release:
        return ()
    return motion.release if isinstance(motion.release,tuple) else (motion.release,)


def prepared(key,motion,part):
    for release in releases(motion):
        if key==release.male:
            part=squeezed(part,release)
    if isinstance(motion,(Slide,Joint)):
        for keys,op,value in motion.setup:
            if key in keys:
                part=op(part,value)
    return part


def verify_route(moving,fixed,motion):
    if isinstance(motion,(Slide,Joint)):
        for keys,op,value in motion.setup:
            if (not keys or not set(keys)<=moving or not isinstance(op,(Hinge,Joint,Slide))
                    or not math.isfinite(value)):
                raise ValueError('Invalid pose within moving assembly')
        for release in releases(motion):
            if release.male not in moving|fixed or release.female not in moving|fixed:
                raise ValueError('Missing release member in slide')
    if not moving or not fixed or moving & fixed:
        raise ValueError('A motion needs two disjoint groups')


def obstacles(fixed, motion, body):
    targets={k:prepared(k,motion,body(k)) for k in sorted(fixed)}
    if isinstance(motion,(Slide,Joint)) and motion.stationary:
        keys,hinge,angle=motion.stationary
        if not keys or not set(keys)<=set(fixed) or not isinstance(hinge,(Hinge,Joint)):
            raise ValueError('Invalid stationary group in motion setup')
        for key in keys:
            targets[key]=hinge(targets[key],angle)
    if isinstance(motion,(Slide,Joint)):
        for keys,op,value in motion.fixtures:
            if (not keys or not set(keys)<=set(fixed) or not isinstance(op,(Hinge,Joint,Slide))
                    or not math.isfinite(value)):
                raise ValueError('Invalid fixture for insertion')
            for key in keys:
                targets[key]=op(targets[key],value)
    return targets


def operands(mode, step, groups):
    """C01 and the transfer from C02 show the scope, console and clear lens.

    Their later inventory assignments do not change. The scope is a spare
    after removal and the console/lens enter the parts count once at C02.
    """
    if mode=='Cockpit' and step in ('C01','C02'):
        return groups[step]|{'Cockpit_02_F','Cockpit_02_B','Cockpit_02_G'}
    return groups[step]


def routes(mode, g):
    """Carry the open A01 arms until both side shells swing shut."""
    from dataclasses import replace
    from helmet_links import mount,ANGLE
    for step,name,unit,moving,fixed,offsets,op in raw_routes(mode,g):
        if ('M25'<=step<='M32' and 'Armor_01_D' in fixed and isinstance(op,(Joint,Slide))
                and not name.startswith('side swing')):
            from nape_register import NAPE_FINAL
            matrix=placements.head(mode)
            down=Joint(tuple(placements.point(matrix,NAPE_FINAL)),tuple(-matrix[:3,0]))
            op=replace(op,fixtures=(*op.fixtures,(('Armor_01_D',),down,90.)))
        if (('M26'<=step<='M31' or 'A02'<=step<='A05')
                and isinstance(op,(Joint,Slide))):
            holds=[]
            for s,side in placements.SIDES:
                keys=tuple(sorted({'Armor_01_Arm_'+side,'Armor_01_'+side}&fixed))
                if keys:
                    t=placements.head(mode)
                    pivot=Joint(tuple(placements.point(t,mount(s))),tuple(s*t[:3,2]))
                    holds.append((keys,pivot,ANGLE))
            if holds:
                op=replace(op,fixtures=(*op.fixtures,*holds))
        yield step,name,unit,moving,fixed,offsets,op


def raw_routes(mode, g):
    """Offsets from the seated pose. Limits are chosen for the model."""
    def samples(limit):
        return sorted({i/80 for i in range(1+int(limit*80))} | {limit} |
                      {i/1000 for i in range(1+min(75,int(limit*1000)))})
    from retainers import DESIGN
    leaf_angle=DESIGN['lift_off']['leaf']['release_deg']
    vertical = samples(1.5)[::-1]
    angles = sorted({i/10 for i in range(51)} | {i for i in range(91)} |
                    {90-i/10 for i in range(51)})

    from insertions import straight_samples, manual_routes, cabin_routes
    if mode in ('Cockpit','Combined'):
        yield from cabin_routes(mode,g,samples)
    yield from manual_routes(mode,g,angles,samples)
    for step,name,parts,blockers,d,length,stationary in straight_samples(mode,g):
        catch=(latch(step,name[-1]) if step=='C09' or name.startswith('ear A08_') else None)
        yield (step,name,'BU',parts,blockers,sorted(set(samples(length))|{length}),
               Slide(tuple(d),stationary=stationary or (),release=catch))

    if mode=='Combined':
        yield ('M08','release seat lock','ratio',{CARRIAGE.male},set(CARRIAGE.mates),
               [x/16 for x in range(17)],Compression(CARRIAGE))
    if mode in ('Frame','Combined'):
        from saddle import bearings
        import actuators
        yield from actuators.routes(mode,g,samples)
        yield from actuators.leg_routes(mode,g,samples)
        for socket in bearings(mode):
            tag=socket.female
            yield (socket.step,'spread '+tag,'ratio',{socket.male},{tag},
                   [x/16 for x in range(17)],Compression(socket))
            guide=g[socket.step]-{tag} if socket.pin=='small' else {socket.male}
            yield (socket.step,'ball coupling '+tag,'BU',{tag},guide,
                   samples(.4),Slide((0,0,-1),release=socket))

    for catch in CATCHES:
        if catch.mode!=mode:
            continue
        label=catch.pin+' '+catch.male
        yield (catch.step,'compress '+label,'ratio',{catch.male},{catch.female},
               [x/16 for x in range(17)],Compression(catch))
        if catch.step in ('A10','M02','M06'):
            lift=catch.step=='M06'
            yield (catch.step,'torso up' if lift else 'brace up','BU',
                   g['M04'] if lift else {'Armor_11','Armor_11_Ram'},
                   g['M05'] if lift else {'Armor_05'},samples(.675 if lift else .65),
                   Slide((0,0,1),release=catch))
        if catch.step=='M16':
            yield ('M16','foot push '+catch.male,'BU',{catch.male},{catch.female},
                   samples(.4),Slide((0,0,1),release=catch))

    if mode in ('Armor', 'Frame', 'Combined'):
        step, head, body = {'Armor': ('A17', 'A09', 'A16'), 'Frame': ('F12', 'F11', 'F06'),
                            'Combined': ('M36', 'M35', 'M23')}[mode]
        locks=tuple(c for c in CATCHES if c.step==step)
        yield step, 'head +Z', 'BU', g[head], g[body], vertical, Slide((0, 0, 1),release=locks)
    if mode in ('Armor','Combined'):
        solo = mode == 'Armor'
        from insertions import collar_routes
        yield from collar_routes(mode,g,samples)
        yield ('A13' if solo else 'M13','spoiler','BU',{'Armor_34'},{'Armor_28'},
               samples(.8),Slide((0,-1,0),release=next(c for c in CATCHES if c.mode==mode and c.pin=='spoiler')))
        from hinges import face_routes
        yield from face_routes(mode,g,angles,samples)
        from head_display import paths as fitted_helmet
        yield from fitted_helmet(mode,g,angles,samples)
        h = placements.head(mode)[:3, :3]
        forward = Slide(tuple(-h[:, 1]))
        up = Slide(tuple(h[:, 2]))
        key = {'Armor_12'}
        crest = g['A09'] - g['A07'] if solo else g['M34']
        yield 'A09' if solo else 'M34', 'key local +Z', 'BU', key, crest-key, samples(.5), up
        if solo:
            yield 'A05','brow local -Y','BU',{'Armor_22'},g['A04'],vertical,forward
            yield 'A09','crest local -Y','BU',crest,g['A07'],vertical,forward
            bridge=tuple(j for j in CATCHES if j.pin.startswith('bridge_'))
            yield 'A16','front bridge -Y','BU',{'Armor_31'},g['A16']-{'Armor_31'},samples(.8),Slide((0,-1,0),release=bridge)
        for sign,side in placements.SIDES:
            out = Slide((sign,0,0))
            cannon = {'Armor_10' if sign>0 else 'Armor_09'}
            # The shaft socket, ear and antenna stay installed. Only the thin
            # removable surround is on the bench during barrel insertion.
            socket = g['M30']-cannon-{'Frame_08_Rim' if sign>0 else 'Frame_07_Rim'} if not solo else set()
            yield ('A05' if solo else 'M30'),f'barrel {side} outward','BU',cannon, (
                g['A05']-cannon if solo else socket),samples(.65),out
            if solo:
                pin = {'Armor_07_'+side}
                rail = {'Armor_33' if sign>0 else 'Armor_32'}
                yield 'A14',f'pin {side} outward','BU',pin,g['A13'],samples(1.),Slide(out.direction,release=latch('A14',side))
                yield 'A16',f'rail {side} off pin','BU',rail,pin,samples(.425),Slide(out.direction,release=latch('A16',side))
    if mode in ('Frame','Combined'):
        # First check each telescoping pair in isolation. Shaft and cylinder
        # swap roles between layouts. The casing's local Z points away from the rod.
        poses = placements.frame(mode)
        solo = mode=='Frame'
        for sign,side in placements.SIDES:
            for shaft,tube,step in (
                ('16',('18_' if solo else '21_')+side,'F03' if solo else 'M16'),
                ('17_Front','19' if sign>0 else '20','F05' if solo else 'M19'),
                ('17_Rear',('21_' if solo else '18_')+side,'F05' if solo else 'M19')):
                a,b='Frame_'+shaft+'_'+side,'Frame_'+tube
                axis=poses[b][:3,2]
                if not np.allclose(poses[a][:3,2],axis,atol=1.e-9):
                    raise ValueError('Non-axial actuator pair '+a+' '+b)
                pieces={b}
                if step=='F05' and tube.startswith('21'):
                    pieces.update({'Frame_21_Foot_'+side,'Frame_01_'+side})
                guides=g[step]-pieces if step=='F05' else {a}
                yield step,f'tube {tube} off {shaft} {side}', 'BU',pieces,guides,samples(1.),Slide(tuple(axis))
            if solo:
                yield 'F05',f'foot disk {side} -Z','BU',{'Frame_01_'+side}, {
                    'Frame_21_Foot_'+side},samples(.45),Slide((0,0,-1),release=latch('F05',side))
    if mode == 'Cockpit':
        # Estimate the upright pose by aligning the wheel axle and the top block.
        angle = math.degrees(math.atan2(.513, 1.24 - .305))
        upright = Hinge((0, 1.362, .52 + .305))
        yield 'C12', 'upright +Z', 'BU', g['C11'], g['C10'], samples(.4)[::-1], Slide((0,0,1), (upright,angle))
        yield 'C12', 'tilt +RX', 'deg', g['C11'], g['C10'], [angle]+[i/4 for i in range(115,-1,-1)], upright
        yield 'C13', 'airframe +Z', 'BU', g['C09'], g['C12'], vertical, Slide((0, 0, 1))
        # The two bottom leaves move before installation on the strut.
        yield ('C01','canopy lift','BU',{'Cockpit_02_E'},g['C01']-{'Cockpit_02_E'},
               samples(.9),Slide((0,0,1),(Hinge((0,-.246,3.981),sign=-1),90.)))
        for side,sign in (('L',1),('R',-1)):
            close=Hinge((-sign*.365,1.875,1.712),1,-sign)
            leaf={f'Cockpit_17_Door_{side}'}
            past=Hinge(close.center,1,sign)
            yield ('C06',f'fit leaf {side}','BU',leaf,{'Cockpit_17'},
                   samples(.65),Slide((0,0,-1),initial=(past,leaf_angle-90.)))
            yield ('C06',f'index leaf {side}','deg',leaf,{'Cockpit_17'},
                   [x/4. for x in range(4*(leaf_angle-90)+1)],past)
            yield 'C13',f'access door {side}', 'deg', leaf, g['C09']-leaf, angles, close
            wheel={f'Cockpit_24_{side}'}
            yield 'C11',f'wheel {side} outward','BU',wheel,g['C11']-wheel, (
                samples(.2)), Slide((sign,0,0),release=latch('C11',side))
            yield 'C12',f'wheel {side} rotation','deg',wheel,g['C12']-wheel,range(0,361,2),(
                Hinge((0,1.362,.825)))
        canopy={'Cockpit_02_E'}
        hinge=Hinge((0,-.246,3.981),sign=-1)
        # The uninstalled scope is stored separately in the Blender file.
        # Reproduce its installed location relative to the seat in M07.
        datum=placements.cockpit('Combined')
        pose=np.linalg.inv(datum['Cockpit_02_A']) @ datum['Cockpit_02_F']
        if not np.allclose(pose[:3,:3],np.eye(3)):
            raise ValueError('Stowed gunsight requires a rotated fixture')
        stored={'Cockpit_02_F'}
        dist=float(np.linalg.norm(pose[:3,3]))
        initial=((tuple(stored),Slide(tuple(pose[:3,3]/dist)),dist),)
        pre=operands(mode,'C01',g)
        yield ('C01','uncover sight','deg',canopy,pre-canopy,angles,
               Joint(hinge.center,(-1,0,0),fixtures=initial))
        yield ('C01','remove sight','BU',stored,pre-stored,samples(.72),
               Slide((0,0,1),stationary=(tuple(canopy),hinge,90.),setup=initial))
        yield 'C02','test cover','deg',canopy,g['C02']-canopy,angles,hinge
        # Transfer to M08. The transparent cap comes off before the
        # two walls rotate. Use the actual stowed scope and fitted panel.
        kit=g['C02']|stored
        yield ('C02','unclip for transfer','BU',canopy,kit-canopy,samples(.9),
               Slide((0,0,1),(hinge,90.),fixtures=initial))
        yield ('C02','slide for transfer','BU',{'Cockpit_02_B','Cockpit_02_G','Cockpit_09'},
               g['C01']|stored,samples(1.25),
               Slide((0,-1,0),stationary=(tuple(canopy),hinge,90.),fixtures=initial))
        catch=next(c for c in CATCHES if c.pin=='canopy_lock')
        operating=Joint(hinge.center,(-1,0,0),release=catch)
        yield 'C03','close canopy','deg',canopy,g['C03']-canopy,angles,operating
        yield 'C09','canopy -RX','deg',canopy,g['C09']-canopy,angles,operating
        yield 'C13','installed canopy -RX','deg',canopy,g['C13']-canopy,angles,operating
        for side in ('L','R'):
            wheel={f'Cockpit_24_{side}'}
            yield 'C13',f'installed wheel {side} rotation','deg',wheel,g['C13']-wheel,(
                range(0,361,2)),Hinge((0,1.362,.825))
    if mode != 'Combined':
        return
    yield 'M08', 'seat -Y', 'BU', g['M07'], g['M08'] - g['M07'], samples(CARRIAGE.stroke), Slide((0, -1, 0),release=CARRIAGE)
    # hatch() rotates the local X pin at (0,.054,-.257) by -90 degrees about X.
    # Side covers rest at their 90 degree limit while the door closes.
    door=Hinge((0, -2.925 - .257, 4.251 - .054),sign=-1)
    center = g['M12'] | {'Armor_28', 'Armor_34'}
    leaves={'Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R'}
    yield ('M13','chest hinge forward','BU',leaves,{'Armor_28','Armor_34'},
           samples(.85),Slide((0,-1,0),(door,90.)))
    from hinges import FLAP, FLAP_ANGLE
    stage=[(tuple(sorted(leaves)),door,90.)]
    for s,side in placements.SIDES:
        cover,rail=(('Cockpit_04','Cockpit_12') if s>0 else ('Cockpit_03','Cockpit_11'))
        axis=tuple(placements.cockpit(mode)[cover][:3,2])
        leaf={'Cockpit_17_Door_'+side}
        leaf_hinge=Hinge((s*.365,-3.192,3.496),2,s)
        yield 'M13','hinge leaf '+side,'BU',leaf,{'Cockpit_17'},samples(.65),(
            Slide((0,-1,0),initial=(leaf_hinge,leaf_angle)))
        yield 'M13','shut leaf '+side,'deg',leaf,leaves-leaf,angles+list(range(91,leaf_angle+1)),leaf_hinge
        yield 'M13','guard '+side,'BU',{rail},{cover},samples(.72),Slide(axis)
        swing=Hinge((s*FLAP[0],*FLAP[1:]),1,-s)
        flap={cover,rail}
        stage.append((tuple(sorted(flap)),swing,FLAP_ANGLE))
        yield ('M13','fit flap '+side,'BU',flap,g['M13']-flap,samples(.83),
               Slide((s,0,0),(swing,FLAP_ANGLE),fixtures=(stage[0],)))
        yield 'M14','swing flap '+side,'deg',flap,g['M14']-flap,angles,swing
    yield ('M14','chest down','BU',g['M13'],g['M12'],samples(1.35),
           Slide((0,0,1),setup=tuple(stage)))
    yield ('M14','door -RX','deg',leaves,g['M14']-leaves,angles[::-1],
           Joint(door.center,(-1,0,0),fixtures=tuple(stage[1:])))
    # Recheck in the finished machine with side panels, braces and head
    # present. Open the door first. The reverse sequence uses the same arcs.
    yield 'M36','installed door -RX','deg',leaves,g['M36']-leaves,angles,door
    yield 'M36','installed seat -Y door open','BU',g['M07'],g['M36']-g['M07'],(
        samples(CARRIAGE.stroke)),Slide((0,-1,0),release=CARRIAGE,stationary=(tuple(sorted(leaves)),door,90.))
    for side, sign in [('L', 1), ('R', -1)]:
        pair = {f'Armor_07_{side}', f'Frame_01_{side}'}
        yield 'M23', f'shoulder {side} outward','BU',pair,g['M21'],vertical,Slide((sign,0,0),release=latch('M23',side))
        rotor={f'Frame_01_{side}'}
        yield 'M22',f'rotor {side} outward','BU',rotor,pair-rotor,vertical,Slide((sign,0,0),release=latch('M22',side))
        spindle=Hinge((0,0,4.12))
        yield 'M23',f'rotor {side} rotation','deg',rotor,g['M23']-rotor,range(0,361,2),spindle
        yield 'M36',f'installed rotor {side} rotation','deg',rotor,g['M36']-rotor,(
            range(0,361,2)),spindle
    settings = json.loads((ROOT / 'configs/model.json').read_text(encoding='utf-8-sig'))
    pitch = math.radians(settings['head_pitch_deg'][mode])
    yield 'M35', 'crest local -Y', 'BU', g['M34'], g['M33'], vertical, (
        Slide((0, -math.cos(pitch), -math.sin(pitch))))


def sample(mode, groups, doc):
    volumes = {p['id']: p['solid_volume'] for p in doc['parts']}
    solids = {}

    def body(key):
        if key not in solids:
            with np.load(audit.CACHE / mode / (key + '.npz')) as z:
                _, components = audit.inspect_arrays(z['xyz'], z['triangles'], z['crossings'])
            solid = audit.union(components)
            if solid is None or not math.isclose(solid.volume(), volumes[key], abs_tol=1.e-9):
                raise ValueError(f'Invalid solid for {mode} {key}')
            solids[key] = solid
        return solids[key]

    rows = []
    for step, name, unit, moving, fixed, offsets, transform in routes(mode, groups):
        if not moving or not fixed or moving & fixed or not (moving | fixed) <= operands(mode,step,groups):
            raise ValueError((mode, step, name))
        verify_route(moving,fixed,transform)
        targets = obstacles(fixed,transform,body)
        bodies={k:prepared(k,transform,body(k)) for k in moving}
        bounds = {b: obj.bounding_box() for b,obj in targets.items()}
        for offset in offsets:
            hits = []
            for a in sorted(moving):
                moved = transform(bodies[a], offset)
                box = moved.bounding_box()
                for b, target in bounds.items():
                    if any(box[d+3] <= target[d] or target[d+3] <= box[d] for d in range(3)):
                        continue
                    # Containment can be a volume hit even with separated surfaces.
                    inside = (all(box[d]>=target[d] and box[d+3]<=target[d+3] for d in range(3))
                              or all(box[d]<=target[d] and box[d+3]>=target[d+3] for d in range(3)))
                    if not inside and moved.min_gap(targets[b],.0001) > .00001:
                        continue
                    volume = audit.collision(moved, targets[b])
                    if volume > 1.e-10:
                        hits.append((volume, a, b))
            hits.sort(reverse=True)
            if offset == 0 and name != 'upright +Z':
                expected = {frozenset([p['a'], p['b']]) for p in doc['pairs']
                            if (p['a'] in moving and p['b'] in fixed)
                            or (p['b'] in moving and p['a'] in fixed)}
                actual = {frozenset([a, b]) for v, a, b in hits}
                if expected != actual:
                    raise ValueError((mode, name, 'final pose', expected ^ actual))
            rows.append(dict(mode=mode, step=step, path=name, offset=format(offset, '.8g'),
                             unit=unit, moving_count=len(moving), fixed_count=len(fixed),
                             hit_count=len(hits), max_pair_BU3=format(hits[0][0], '.10g') if hits else '0',
                             moving_fixed_BU3=' | '.join(f'{a}/{b} {v:.9g}' for v, a, b in hits)))
    return rows


def check_steps(mode, groups, clearance):
    # C04, M10, M20 and M22 prepare two independent modules.
    # The last two rail joints of M20 are not engaged until M21. Their
    # open-state separation is also checked against the actual meshes.
    for step, ids in groups.items():
        graph={part:set() for part in ids}
        for a,b,gap in clearance['contacts']:
            if step=='M20':
                free={'Armor_30','Armor_33'}
                if (a in free)!=(b in free):
                    continue
            if a in ids and b in ids:
                graph[a].add(b)
                graph[b].add(a)
        components=clusters(graph)
        expected=2 if step in {'C04','M10','M20','M22'} else 1
        yield dict(mode=mode,step=step,installed=len(ids),
                   expected_groups=expected,groups=len(components),
                   passed=len(components)==expected,
                   modules=' | '.join(' '.join(c) for c in components) if len(components)>1 else '')


def separation(mode, groups, clearance):
    """Witness directions for suspected missing connections, using even open islands.

    A positive projected distance proves separation. A zero lower bound is
    inconclusive. Oblique axes were selected from the baseline convex hulls.
    """
    checks = {
        'Armor': [
            ('A16', 'Armor_32', 'Armor_07_R', (0, 1, 0)),
            ('A16', 'Armor_33', 'Armor_07_L', (0, 1, 0)),
        ],
        'Combined': [
            ('M04', 'Armor_24', 'Cockpit_22_R', (0, 0, 1)),
            ('M04', 'Armor_25', 'Cockpit_22_L', (0, 0, 1)),
            ('M08', 'Cockpit_02_C', 'Cockpit_14', (0, 1, 0)),
            ('M08', 'Cockpit_02_D', 'Cockpit_14', (0, 1, 0)),
            ('M25', 'Armor_01_Frame', 'Armor_02_A', (0, 0, 1)),
            ('M30', 'Armor_09', 'Frame_07', (.1053, .6112, -.7845)),
            ('M30', 'Armor_10', 'Frame_08', (-.1053, .6112, -.7845)),
        ],
    }
    for step, a, b, axis in checks.get(mode, []):
        if not {a, b} <= groups[step]:
            raise ValueError((mode, step, a, b))
        normal = np.array(axis) / np.linalg.norm(axis)
        with np.load(audit.CACHE / mode / (a + '.npz')) as z:
            high = (z['xyz'] @ normal).max()
        with np.load(audit.CACHE / mode / (b + '.npz')) as z:
            low = (z['xyz'] @ normal).min()
        gap=next((d for i,j,d in clearance['contacts'] if {i,j}=={a,b}),None)
        yield dict(mode=mode, step=step, a=a, b=b, axis=' '.join(map(str, axis)),
                   gap_BU='' if gap is None else format(gap,'.10g'), near=gap is not None,
                   max_a_BU=format(high, '.10g'), min_b_BU=format(low, '.10g'),
                   lower_bound_BU=format(max(0, low - high), '.10g'))


def main():
    with (OUT / 'Steps.csv').open(encoding='utf-8-sig', newline='') as stream:
        steps = list(csv.DictReader(stream))
    modes = json.loads((ROOT / 'configs/model.json').read_text(encoding='utf-8-sig'))['modes']
    if set(modes) != {s['mode'] for s in steps}:
        raise ValueError('Unexpected or missing assembly in Steps.csv')
    pairs, paths, gaps, stages, standalone = [], [], [], [], {}
    witnesses=[]
    for mode in modes:
        doc = audit.audit(mode, standalone)
        if 'contacts' not in doc:
            raise ValueError(f'{mode}: run verify.py first to refresh the contact graph')
        groups, contacts = assemble(mode, [s for s in steps if s['mode'] == mode], doc)
        for name,a,b,gap in required_interfaces(mode, doc['contacts']):
            step=next(k for k,parts in groups.items() if {a,b}<=parts)
            witnesses.append(dict(mode=mode,step=step,interface=name,a=a,b=b,
                                  gap_BU=format(gap,'.10g'),
                                  nominal_gap_mm=format(gap*doc['mm_per_bu'],'.10g')))
        pairs.extend(contacts)
        paths.extend(sample(mode, groups, doc))
        gaps.extend(separation(mode, groups, doc))
        stages.extend(check_steps(mode,groups,doc))
    write_table('PairsByStep.csv', pairs)
    write_table('Paths.csv', paths)
    write_table('Gaps.csv', gaps)
    write_table('Groups.csv', stages)
    write_table('Interfaces.csv', witnesses)
    print('Direct interfaces', len(witnesses))
    print('Step mismatches', [s['step'] for s in stages if not s['passed']])
    print('Separated interfaces', [g['step'] for g in gaps if not g['near']])
    print('Blocking samples',sum(p['hit_count']>0 for p in paths))
    print(len(steps), 'steps,', len(pairs), 'records,', len(paths), 'samples,', len(gaps), 'gap tests')
    if (pairs or any(not s['passed'] for s in stages) or any(not g['near'] for g in gaps)
            or any(p['hit_count'] for p in paths)):
        raise SystemExit('Assembly checks failed. See references/data/engineering/assembly/*.csv.')


if __name__ == '__main__':
    main()
