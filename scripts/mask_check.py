"""A26 regression against the saved solids and verified installation records.

Run from the repository root with Python 3.13, the print audit dependencies
and Node.js. Only cache/a26/probes/ is written. Use --baseline PATH to
compare the entire master library and its placed instances to a snapshot.
The interval proofs are checked for currency, never regenerated here.
"""
import argparse
import ast
import contextlib
import hashlib
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'cache/a26/probes'
POST = 'Armor_26'
MODES = ('Armor', 'Combined')
COMMON = {'Armor_02_A': 'crown_spine', 'Armor_02_A_R': 'crown_spine',
          'Armor_18': 'mandible', 'Armor_21': 'mandible', 'Armor_17': 'visor_lock'}
MATES = {'Armor': dict(COMMON, Armor_22='outer_brow'),
         'Combined': dict(COMMON, Frame_14='mask_pin', Frame_12='visor_key')}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def state():
    """Detect builds replacing inputs while the checks are running."""
    folders = ('manifests', 'assets', 'checkpoints', 'scripts', 'configs',
               'references/data/engineering/assembly', 'references/data/engineering/print', 'cache/print_audit',
               'cache/print_audit/Armor', 'cache/print_audit/Combined')
    paths = [p for folder in folders for p in (ROOT/folder).glob('*') if p.is_file()]
    paths.append(ROOT/'viewer/teardown.js')
    return {p: p.stat().st_mtime_ns for p in paths}


def source_key():
    # The declaration lives in a bpy module. Read its two literal tuples
    # without importing Blender or executing the library builder.
    tree = ast.parse((ROOT/'scripts/part_library.py').read_text(encoding='utf-8-sig'))
    expr, = [n.value for n in tree.body if isinstance(n, ast.Assign)
             and getattr(n.targets[0], 'id', None) == 'SOURCE_FILES']
    modules = ast.literal_eval(expr.right.args[0].generators[0].iter)
    names = ast.literal_eval(expr.left) + tuple('scripts/'+m+'.py' for m in modules)
    h = hashlib.sha256()
    for name in names:
        h.update(name.encode())
        h.update((ROOT/name).read_text(encoding='utf-8-sig').encode())
    return h.hexdigest()


def inventory(folder):
    index = read(folder/'manifests/Parts.json')
    require(sha(folder/'assets/Parts.blend') == index['sha256'], f'Library changed in {folder}')
    instances = {}
    for mode in ('Armor', 'Frame', 'Cockpit', 'Combined'):
        for row in read(folder/f'manifests/{mode}.json'):
            key = mode+'/'+row['id']
            require(key not in instances and row['geometry_id'] in index['meshes'], key)
            instances[key] = row
    return index, instances


def compare(folder, current, placed):
    previous, old = inventory(folder)
    if (folder/'Snapshot.json').is_file():
        stamps = read(folder/'Snapshot.json')
        for name in ('assets/Parts.blend', 'manifests/Parts.json',
                     *(f'manifests/{m}.json' for m in ('Armor','Frame','Cockpit','Combined'))):
            require(sha(folder/name) == stamps[name].lower(), 'Snapshot changed: '+name)
    before, after = previous['meshes'], current['meshes']
    changes = {}
    for key in sorted(before.keys() | after.keys()):
        a, b = before.get(key, {}), after.get(key, {})
        if a != b:
            affected = {k for src in (old, placed) for k, r in src.items() if r['geometry_id'] == key}
            changes[key] = dict(before=a, after=b, uses=sorted(affected))
    delta = {}
    for key in sorted(old.keys() | placed.keys()):
        a, b = old.get(key, {}), placed.get(key, {})
        if a != b:
            delta[key] = {k: [a.get(k), b.get(k)] for k in sorted(a.keys() | b.keys())
                          if a.get(k) != b.get(k)}
    return dict(baseline_sha256=previous['sha256'], baseline_count=len(before),
                current_count=len(after), changed_masters=changes, changed_instances=delta,
                added=sorted(after.keys()-before.keys()), removed=sorted(before.keys()-after.keys()))


def certificates():
    """Run the project's read-only report validators, including evidence hashes."""
    names = ['test_reports.ReportTests', 'test_restraints.AssemblyRestraints',
             'test_neck.NeckTest', 'test_preparation.Preparation', 'test_changeover.Conversion']
    suite = unittest.defaultTestLoader.loadTestsFromNames(names)
    result = unittest.TestResult()
    suite.run(result)
    messages = [f'{t.id()}: {e.strip().splitlines()[-1]}' for t,e in result.errors+result.failures]
    require(result.testsRun and result.wasSuccessful() and not result.skipped,
            '\n'.join(messages) or f'No results or skipped tests: {result.skipped}')
    return dict(tests=result.testsRun, suites=names)


