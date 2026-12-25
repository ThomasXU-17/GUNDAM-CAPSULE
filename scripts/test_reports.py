"""Read-only consistency checks for the checked-in P0 evidence.

Run after the print, step and interval audits. No Blender or cached scans
are needed. Ordinary geometry tests remain independent of publication files.
"""
from collections import defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import unittest

from assembly_review import assemble, check_steps, routes
from motion_check import parameters
from solid_check import MIN_GAP, PROXIMITY, required_interfaces
from placements import MODEL, REPEATS, canonical

ROOT = Path(__file__).resolve().parents[1]


def table(name):
    with (ROOT/'references'/name).with_suffix('.csv').open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8-sig'))


def sha(name):
    return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        html = (ROOT/'references/print/index.html').read_text(encoding='utf-8-sig')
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


if __name__ == '__main__':
    unittest.main()
