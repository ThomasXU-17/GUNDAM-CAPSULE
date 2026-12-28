"""Read-only consistency checks for the checked-in geometry and assembly evidence.

Run after the print, step and interval audits. No Blender or cached scans
are needed. Ordinary geometry tests remain independent of publication files.
"""
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import unittest

from assembly_review import assemble, check_steps, routes
from motion_check import parameters, fixture_spec, brace_spec, RESERVE
from solid_check import MIN_GAP, PROXIMITY, required_interfaces
from placements import MODEL, REPEATS, canonical

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    with (ROOT/'references/data/engineering'/name).with_suffix('.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        html = (ROOT/'references/data/engineering/print/index.html').read_text(encoding='utf-8-sig')
        data = json.loads(html.split('id="source-data" type="application/json">')[1].split('</script>')[0])
        cls.report = {row['mode']:row for row in data}
        cls.assets = {row['scene']:row for row in read('manifests/assets.json')}
        cls.index = read('manifests/Parts.json')
        cls.steps = table('assembly/Steps')

    def test_library_and_scenes(self):
        self.assertEqual(set(self.report), set(MODEL['modes']))
        self.assertEqual(set(self.assets), set(self.report))
        lib = sha('assets/Parts.blend')
        self.assertEqual(lib, self.index['sha256'])
        self.assertEqual(self.index['shared_instances'], REPEATS)
        masters = self.index['meshes']
        self.assertEqual(len({p['sha256'] for p in masters.values()}), len(masters))
        physical = set()
        for mode, item in self.assets.items():
            doc = self.report[mode]
            self.assertEqual(sha(f'checkpoints/{mode}.blend'), item['sha256'])
            self.assertEqual(item['sha256'], doc['sha256'])
            self.assertEqual(item['parts_sha256'], lib)
            self.assertEqual(doc['parts_sha256'], lib)
            self.assertEqual(item['geometry'], doc['geometry'])
            entries = read(f'manifests/{mode}.json')
            parts = {r['id']:r for r in doc['parts']}
            self.assertEqual(len(entries), item['pieces'])
            self.assertEqual(len(entries), len(parts))
            self.assertEqual(sum(p['faces'] for p in entries), item['faces'])
            self.assertEqual(sum(p['installed'] for p in entries), item['installed'])
            for p in entries:
                key = p['id']
                row = parts[key]
                self.assertEqual(p['geometry_id'], canonical(key))
                self.assertEqual(p['geometry_id'], row['geometry_id'])
                self.assertEqual(row['installed'], p['installed'])
                self.assertEqual(row['triangles'], masters[canonical(key)]['faces'])
                self.assertEqual(row['vertices'], masters[canonical(key)]['vertices'])
                if mode!='Combined':
                    self.assertNotIn(key, physical)
                    physical.add(key)
        self.assertEqual(physical, set(masters) | set(REPEATS))
        self.assertLessEqual({p['id'] for p in self.report['Combined']['parts']}, physical)

    def test_raw_part_and_pair_evidence(self):
        self.assertFalse(table('print/Pairs'))
        self.assertFalse(table('assembly/PairsByStep'))
        self.assertTrue(all(float(r['intersection'])==0. for r in table('print/Motion')))
        parts = table('print/Parts')
        self.assertEqual(len(parts), sum(len(d['parts']) for d in self.report.values()))
        indexed = {(p['mode'],p['id']):p for p in parts}
        self.assertEqual(len(indexed),len(parts))
        for mode, doc in self.report.items():
            self.assertFalse(doc['surfaces'] or doc['pairs'] or doc['surface_only'])
            for p in doc['parts']:
                row = indexed[mode,p['id']]
                for name,value in p.items():
                    self.assertEqual(row[name],format(value,'.10g') if isinstance(value,float) else str(value),
                                     (mode,p['id'],name))
                self.assertEqual(p['islands'],1)
                self.assertEqual(p['separate_groups'],1)
                self.assertGreater(p['solid_volume'],0.)
                for metric in ('open_edges','wire_edges','overused_edges','nonmanifold_vertices',
                               'flipped_edges','welded_open','welded_overused','welded_flipped',
                               'self_hits','inter_island_hits','excluded_islands','reversed_islands',
                               'interferences','internal_excess'):
                    self.assertEqual(p[metric],0,(mode,p['id'],metric))

    def test_direct_interfaces_and_groups(self):
        contacts = table('print/Contacts')
        witnesses = table('assembly/Interfaces')
        groups = table('assembly/Groups')
        self.assertEqual(len(self.steps),len(groups))
        self.assertEqual(len(contacts),sum(len(d['contacts']) for d in self.report.values()))
        self.assertTrue(all(r['near']=='True' for r in table('assembly/Gaps')))
        for mode, doc in self.report.items():
            graph = {(a,b):gap for a,b,gap in doc['contacts']}
            rows = [r for r in contacts if r['mode']==mode]
            summary = doc['geometry']
            self.assertEqual(len(rows),len(graph))
            self.assertEqual(len(rows),summary['contact_pairs'])
            self.assertEqual(min(graph.values()),summary['min_gap_bu'])
            self.assertEqual(summary['attachment_groups'],1)
            self.assertEqual(summary['pairs_checked'],math.comb(self.assets[mode]['installed'],2))
            self.assertEqual(summary['closed_single_solids'],len(doc['parts']))
            for row in rows:
                gap = graph.pop((row['a'],row['b']))
                self.assertTrue(MIN_GAP<=gap<=PROXIMITY)
                self.assertEqual(row['gap_BU'],format(gap,'.10g'))
                self.assertEqual(row['nominal_gap_mm'],format(gap*doc['mm_per_bu'],'.10g'))
            expected = required_interfaces(mode,doc['contacts'])
            self.assertEqual(summary['required_interfaces'],len(expected))
            steps = [s for s in self.steps if s['mode']==mode]
            parts,_ = assemble(mode,steps,doc)
            actual = [(r['step'],r['interface'],r['a'],r['b'],r['gap_BU'])
                      for r in witnesses if r['mode']==mode]
            self.assertCountEqual(actual,[(next(step for step,group in parts.items() if {a,b}<=group),
                                          name,a,b,format(gap,'.10g')) for name,a,b,gap in expected])
            saved = [s for s in groups if s['mode']==mode]
            checked = list(check_steps(mode,parts,doc))
            self.assertTrue(all(s['passed'] for s in checked))
            self.assertEqual(saved,[{k:str(v) for k,v in s.items()} for s in checked])

    def test_motion_coverage(self):
        series = defaultdict(list)
        for row in table('assembly/Paths'):
            self.assertEqual(row['hit_count'],'0')
            series[row['mode'],row['step'],row['path']].append(row)
        travel = table('assembly/Travel')
        records = {(r['mode'],r['step'],r['path']):r for r in travel}
        self.assertEqual(len(records),len(travel))
        self.assertEqual(records.keys(),series.keys())
        for mode,doc in self.report.items():
            steps = [s for s in self.steps if s['mode']==mode]
            parts,_ = assemble(mode,steps,doc)
            for step,name,unit,moving,fixed,offsets,motion in routes(mode,parts):
                key = (mode,step,name)
                r = records.pop(key)
                rows = series[key]
                self.assertEqual(r['covered'],'True')
                self.assertEqual(r['fixtures'],fixture_spec(motion))
                self.assertEqual(r['brace'],brace_spec(motion))
                self.assertEqual(float(r['reserve_BU']),RESERVE)
                for field,value in parameters(motion).items():
                    self.assertEqual(r[field],value)
                self.assertGreater(int(r['intervals']),0)
                self.assertEqual(set(r['moving'].split()),moving)
                self.assertEqual(set(r['fixed'].split()),fixed)
                self.assertEqual(int(r['pairs']),len(moving)*len(fixed))
                self.assertEqual(r['unit'],unit)
                self.assertEqual(r['minimum'],str(min(offsets)))
                self.assertEqual(r['maximum'],format(max(offsets),'.12g'))
                self.assertEqual([p['offset'] for p in rows],[format(t,'.8g') for t in offsets])
                for group in ('unit','moving_count','fixed_count'):
                    self.assertEqual({p[group] for p in rows},{r[group]})
        self.assertFalse(records)

    def test_rigid_probe_paths_and_balance(self):
        from support_check import STROKE, MIN_WITNESS, supports
        rows=table('assembly/Supports')
        balances=table('assembly/Balance')
        self.assertCountEqual([r['mode'] for r in balances],self.assets.keys())
        for rec in balances:
            mode=rec['mode']
            self.assertEqual(rec['sha256'],self.assets[mode]['sha256'])
            self.assertGreater(float(rec['polygon_mm2']),0.)
            self.assertGreater(float(rec['margin_mm']),0.)
            ids={p['id'] for p in read('manifests/'+mode+'.json') if p['installed']}
            self.assertEqual(len(ids),int(rec['installed']))
            parts={r['part']:r for r in rows if r['mode']==mode}
            self.assertEqual(set(parts),ids)
            feet={k for k,r in parts.items() if r['ground']=='True'}
            self.assertEqual(feet,set(rec['ground'].split()))
            paths=supports({k:r['minus_z'].split() for k,r in parts.items()},feet)
            self.assertEqual(set(paths),ids)
            if mode in ('Cockpit','Combined'):
                pair={'Cockpit_07','Cockpit_08'} if mode=='Cockpit' else {'Cockpit_02_C','Cockpit_02_D'}
                self.assertTrue(pair<=set(parts['Cockpit_14']['minus_z'].split()))
            self.assertEqual(max(map(len,paths.values()))-1,int(rec['max_links']))
            for k,r in parts.items():
                self.assertEqual(tuple(r['down_to_base'].split()),paths[k])
                if k not in feet:
                    self.assertGreater(float(r['down_block_BU3']),MIN_WITNESS)
                self.assertEqual(float(r['stroke_BU']),STROKE)
                free=[]
                for axis in 'xyz':
                    for sign,prefix,inverse in [('+','plus_','minus_'),('-','minus_','plus_')]:
                        targets=r[prefix+axis].split()
                        self.assertNotIn(k,targets)
                        if not targets:
                            free.append(sign+axis.upper())
                        for other in targets:
                            self.assertIn(k,parts[other][inverse+axis].split())
                self.assertEqual(r['open_probes'].split(),free)
        self.assertEqual(len(rows),sum(r['installed'] for r in self.assets.values()))

    def test_action_labels_and_units(self):
        from installation import action_table
        guide=read('references/data/engineering/assembly/Guide.json')
        actual=table('assembly/Actions')
        self.assertEqual(actual,[{k:str(v) for k,v in row.items()} for row in action_table(guide)])
        self.assertEqual(len(actual),len(table('assembly/GuideCheck')))
        self.assertTrue(all(r['forward'] and r['reverse'] and r['parts'] for r in actual))

    def test_workbench_transfers(self):
        import numpy as np
        from handoffs import EYE, relocation, snapshot, unpack
        proof=table('assembly/Transfers')
        self.assertEqual(Counter(r['mode'] for r in proof),{'Armor':12,'Frame':11,'Cockpit':15,'Combined':33})
        self.assertEqual(sum(int(r['moved']) for r in proof),339)
        book=read('references/data/engineering/assembly/Guide.json')
        digest=table('assembly/GuideCheck')[0]['guide_sha256']
        visits=iter(proof)
        for m,chapter in book['modes'].items():
            seen={}
            for s in chapter['steps']:
                ends=[(i,snapshot(a,'start'),snapshot(a,'stop')) for i,a in enumerate(s['actions'],1)]
                done={k:unpack(s['pose'][k]) if k in s['pose'] else EYE for k in s['done']}
                for i,start,end in ends+[(0,done,done)]:
                    change=relocation(seen,start,set())
                    seen.update(end)
                    if change is None:
                        continue
                    moved,delta,error=change
                    row=next(visits)
                    self.assertEqual((row['mode'],row['step'],int(row['shot'])),(m,s['id'],i))
                    self.assertEqual(row['guide_sha256'],digest)
                    self.assertEqual(sorted(row['parts'].replace('|',' ').split()),moved)
                    self.assertEqual(int(row['moved']),len(moved))
                    self.assertEqual(int(row['crossing']),0)
                    self.assertLessEqual(float(row['rigid_error']),2.e-8)
                    self.assertTrue(np.allclose(np.fromstring(row['transform'],sep=' '),
                                                delta[:3].ravel(),rtol=0,atol=1.e-9))
        self.assertIsNone(next(visits,None))

    def test_section_links_and_fit_samples(self):
        from fit_sheet import OUT, files, sheet, qualified
        import fit_samples
        for name,expected in files().items():
            self.assertEqual((OUT/name).read_bytes(),expected,name)
        cuts=qualified('Sections.json')['modes']
        mates=qualified('Mates.json')['modes']
        self.assertEqual(set(cuts),set(self.assets))
        records=sheet()
        self.assertEqual(len(records),sum(map(len,cuts.values())))
        self.assertEqual(len({r['fragment'] for r in records}),len(records))
        for row in records:
            self.assertEqual(row['live_fragment'],row['fragment'].replace('#align/','#slice/'))
        table_ids=[int(i) for r in records for i in r['retention_records'].split()]
        self.assertEqual(sorted(table_ids),list(range(1,len(table('assembly/Retention'))+1)))
        for r in records:
            pair=mates[r['mode']][r['step']][r['action']-1][r['pair']-1]
            self.assertEqual({r['part_a'],r['part_b']},{pair['a'],pair['b']})
            match=[c for c in cuts[r['mode']] if c['keys']==[r['part_a'],r['part_b']]
                   and r['path'] in c['paths'] and c['family']==r['family']]
            self.assertEqual(len(match),1)
            cut=match[0]
            self.assertEqual(len(cut['frames']),41)
            self.assertEqual(len(cut['values']),41)
            self.assertTrue(cut['contours'][cut['blocked']['pose'][2]])
            self.assertTrue(all(len(frame)==2 for frame in cut['frames']))
            self.assertGreater(float(r['static_min_gap_mm']),0.)
            self.assertEqual(r['physical_verification'],'untested')
            for f in ('file_a','file_b'):
                self.assertIn(r[f].removesuffix('.trial.stl'),self.index['meshes'])
        records=fit_samples.exercises()
        self.assertEqual((OUT/'Samples.md').read_bytes(),fit_samples.links(records))
        self.assertEqual(len(records),12)
        self.assertEqual(len({r['test'] for r in records}),7)
        groups=defaultdict(list)
        for m in ('Frame','Cockpit','Armor'):
            for r in read('manifests/'+m+'.json'):
                groups[r['geometry_id']].append(r['id'])
        inventory=[dict(geometry_id=k,quantity=len(ids),instances=' '.join(ids),
                        file=k+'.trial.stl',x_mm='',y_mm='',z_mm='',volume_mm3='',sha256='')
                   for k,ids in groups.items()]
        s=fit_samples.subset(inventory,records)
        self.assertEqual(len(s),10)
        self.assertEqual(sum(r['quantity'] for r in s),11)
        self.assertEqual([r['geometry_id'] for r in s if r['quantity']==2],['Cockpit_24_L'])
        rod=next(r for r in s if r['geometry_id']=='Frame_17_Front_L')
        self.assertEqual(rod['instances'],'Frame_17_Rear_L')
        self.assertEqual(rod['tests'],'3 5')
        wheel=next(r for r in inventory if r['geometry_id']=='Cockpit_24_L')
        wheel['quantity']=1
        with self.assertRaises(ValueError):
            fit_samples.subset(inventory,records)

    def test_retention_and_flexure_evidence(self):
        from assembly_review import Compression, releases
        from mechanism_check import MIN_BLOCK
        from retainers import CATCHES
        data=table('assembly/Travel')
        travel={(r['mode'],r['step'],r['path']):r for r in data}
        self.assertEqual({(r['mode'],r['step']) for r in self.steps},{k[:2] for k in travel})
        tests=table('assembly/Retention')
        identifiers={(r['mode'],r['step'],r['mechanism'],r['moving'],r['fixed'],
                      r['omitted'],r['travel']) for r in tests}
        self.assertEqual(len(tests),len(identifiers))
        pins={(r['mode'],r['step'],r['mechanism'],frozenset((r['moving'],r['fixed'])))
              for r in tests if r['kind']=='split_pin'}
        self.assertEqual(pins,{(j.mode,j.step,j.pin,frozenset((j.male,j.female))) for j in CATCHES})
        kinds={r['kind'] for r in tests}
        self.assertEqual(kinds,{'split_pin','flat_key','cross_pin','ball_socket',
                                'rail_detent','stop','L_hook','transverse_pin','seat_tab','lift_stop'})
        self.assertEqual({(r['step'],r['moving'],r['fixed'],float(r['offset_BU']))
                          for r in tests if r['kind']=='lift_stop'},
                         {('F11','Frame_13','Frame_08',.016),('M24','Frame_13','Armor_02_A',.016)})
        self.assertEqual({(r['step'],r['moving'],r['fixed'],float(r['offset_BU']))
                          for r in tests if r['kind']=='seat_tab'},
                         {(sid,'Cockpit_02_H','Cockpit_02_A',.175) for sid in ('C13','M07')})
        for r in tests:
            rec=travel[r['mode'],r['step'],r['travel']]
            gap=float(r['gap_after_release_BU_capped'])
            self.assertTrue(RESERVE<gap<=.003000001)
            self.assertGreater(float(r['overlap_if_forced_BU3']),MIN_BLOCK)
            a,b=rec['moving'].split(),rec['fixed'].split()
            self.assertTrue((r['moving'] in a and r['fixed'] in b) or
                            (r['moving'] in b and r['fixed'] in a))
            self.assertTrue(0.<float(r['rotation_deg'] or r['offset_BU'])<=float(rec['maximum']))
        proofs=table('assembly/FlexTravel')
        by_case={(r['mode'],r['step'],r['path'],r['part']):r for r in proofs}
        self.assertEqual(len(by_case),len(proofs))
        for r in proofs:
            self.assertEqual(r['covered'],'True')
            self.assertGreater(int(r['moving_faces']),0)
            boxes=sum(int(r[k]) for k in ('disjoint','corner','edge'))
            self.assertEqual(int(r['swept_pairs']),boxes)
            self.assertGreaterEqual(int(r['intervals']),boxes+int(r['moving_faces']))
        poses=defaultdict(list)
        for r in table('assembly/Flexures'):
            k=r['mode'],r['step'],r['path'],r['part']
            poses[k].append(r)
            self.assertEqual(r['components'],'1')
            self.assertEqual(r['self_intersections'],'0')
            self.assertGreater(float(r['volume_BU3']),0.)
            self.assertGreater(float(r['minimum_gap_BU_capped']),RESERVE)
            active=float(r['fraction'])>0.
            self.assertEqual(float(r['max_shift_BU'])>0.,active)
            self.assertEqual(int(r['moved_vertices'])>0,active)
        for mode,doc in self.report.items():
            steps=[s for s in self.steps if s['mode']==mode]
            parts,_=assemble(mode,steps,doc)
            for step,name,unit,a,b,offsets,op in routes(mode,parts):
                if isinstance(op,Compression):
                    springs=(op.catch,)
                elif len(releases(op))>1:
                    springs=releases(op)
                else:
                    continue
                for part in {j.male for j in springs}:
                    case=mode,step,name,part
                    self.assertEqual(int(by_case.pop(case)['locks']),sum(j.male==part for j in springs))
                    rows=poses.pop(case)
                    self.assertEqual([float(r['fraction']) for r in rows],[i/16 for i in range(17)])
                    self.assertLessEqual(float(rows[-1]['max_shift_BU']),
                                         max(j.shape.press for j in springs if j.male==part)+1.e-9)
        self.assertFalse(poses)
        self.assertFalse(by_case)


if __name__ == '__main__':
    unittest.main()