def probes(mode, paths, body):
    """Independent point checks on the post alone. The saved travel and replay
    records are still required for all intervals and all other obstacles."""
    from assembly_review import releases
    from motion_check import RESERVE
    from retainers import squeezed
    from snap_motion import ramp

    targets = {'crown bearing L':'Armor_02_A', 'crown bearing R':'Armor_02_A_R',
               'jaw clip':'Armor_18', 'cheek yoke':'Armor_21', 'optics':'Armor_17',
               'cheek L':'Armor_20', 'cheek R':'Armor_19', 'chin hinge':'Armor_18'}
    if mode == 'Armor':
        targets['brow local -Y'] = 'Armor_22'
    else:
        targets.update({'top sensor':'Frame_13', 'visor':'Frame_12', 'inner face':'Frame_14'})
    # Include only the new in-place movements, separate from the
    # manual's insertion / release strokes with their earlier fixtures.
    from head_display import operations
    for label,keys,_,_ in operations(mode):
        path='installed '+label
        for k in sorted(keys):
            require(k in paths[path][3] and POST in paths[path][4],mode+' '+path)
    results = []
    cases=list(targets.items())+[
        ('installed '+label,k) for label,keys,_,_ in operations(mode) for k in sorted(keys)]
    for name, key in cases:
        step, _, unit, moving, fixed, offsets, op = paths[name]
        require(key in moving and POST in fixed, mode+' missing pair '+name)
        if name == 'optics':
            catch, = releases(op)
            samples = ramp(catch) + [(max(offsets),0.)]
        else:
            samples = [(frac*max(offsets),0.) for frac in (0.,.5,1.)]
        for value, press in samples:
            start = squeezed(body(key),catch,press) if press else body(key)
            item = op(start,value)
            gap = item.min_gap(body(POST),.003)
            require(gap>RESERVE and (item ^ body(POST)).is_empty(),
                    f'{mode} {key} / {POST} {name} {value} {unit}')
            results.append(dict(step=step, path=name, moving=key, value=value, unit=unit,
                                squeeze=press, gap_BU_capped_at_003=gap))
    return results


def geometry(mode):
    """Remeasure neighbours and repeat the three release controls per mode."""
    from assembly_review import assemble, prepared, releases, routes
    from installation import read_table
    from mechanism_check import counterfactual
    from motion_check import CACHE, checked_scan
    from solid_check import MIN_GAP, PROXIMITY, check_mesh, required_interfaces
    from solid_mesh import np, solid
    from functools import lru_cache

    scan = checked_scan(mode)
    rows = [r for r in read_table('Steps') if r['mode'] == mode]
    groups, _ = assemble(mode, rows, scan)
    paths = {p[1]: p for p in routes(mode, groups)}

    @lru_cache(None)
    def body(key):
        with np.load(CACHE/mode/(key+'.npz')) as data:
            v, f = data['xyz'], data['triangles']
            return check_mesh(key, v, f) if key == POST else solid(v, f)

    # Keep the independent scan results available while reports are being
    # regenerated. Certification of those reports is a separate required gate.
    neighbours = read(CACHE/'solids.json')[mode]['contacts']
    direct = {b if a==POST else a:name for name,a,b,gap in required_interfaces(mode,neighbours)
              if POST in (a,b)}
    require(direct == MATES[mode], mode+' direct interfaces')
    contacts = {b if a==POST else a:gap for a,b,gap in neighbours if POST in (a,b)}
    require(direct.keys() <= contacts.keys(), mode+' missing contact')
    for k, expected in contacts.items():
        gap = body(POST).min_gap(body(k), PROXIMITY*1.01)
        require(MIN_GAP <= gap <= PROXIMITY and math.isclose(gap, expected, abs_tol=1e-10),
                f'{mode} {POST} / {k} measured gap {gap}')
        require((body(POST) ^ body(k)).is_empty(), mode+' overlap with '+k)

    locks = {}
    for name, omitted in [('jaw clip','closed'), ('jaw clip','half open'), ('optics','latched')]:
        op = paths[name][-1]
        if name == 'optics':
            catch, = releases(op)
            require((catch.male,catch.female) == ('Armor_17',POST), mode+' visor clip')
            moving, fixed = body(POST), body(catch.male)
            free, socket = moving, prepared(catch.male, op, fixed)
            axis = catch.world[:3,2]
        else:
            hinge, angle = op.initial
            require(angle == 90, mode+' chin release angle')
            moving = hinge(body('Armor_18'), 0 if omitted=='closed' else angle/2)
            free = hinge(body('Armor_18'), angle)
            fixed = socket = body(POST)
            axis = op.direction
        values = counterfactual(moving, fixed, free, socket, axis, [.043])
        locks[omitted] = dict(travel=name, offset_BU=values[0], overlap_if_forced_BU3=values[1],
                              gap_after_release_BU_capped=values[2])
    with np.load(CACHE/mode/(POST+'.npz')) as data:
        local = hashlib.sha256(data['local_xyz'].tobytes()+data['triangles'].tobytes()).hexdigest()
    return dict(interfaces=direct, gaps_BU=contacts, local_mesh_sha256=local,
                locks=locks, samples=probes(mode,paths,body),
                routes_involving_post=[name for name,p in paths.items() if POST in p[3]|p[4]])


