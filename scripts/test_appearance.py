"""Check the original exterior pass and the installed revision without trial caches."""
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
        self.assertEqual(len(queue),126)
        self.assertEqual(queue[0]['part_id'],'Armor_26')
        self.assertEqual(set(self.plans),set(self.library))
        self.assertEqual({r['geometry_id'] for r in queue},set(self.plans))
        self.assertEqual(len({r['part_id'] for r in queue}),len(queue))
        for i,(trial,target) in enumerate(zip(self.results,queue,strict=True),1):
            self.assertEqual(int(trial['sequence']),i)
            for key in ('order','batch','part_id','geometry_id'):
                self.assertEqual(trial[key],target[key])
            self.assertIn('/'+target['part_id'],trial['checked_together'])

    def test_previous_exterior_pass(self):
        before={r['geometry_id']:r['new_sha256'] for r in rows('FirstPass',LOGIC)}
        delta={r['geometry_id']:r for r in rows('Delta-v0.3.8',LOGIC)}
        trials=rows('Pass-v0.3.8',REPORTS)
        self.assertEqual(set(before),set(delta))
        self.assertEqual({r['geometry_id'] for r in trials},set(delta))
        for trial in trials:
            key=trial['geometry_id']
            self.assertEqual(before[key],trial['old_sha256'])
            self.assertEqual(bool(trial['operations']),before[key]!=trial['new_sha256'],key)
            self.assertEqual(delta[key]['detail'],trial['feature'])
            for name in ('change','old_sha256','new_sha256'):
                self.assertEqual(delta[key][name],trial[name])

    def test_frozen_v039_masters(self):
        before={r['geometry_id']:r['new_sha256'] for r in rows('Pass-v0.3.8',REPORTS)}
        delta={r['geometry_id']:r for r in rows('Delta-v0.3.9',LOGIC)}
        next_pass=rows('Pass-v0.3.9',REPORTS)
        library={r['geometry_id']:r['new_sha256'] for r in next_pass}
        scope=rows('Scope',REPORTS.parent/'revision039')
        changed={r['geometry_id']:r for r in scope}
        self.assertEqual(len(scope),len(changed))
        self.assertEqual(len(changed),41)
        self.assertEqual(set(before)|{'Cockpit_02_H'},set(delta))
        self.assertEqual(set(delta),set(library))
        self.assertEqual({k for k,h in library.items() if before.get(k)!=h},set(changed))
        for k,r in changed.items():
            self.assertEqual((r['old_sha256'],r['new_sha256']),(before.get(k,''),library[k]))
            self.assertEqual(r['operation'],delta[k]['detail'])
            self.assertIn('REC-',r['recommendations'])
        for row in next_pass:
            key=row['geometry_id']
            self.assertEqual(delta[key]['change'],'新增' if key=='Cockpit_02_H' else
                             '实体改形' if key in changed else '未变',key)
            self.assertEqual(delta[key]['detail'],row['operations'])
            for field in ('change','old_sha256','new_sha256'):
                self.assertEqual(delta[key][field],row[field])

    def test_frozen_v0310_masters(self):
        before={r['geometry_id']:r['new_sha256'] for r in rows('Pass-v0.3.9',REPORTS)}
        delta={r['geometry_id']:r for r in rows('Delta-v0.3.10',LOGIC)}
        scope=rows('Scope',REPORTS.parent/'revision0310')
        changed={r['geometry_id']:r for r in scope}
        self.assertEqual(len(scope),len(changed))
        self.assertEqual(len(changed),21)
        self.assertEqual(set(before),set(delta))
        trials=rows('Pass-v0.3.10',REPORTS)
        after={r['geometry_id']:r['new_sha256'] for r in trials}
        self.assertEqual(set(delta),set(after))
        self.assertEqual({k for k,h in after.items() if before[k]!=h},set(changed))
        for k,r in changed.items():
            self.assertEqual((r['old_sha256'],r['new_sha256']),(before[k],after[k]))
            self.assertEqual(r['operation'],delta[k]['detail'])
            self.assertIn('REC-',r['recommendations'])
        for trial in trials:
            key=trial['geometry_id']
            self.assertEqual(delta[key]['change'],'仅微差' if key in {'Frame_04','Frame_05'} else
                             '实体改形' if key in changed else '未变',key)
            self.assertEqual(delta[key]['detail'],trial['operations'])
            for field in ('change','old_sha256','new_sha256'):
                self.assertEqual(delta[key][field],trial[field])

    def test_rebuilt_masters(self):
        before={r['geometry_id']:r['new_sha256'] for r in rows('Pass-v0.3.10',REPORTS)}
        delta={r['geometry_id']:r for r in rows('Delta',LOGIC)}
        reviews={r['part_id']:r for r in rows('Review',LOGIC)}
        scope=rows('Scope',REPORTS.parent/'revision0311')
        changed={r['geometry_id']:r for r in scope}
        self.assertEqual(len(scope),len(changed))
        self.assertEqual(set(changed),{'Frame_10','Frame_11'})
        self.assertEqual(set(before),set(delta))
        self.assertEqual(set(delta),set(self.library))
        self.assertEqual({k for k,t in self.library.items() if before[k]!=t['sha256']},set(changed))
        for k,r in changed.items():
            self.assertEqual((r['old_sha256'],r['new_sha256']),(before[k],self.library[k]['sha256']))
            self.assertEqual(r['operation'],delta[k]['detail'])
            issue=ROOT/'references/data/research/corrections/issues'/r['issue']/'Issue.md'
            self.assertTrue(issue.is_file())
        for trial in self.results:
            key=trial['geometry_id']
            plan=self.plans[key]
            self.assertEqual(hashlib.sha256(json.dumps(plan,sort_keys=True).encode()).hexdigest(),
                             trial['plan_sha256'],key)
            self.assertEqual(before.get(key,''),trial['old_sha256'])
            self.assertEqual(self.library[key]['sha256'],trial['new_sha256'])
            self.assertEqual(trial['operations'],changed.get(key,{}).get('operation',''))
            self.assertEqual(delta[key]['change'],'实体改形' if key in changed else '未变',key)
            self.assertEqual(delta[key]['detail'],trial['operations'])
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
        context={}
        for row in rows('Context',REPORTS):
            self.assertTrue(row['observation'].strip())
            context.setdefault(row['geometry_id'],[]).append(row['frame'])
        self.assertEqual(set(context),{'Cockpit_02_A','Cockpit_02_H','Cockpit_14'})
        pages={r['part_id']:r['pages'] for r in rows('Parts',LOGIC)}
        for trial in self.results:
            plan=self.plans[trial['geometry_id']]
            self.assertTrue(plan['feature'] and plan['preserve'])
            self.assertEqual(trial['feature'],plan['feature'])
            self.assertEqual(trial['preserve'],plan['preserve'])
            self.assertEqual(trial['pages'],pages[trial['part_id']])
            names=[part.split('@')[0] for part in trial['frames'].split(' | ')]
            extra=context.get(trial['geometry_id'],[])
            self.assertEqual(names,plan['frames']+extra)
            self.assertEqual(len(set(names)),len(names))
            for name,cell in zip(names,trial['frames'].split(' | '),strict=True):
                if name in extra:
                    self.assertTrue(cell.endswith('/context'),cell)
            self.assertEqual({frames[f]['source'] for f in names},{'V1','V2','V3','V4'})
            for f in names:
                self.assertTrue((ROOT/'references/data/originals/videos'/frames[f]['file']).is_file())
                self.assertIn(f+'@'+frames[f]['time_mm_ss_mmm'],trial['frames'])


if __name__=='__main__':
    unittest.main()
