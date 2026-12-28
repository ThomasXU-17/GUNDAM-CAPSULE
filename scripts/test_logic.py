"""Regressions for booklet order, independent of geometric proximity."""
from collections import Counter
import json
import unittest

from logic_review import ASSEMBLY, COVER, SIGHT, OMIT, OUT, rows, review_frames


class BookletLogic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        modes=json.loads((ASSEMBLY/'Guide.json').read_bytes())['modes']
        cls.page={s['id']:s for b in modes.values() for s in b['steps']}
        cls.moves={k:[a['runs'][0]['path'] for a in s['actions']] for k,s in cls.page.items()}

    def test_stock(self):
        stock={r['part_id'] for r in rows('Order',OUT)}
        kits=[set(self.page[k]['done']) for k in ['A17','F12','C13']]
        self.assertEqual([len(k) for k in kits],[47,37,41])
        self.assertEqual(set.union(*kits),stock-{SIGHT})
        self.assertEqual(len(stock),126)
        self.assertEqual(set(self.page['M36']['done']),stock-OMIT)
        self.assertEqual(set(self.page['M07']['done']) & {COVER,SIGHT},{COVER,SIGHT})
        self.assertEqual(set(self.page['M08']['done']) & {COVER,SIGHT},{SIGHT})
        self.assertTrue({'Cockpit_02_B','Cockpit_02_G',COVER}<=set(self.page['C01']['done']))

    def test_split_pilot_uses_reviewed_regions(self):
        pilot = "Cockpit_02_H"
        direct = [f for f in review_frames() if pilot in f["related_part_ids"].split()]
        self.assertEqual(Counter(f["source"] for f in direct), {"V1":12,"V2":7,"V3":2,"V4":8})
        self.assertEqual({f["file"] for f in direct if pilot in f["focus_ids"].split()},
                         {"frames/"+s+".jpg" for s in ("V2_05106","V2_05214","V1_04664","V1_04671","V1_04692")})
        self.assertNotIn("frames/V3_01080.jpg", {f["file"] for f in direct})

    def test_feed_and_collars(self):
        self.assertEqual(self.moves['A11'],['feed deck tab','level deck','cradle'])
        self.assertEqual(self.moves['A16'],['rear rail R','lower collar','seat right frame',
                                            'seat left collar','front bridge -Y'])
        actions=self.page['A16']['actions']
        self.assertEqual(len(actions[0]['runs']),2)
        self.assertTrue({'Armor_27','Armor_29','Armor_30'}<=set(actions[1]['runs'][0]['moving']))
        self.assertTrue({'Armor_27','Armor_29','Armor_30'}<=set(self.page['A15']['done']))

    def test_post_before_links(self):
        self.assertEqual(self.moves['M03'],['open arm L','open arm R','trunk pin',
                                          'open arm L','open arm R','open arm L','swing link L',
                                          'spread L','open arm R','swing link R','spread R'])
        first=self.page['M03']['actions']
        for close in first[3:5]:
            self.assertEqual(close['runs'][0]['stop'],0)

    def test_crew_and_sensor_trials(self):
        pilot='Cockpit_02_H'
        for step,start in [('C13',5),('M07',4)]:
            moves=self.page[step]['actions'][start-1:start+3]
            self.assertTrue(all(a.get('demo') and 'Cockpit_02_A' in a['shown'] and SIGHT not in a['shown']
                                and a['runs'][0]['moving']==[pilot] for a in moves))
            self.assertEqual([(r['path'],r['start'],r['stop']) for a in moves for r in a['runs']],
                             [('pilot tilt',0,29),('pilot lift',0,1.98),
                              ('pilot lift',1.98,0),('pilot tilt',29,0)])
        self.assertEqual(self.moves['M07'][7],'sight')
        for step,start,stop,base in [('F11',2,.60,'Frame_08'),('M24',8,.60,'Armor_02_A')]:
            moves=self.page[step]['actions'][start-1:start+1]
            self.assertTrue(all(a.get('demo') and base in a['shown'] and 'Armor_02_B' not in a['shown']
                                and a['runs'][0]['moving']==['Frame_13'] for a in moves))
            self.assertEqual([(r['path'],r['start'],r['stop']) for a in moves for r in a['runs']],
                             [('sensor rise',0,stop),('sensor rise',stop,0)])

    def test_hatch_and_cheeks(self):
        hatch='Armor_01_D'
        self.assertIn(hatch,self.page['M25']['done'])
        self.assertTrue(all(a.get('demo') for a in self.page['M25']['actions'][5:7]))
        self.assertTrue(all(hatch in a['shown'] and hatch in a['pose']
                            for a in self.page['M31']['actions']))
        self.assertNotIn(hatch,self.page['M32']['add'])
        self.assertEqual(self.moves['M32'][-1],'rear panel')
        self.assertEqual(self.moves['M26'][5],'inner face')
        self.assertEqual({(r['path'],r['start'],r['stop']) for r in self.page['M26']['actions'][6]['runs']},
                         {('cheek L',70.,35.),('cheek R',70.,35.)})

    def test_half_frames_and_barrels(self):
        self.assertEqual(self.moves['M29'],['head frame L','inner crest','head frame R','visor'])
        for index,frame,barrel in [(0,'Frame_08','Armor_10'),(3,'Frame_07','Armor_09')]:
            rim=frame+'_Rim'
            actions=self.page['M30']['actions'][index:index+3]
            self.assertEqual([r['moving'] for a in actions for r in a['runs']],[[rim],[barrel],[rim]])
            self.assertTrue(all(frame in a['shown'] for a in actions))
            self.assertNotIn(rim,actions[1]['shown'])
            self.assertIn(barrel,actions[2]['shown'])
            self.assertTrue({rim,frame}<=set(self.page['F08']['done']))


if __name__=='__main__':
    unittest.main()