def match_reports(evidence):
    from installation import read_table
    from test_reports import table
    require(all(m in evidence for m in MODES), 'Both current scans are required')
    require(evidence['Armor']['local_mesh_sha256']==evidence['Combined']['local_mesh_sha256'],
            'A26 local geometry differs between modes')
    for mode in MODES:
        contacts = {r['b'] if r['a']==POST else r['a']:float(r['gap_BU'])
                    for r in table('print/Contacts') if r['mode']==mode and POST in (r['a'],r['b'])}
        measured = evidence[mode]['gaps_BU']
        require(contacts.keys()==measured.keys() and
                all(math.isclose(contacts[k],g,abs_tol=1e-10) for k,g in measured.items()),
                mode+' update Contacts.csv')
        rows = [r for r in read_table('Retention') if r['mode']==mode and POST in (r['moving'],r['fixed'])]
        require(len(rows)==3 and {r['omitted'] for r in rows}==set(evidence[mode]['locks']),
                mode+' lock coverage')
        for row in rows:
            for name,value in evidence[mode]['locks'][row['omitted']].items():
                ok = row[name]==value if name=='travel' else math.isclose(
                    float(row[name]), value, rel_tol=1e-6, abs_tol=1e-11)
                require(ok, f'{mode} {row["omitted"]} {name} changed. Refresh Retention.csv.')
    return True


def teardown():
    """Exercise the viewer's actual reverse ordering, including bypassed demos."""
    script = """
    import {readFileSync} from 'node:fs';
    import {teardown} from './viewer/teardown.js';
    const load = k => JSON.parse(readFileSync('references/data/engineering/assembly/'+k+'.json','utf8')).modes;
    const guide=load('Guide'), mates=load('Mates'), result={};
    for (const mode of ['Armor','Combined']) {
      const steps=guide[mode].steps;
      for (const s of steps) s.actions.forEach((a,i)=>a.mates=mates[mode][s.id][i]);
      result[mode]=teardown(steps).flatMap(s=>s.actions.filter(a=>a.shown.includes('Armor_26'))
        .map(a=>[s.id,a.origin+1,a]));
    }
    process.stdout.write(JSON.stringify(result));
    """
    result = subprocess.run(['node','--input-type=module','-e',script],cwd=ROOT,
                            capture_output=True,timeout=30)
    require(result.returncode == 0, result.stderr.decode(errors='replace'))
    return json.loads(result.stdout)


