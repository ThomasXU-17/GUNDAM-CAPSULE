"""Regression checks for the second-pass records without relying on trial caches."""
import hashlib
import json
from pathlib import Path
import unittest

from logic_review import rows, load


ROOT = Path(__file__).resolve().parents[1]
LOGIC = ROOT/'references/data/engineering/logic'
REPORTS = ROOT/'references/data/engineering/appearance'


class AppearanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans=load(ROOT/'configs/appearance.json')
        cls.results=rows('Pass',REPORTS)
        cls.library=load(ROOT/'manifests/Parts.json')['meshes']

    def test_sequence(self):
        queue=sorted(rows('Order',LOGIC),key=lambda r:(int(r['batch']),int(r['order'])))
        self.assertEqual(len(queue),125)
        self.assertEqual(queue[0]['part_id'],'Armor_26')
        self.assertEqual(set(self.plans),set(self.library))
        self.assertEqual({r['geometry_id'] for r in queue},set(self.plans))
        self.assertEqual(len({r['part_id'] for r in queue}),len(queue))
        for i,(trial,target) in enumerate(zip(self.results,queue,strict=True),1):
            self.assertEqual(int(trial['sequence']),i)
            for key in ('order','batch','part_id','geometry_id'):
                self.assertEqual(trial[key],target[key])
            self.assertIn('/'+target['part_id'],trial['checked_together'])

    def test_rebuilt_masters(self):
        before={r['geometry_id']:r['new_sha256'] for r in rows('FirstPass',LOGIC)}
        delta={r['geometry_id']:r for r in rows('Delta',LOGIC)}
        reviews={r['part_id']:r for r in rows('Review',LOGIC)}
        self.assertEqual(set(before),set(delta))
        for trial in self.results:
            key=trial['geometry_id']
            plan=self.plans[key]
            self.assertEqual(hashlib.sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest(),
                             trial['plan_sha256'],key)
            self.assertEqual(before[key],trial['old_sha256'])
            self.assertEqual(self.library[key]['sha256'],trial['new_sha256'])
            self.assertEqual(bool(plan['ops']),before[key]!=trial['new_sha256'],key)
            self.assertEqual(delta[key]['detail'],plan['feature'])
            for name in ('change','old_sha256','new_sha256'):
                self.assertEqual(delta[key][name],trial[name])
            row=reviews[trial['part_id']]
            self.assertEqual(trial['final_nearest_mm'],row['nearest_at_rest_mm'])
            self.assertEqual(trial['handover'],row['hand_over'])
            self.assertEqual(trial['paths'],row['path_count_as_moving_or_fixed'])
            self.assertEqual(trial['final_moving_poses'],row['poses_when_moving'])

    def test_evidence(self):
        source=ROOT/'references/data/observations/video'
        frames={Path(r['file']).stem:r for r in rows('Frames',source)}
        pages={r['part_id']:r['pages'] for r in rows('Parts',LOGIC)}
        for trial in self.results:
            plan=self.plans[trial['geometry_id']]
            self.assertTrue(plan['feature'] and plan['preserve'])
            self.assertEqual(trial['feature'],plan['feature'])
            self.assertEqual(trial['preserve'],plan['preserve'])
            self.assertEqual(trial['pages'],pages[trial['part_id']])
            names=[part.split('@')[0] for part in trial['frames'].split(' | ')]
            self.assertEqual(names,plan['frames'])
            self.assertEqual({frames[f]['source'] for f in names},{'V1','V2','V3','V4'})
            for f in names:
                self.assertTrue((ROOT/'references/data/originals/videos'/frames[f]['file']).is_file())
                self.assertIn(f+'@'+frames[f]['time_mm_ss_mmm'],trial['frames'])


if __name__=='__main__':
    unittest.main()
