"""Regression checks for the seated antenna pair, using tracked evidence only."""
import csv
import json
from hashlib import sha256
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
ENGINEERING = ROOT/'references/data/engineering'
ASSEMBLY = ENGINEERING/'assembly'


def load(path):
    return json.loads(path.read_bytes())


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


class Crest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fit = load(ENGINEERING/'revision0311/Fit.json')

    def test_model_lineage(self):
        self.assertEqual(self.fit['versions'], ['v0.3.10', 'v0.3.11'])
        prior = self.fit['baseline']
        current = self.fit['current']
        self.assertEqual(prior['library'], load(ENGINEERING/'revision0310/Gauges.json')['library'])
        live = load(ROOT/'manifests/Parts.json')
        self.assertEqual(current['library'], live['sha256'])
        self.assertEqual(current['library'], sha256((ROOT/live['library']).read_bytes()).hexdigest())
        scenes = load(ROOT/'manifests/assets.json')
        self.assertEqual(current['scenes'], {s['scene']: s['sha256'] for s in scenes})
        for s in scenes:
            self.assertEqual(current['library'], s['parts_sha256'])
            self.assertEqual(s['sha256'], sha256((ROOT/'checkpoints'/(s['scene']+'.blend')).read_bytes()).hexdigest())
        self.assertEqual(current['preparation'], sha256(
            (ASSEMBLY/'Preparation.json').read_bytes().replace(b'\r\n', b'\n')).hexdigest())
        before = {r['geometry_id']: r['new_sha256'] for r in
                  rows(ENGINEERING/'appearance/Pass-v0.3.10.csv')}
        after = {k: spec['sha256'] for k, spec in live['meshes'].items()}
        self.assertEqual(set(before), set(after))
        self.assertEqual({k for k in after if before[k] != after[k]}, {'Frame_10', 'Frame_11'})
        delta = rows(ENGINEERING/'logic/Delta.csv')
        self.assertEqual({r['geometry_id']: r['old_sha256'] for r in delta}, before)
        self.assertEqual({r['geometry_id']: r['new_sha256'] for r in delta}, after)

    def test_seated_and_withdrawn(self):
        cases = self.fit['blades']
        self.assertEqual([(r['after']['inner'], r['after']['outer']) for r in cases],
                         [('Frame_10', 'Armor_15'), ('Frame_11', 'Armor_16')])
        for r in cases:
            now = r['after']
            for view in ('front', 'head'):
                self.assertGreater(r['before']['rest'][view]['uncovered_percent'], 40)
                self.assertEqual(now['rest'][view]['uncovered_percent'], 0)
            for view in ('oblique', 'opposite'):
                self.assertLess(now['rest'][view]['cover_radius_BU'], .065)
                self.assertGreater(r['before']['rest'][view]['cover_radius_BU'], .25)
            self.assertGreater(now['withdrawn_062']['uncovered_percent'], 95)
            self.assertGreater(now['blade_gap_BU'], .0001)
            self.assertGreater(now['paired_gap_BU'], .0001)
            for mode in ('Frame', 'Combined'):
                self.assertLess(abs(r['seats'][mode]['foot_change_BU3']), 1.e-7)
                self.assertTrue(.0001 < r['seats'][mode]['seat_gap_BU'] < .002)
        left, right = [r['after']['inner_tip_xz_BU'] for r in cases]
        self.assertAlmostEqual(left[0], -right[0], delta=.0001)
        self.assertAlmostEqual(left[1], right[1], delta=.0001)

    def test_actual_key_motion(self):
        path = self.fit['withdrawal']
        self.assertEqual(path['stationary'], 109)
        self.assertEqual(path['travel_BU'], 1.5)
        self.assertLess(path['return_error_BU'], 1.e-8)
        self.assertEqual(set(path['counts']), {f'Armor_{i}' for i in range(12, 17)})
        self.assertTrue(all(c['intervals'] > 0 for c in path['counts'].values()))
        samples = {r['shift_BU']: r for r in path['key_gaps_BU']}
        for k in ('Frame_09', 'Frame_12'):
            self.assertLess(samples[0][k], .002)
            self.assertGreater(samples[.62][k], .1)
        steps = load(ASSEMBLY/'Guide.json')['modes']['Combined']['steps']
        step, = [r for r in steps if r['id'] == 'M35']
        self.assertEqual(step['pages'], '37')
        self.assertIn('叠', step['tip'][0])
        self.assertIn('single V', step['tip'][1])
        run, = step['actions'][0]['runs']
        self.assertEqual(set(run['moving']), set(path['counts']))
        self.assertEqual((run['start'], run['stop']), (path['travel_BU'], 0))
        self.assertTrue({'Frame_10', 'Frame_11'} <= set(step['done']))