def sequences(mode, book, markers, removed):
    from guide_check import law, transform
    from handoffs import snapshot
    from installation import read_table
    from solid_mesh import np
    from changeover import digest

    tag = digest('references/data/engineering/assembly/Guide.json')
    skip = read(ROOT/'configs/guide_notes.json')['bypass']
    replay = {(r['step'],int(r['shot'])):r for r in read_table('GuideCheck') if r['mode']==mode}
    forward = {(s['id'],n):a for s in book['steps'] for n,a in enumerate(s['actions'],1)
               if POST in a['shown']}
    order = [key for key in reversed(forward)
             if not any(lo<=key[1]<=hi for lo,hi in skip.get(key[0],[]))]
    require(order == [(s,n) for s,n,a in removed], mode+' reverse action order')
    marked = {}
    chin_markers = []
    principal = []
    for (step,n), a in forward.items():
        runs = a['runs']
        path = runs[0]['path']
        label = f'{mode} {step}.{n} {path}'
        row = replay[step,n]
        require(row['guide_sha256']==tag and row['unresolved']=='0' and int(row['poses'])>=17
                and int(row['compared'])>0 and int(row['visible'])==len(a['shown'])
                and int(row['moving'])==sum(len(r['moving']) for r in runs)
                and row['paths']==' | '.join(r['path'] for r in runs), label+' replay')
        probe = [x for r in runs for x in transform(law(r),.63*r['start']+.37*r['stop'])[:3].ravel()]
        np.testing.assert_allclose(np.fromstring(row['probe_37'],sep=' '),probe,rtol=1e-9,atol=1e-10)
        # Count all pairs in distinct motion groups. Each must be backed by
        # an existing travel certificate or an additional interval check.
        movers = {k:j for j,r in enumerate(runs) for k in r['moving']}
        keys = a['shown']
        changing = sum(movers.get(x)!=movers.get(y) for i,x in enumerate(keys) for y in keys[:i])
        require(changing == int(row['travel_pairs'])+int(row['extra_pairs']), label+' pair coverage')
        if int(row['extra_pairs']) or int(row['release_pairs']):
            require(int(row['intervals'])>0, label+' missing interval checks')
        for mate in markers[step][n-1]:
            if POST in (mate['a'],mate['b']) and mate['interface']:
                other = mate['b'] if mate['a']==POST else mate['a']
                installed = path=='installed chin hinge'
                at = 'start' if installed and runs[0]['start']==0. else 'stop'
                require(mate['at']==at and mate['gap']>0 and other in keys and
                        mate['interface']==MATES[mode].get(other), label+' mate')
                if installed:
                    # The mandible is already seated at the start of the
                    # opening stroke and returns to that seat on closing.
                    require(a.get('demo') and other=='Armor_18' and runs[0][at]==0.,
                            label+' seated chin')
                    chin_markers.append((step,n,at))
                else:
                    marked[other] = mate['interface']
        if path in ('crown bearing L','crown bearing R','top sensor','jaw clip','cheek yoke',
                    'inner face','optics','chin hinge','cheek L','cheek R','visor','brow local -Y'):
            principal.append((step,path))
            require((step,n) in order,label+' cannot skip in reverse')
        if path in ('cheek L','cheek R','chin hinge'):
            # The M26.7 paired action returns both cheeks to the booklet's
            # intermediate position before the M27 visor is installed.
            paired = (step,n)==('M26',7)
            require([r['path'] for r in runs]==(['cheek L','cheek R'] if paired else [path]),
                    label+' motion group')
            for r in runs:
                member = {'cheek L':'Armor_20','cheek R':'Armor_19','chin hinge':'Armor_18'}[r['path']]
                if paired:
                    endpoints=(70,35)
                elif r['path']=='chin hinge':
                    endpoints=(90,0)
                elif step in ('A03','M26'):
                    endpoints=(0,70)
                else:
                    endpoints=(35 if step=='M27' else 70,0)
                require(r['unit']=='deg' and r['moving']==[member] and
                        (r['start'],r['stop'])==endpoints, label+' angle '+member)
        if path in ('optics','inner face'):
            poses = snapshot(a,'start')
            cheek = 35 if step=='M27' else 70
            for part,angle in [('Armor_18',90),('Armor_19',cheek),('Armor_20',cheek)]:
                target = 1+2*math.cos(math.radians(angle))
                require(abs(np.trace(poses[part][:3,:3])-target)<1e-8, label+' fixture '+part)
        if path=='optics':
            require(a.get('locks')==['visor Armor_17 Armor_26'] and
                    int(row['release_pairs'])==len(keys)-1 and
                    int(row['cycle_pairs'])==len(keys)-len(movers) and
                    int(row['cycle_intervals'])>0, label+' pressure cycle')
    require(marked==MATES[mode],mode+' alignment markers')
    expected = (
        [('A01','crown bearing L'),('A01','crown bearing R'),('A03','cheek yoke'),('A03','jaw clip'),
         ('A03','cheek L'),('A03','cheek R'),('A04','optics'),('A04','cheek L'),('A04','cheek R'),
         ('A04','chin hinge'),('A05','brow local -Y')] if mode=='Armor' else
        [('M24','crown bearing L'),('M24','top sensor'),('M24','crown bearing R'),('M25','jaw clip'),
         ('M26','cheek yoke'),('M26','cheek L'),('M26','cheek R'),('M26','inner face'),('M26','cheek L'),
         ('M27','optics'),('M27','cheek L'),('M27','cheek R'),('M27','chin hinge'),('M29','visor')])
    require(principal==expected, f'{mode} changed sequence: {principal}')
    from head_display import operations
    seq=[('installed '+k,stop) for k,_,_,stop in operations(mode)]
    sid='M36' if mode=='Combined' else 'A17'
    start=7 if mode=='Combined' else 2
    peak=start+len(seq)-1
    require(chin_markers==[(sid,peak,'start'),(sid,peak+1,'stop')],mode+' reversible chin markers')
    for i,(name,stop) in enumerate(seq+seq[::-1],start):
        shot,=forward[sid,i]['runs']
        positions=(0.,stop) if i<start+len(seq) else (stop,0.)
        require(shot['path']==name and (shot['start'],shot['stop'])==positions
                and (sid,i) not in order, f'{mode} {sid}.{i} in-place movement')

    for s,n,back in removed:
        a = forward[s,n]
        flipped = [dict(r,start=r['stop'],stop=r['start']) for r in a['runs']]
        mates = [dict(r,at='stop' if r['at']=='start' else 'start') for r in markers[s][n-1]]
        require(back==dict(a,runs=flipped,mates=mates,origin=n-1,label=a['reverse'],reverse=a['label']),
                f'{mode} {s}.{n} reverse law, fixture, marker or caption')
    return dict(forward=len(forward), reverse=len(removed), principal=principal,
                skipped=[f'{s}.{n}' for s,n in forward if (s,n) not in order])


def actions():
    from fit_sheet import qualified
    from installation import compile_guide, read_table, OUT
    guide = read(OUT/'Guide.json')
    require(guide == json.loads(json.dumps(compile_guide())), 'Guide is stale or a draft')
    markers = qualified('Mates.json')['modes']
    removed = teardown()
    swaps = [r for r in read_table('Changeover') if POST in r['parts'].split()]
    require(len(swaps)==1 and set(swaps[0]['parts'].split())=={'Armor_02_A',POST},
            'A26 and the left crown half must remain together during changeover')
    return {mode:sequences(mode,guide['modes'][mode],markers[mode],removed[mode]) for mode in MODES}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,help='Reference repository or snapshot root')
    args = parser.parse_args()
    start = state()
    evidence = {}
    report = dict(status='incomplete', verified=evidence, errors={},
                  excluded=['manufacturing and physical fit',
                            'full simulation rerun','manual or visual approval'])

    def check(key, fn):
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                evidence[key] = fn()
            print('OK',key)
        except Exception as exc:
            text = f'{type(exc).__name__}: {exc}'
            report['errors'][key] = text
            print('INCOMPLETE',key,text[:350])

    def library():
        current, placed = inventory(ROOT)
        if args.baseline:
            diff = report['comparison'] = compare(args.baseline.resolve(),current,placed)
            require(not (diff['added'] or diff['removed']), 'Recheck master inventory')
            require(not any(set(fields)&{'id','installed','geometry_id'} for fields in
                            diff['changed_instances'].values()), 'Instance mappings changed')
        users = [k for k,v in placed.items() if v['geometry_id']==POST]
        require(users==[m+'/'+POST for m in MODES] and all(placed[k]['installed'] for k in users),
                'A26 identity or placement')
        require(current['source_sha256']==source_key(), 'Library and source differ. Rebuild may be in progress.')
        return dict(sha256=current['sha256'],masters=len(current['meshes']),
                    post=current['meshes'][POST]['sha256'],users=users)

    check('library',library)
    if 'comparison' in report:
        print('Changed masters:',', '.join(report['comparison']['changed_masters']) or 'none')
    check('reports',certificates)
    from mask_key import measure
    for mode in MODES:
        check(mode,lambda: geometry(mode))
        check(mode+'_key',lambda: measure(mode))
    check('match_reports',lambda: match_reports(evidence))
    check('actions',actions)
    if state()!=start:
        report['errors']['concurrency']='Inputs changed during review. Repeat after the build.'
    if not report['errors']:
        report['status']='ok'
    OUTPUT.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=OUTPUT,delete=False,encoding='utf-8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2,allow_nan=False)
        f.write('\n')
    dest = OUTPUT/'mask_check.json'
    Path(f.name).replace(dest)
    print(report['status'],dest)
    return int(bool(report['errors']))


if __name__=='__main__':
    raise SystemExit(main())
