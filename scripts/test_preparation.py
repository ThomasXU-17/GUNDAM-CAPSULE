"""Check free-space access, stock tracking and the join to the printed pages."""
from collections import Counter
import json
import unittest

from access_check import AXES, FREE, changes, fixtures, release
from approaches import extend
from handoffs import EYE, snapshot, unpack
from installation import OUT, ROOT, read_table
from prepare_kit import digest
from solid_mesh import Manifold, np


class Access(unittest.TestCase):
    def test_enclosed_but_clear_is_not_removable(self):
        # The inner piece has no overlap and ample clearance. A closed case
        # must fail, and a case opening only at +X must reject a -X stroke.
        inner=Manifold.cube((.3,.3,.3),True)
        outer=Manifold.cube((2.,2.,2.),True)
        closed=outer-Manifold.cube((1.,1.,1.),True)
        opened=outer-Manifold.cube((2.,1.,1.),True).translate((.5,0.,0.))

        def pull(case,axis,optional=False):
            items={'loose':inner,'case':case}
            self.assertGreater(inner.min_gap(case,1.),.3)
            return release('fixture',items,{k:v.bounding_box() for k,v in items.items()},
                           {'loose'},{'case'},axis,[{'runs':[]}] if optional else None)

        with self.assertRaisesRegex(ValueError,'No clear approach'):
            pull(closed,AXES[0],True)
        with self.assertRaisesRegex(ValueError,'No clear approach'):
            pull(opened,AXES[3])
        for direction,optional in ((AXES[0],False),(AXES[3],True)):
            chosen,(distance,pairs,stats)=pull(opened,direction,optional)
            np.testing.assert_allclose(chosen,AXES[0])
            self.assertAlmostEqual(distance,1.15+FREE)
            self.assertEqual(pairs,1)
            self.assertGreater(stats['intervals'],0)

    def test_new_stock_and_moving_a_fixture(self):
        a={'a':EYE,'b':EYE}
        moved=EYE.copy()
        moved[1,3]=3.
        b={'a':moved,'b':moved}
        packet=[set(a)]
        one=[('first',a,a,None),('next',b,b,None)]
        self.assertFalse(list(changes(one,packet)))
        # When only A moves, B must not silently travel with it or vanish.
        split={'a':moved}
        separated=one[:1]+[('split',split,split,None),('return',b,b,None)]
        events=list(changes(separated,packet))
        self.assertEqual([(side,view) for side,view,*_ in events],
                         [('depart','first'),('stage','return')])
        for *_,groups in events:
            self.assertEqual({frozenset(g) for g in groups},{frozenset('a'),frozenset('b')})
        with self.assertRaisesRegex(ValueError,'Incomplete packed group'):
            list(changes([('part',split,split,None)],packet))
        with self.assertRaisesRegex(ValueError,'appeared in mid-motion'):
            list(changes([('scene',split,b,None)],[]))


class Preparation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guide=json.loads((OUT/'Guide.json').read_text(encoding='utf8'))['modes']
        cls.data=json.loads((OUT/'Preparation.json').read_text(encoding='utf8'))

    def test_sources_and_approaches(self):
        self.assertFalse(self.data['draft'])
        for name,sha in self.data['inputs'].items():
            self.assertEqual(digest(ROOT/name),sha,name)
        sha=digest(OUT/'Guide.json')
        rows=read_table('Access')
        self.assertEqual(Counter(r['chapter']=='manual' for r in rows),{True:246,False:45})
        self.assertEqual({r['guide_sha256'] for r in rows},{sha})
        rings = [r for r in rows if r['chapter']=='surround']
        self.assertEqual(len(rings),4)
        self.assertEqual({(r['mode'],r['moving'],r['fixed']) for r in rings},
                         {(m,k+'_Rim',k) for m in ('Frame','Combined') for k in ('Frame_07','Frame_08')})
        for r in rings:
            self.assertGreater(int(r['intervals']),0)
            self.assertEqual(float(r['outward'].split()[0]),1. if r['fixed']=='Frame_08' else -1.)
        intake=[]
        for r in rows:
            self.assertTrue(set(r['moving'].split()).isdisjoint(r['fixed'].split()))
            self.assertLess(int(r['withdrawal']),int(r['groups']))
            axis=np.fromstring(r['outward'],sep=' ')
            self.assertEqual(len(axis),3)
            self.assertAlmostEqual(np.linalg.norm(axis),1.)
            if r['view'] in ('C07.1','C08.1') and r['side']=='stage':
                intake.append(r['view'])
                self.assertGreater(float(r['axis_gap_BU']),.1)
            if r['view'] in ('A03.3','M26.3') and r['side']=='stage':
                np.testing.assert_allclose(axis,AXES[5])
            if r['moving']=='Cockpit_02_F' and float(r['axis_gap_BU'])<0.:
                np.testing.assert_allclose(axis,AXES[4])
        self.assertCountEqual(intake,['C07.1','C08.1'])

    def test_extra_strokes_use_the_proved_directions(self):
        rows=read_table('Access')
        for r in rows:
            r['withdrawal']=int(r['withdrawal'])
        result=extend(rows,self.guide)
        self.assertEqual(result,self.data['access'])
        self.assertEqual({m:len(t) for m,t in result.items()},
                         {'Armor':19,'Frame':12,'Cockpit':11,'Combined':58})
        count=Counter(e['before'] for b in result.values() for e in b.values())
        self.assertEqual(count,{True:89,False:11})
        for m,key,axis,before in [('Armor','A03.3',5,True),('Combined','M26.3',5,True),
                                  ('Cockpit','C01.2',4,False),('Combined','M07.8',4,True),
                                  ('Frame','F01.2',2,False)]:
            item=result[m][key]
            self.assertEqual(item['before'],before)
            np.testing.assert_allclose(item['leg']['runs'][0]['axis'],AXES[axis])
        # A reversed cheek entry would require the yoke to pass through the roof.
        bad=next(r for r in rows if r['chapter']=='manual' and r['view']=='A03.3')
        bad['moving']='Armor_19'
        with self.assertRaisesRegex(ValueError,'Recheck approach groups'):
            extend(rows,self.guide)

    def test_pilot_and_parked_sight(self):
        c,=self.data['modes']['Cockpit']
        m=next(p for p in self.data['modes']['Combined'] if p['id']=='M07')
        for p in (m,c):
            self.assertEqual([a['runs'][0]['path'] for a in p['actions'][:2]],['pilot lift','pilot tilt'])
            self.assertIn('Cockpit_02_H',p['done'])
            self.assertFalse(p['actions'][0]['mates'])
            self.assertTrue(any({x['a'],x['b']}=={'Cockpit_02_H','Cockpit_02_A'}
                                for x in p['actions'][1]['mates']))
        reach,lower=c['actions'][-3:-1]
        leg=self.data['access']['Cockpit']['C01.2']['leg']
        r,=leg['runs']
        self.assertEqual(reach['runs'],[dict(r,start=r['stop'],stop=r['start'])])
        self.assertEqual(reach['label'],leg['reverse'])
        self.assertFalse(reach['mates'])
        self.assertEqual(lower['runs'][0]['path'],'remove sight')
        for p in c['actions'][:-3]:
            for end in ('start','stop'):
                np.testing.assert_allclose(snapshot(p,end)['Cockpit_02_F'],
                                           snapshot(leg,'stop')['Cockpit_02_F'],atol=2.e-8,rtol=0)
        self.assertNotIn('Cockpit_02_F',m['done'])

    def test_packets_hand_over_exact_pose(self):
        sizes={'A01':(4,4),'A02':(7,8),'F01':(6,5),'C01':(8,10),
               'M01':(6,5),'M07':(7,8),'M24':(4,4),'M25':(7,8)}
        records=read_table('Preparation')
        self.assertEqual(len(records),52)
        self.assertEqual(sum(int(r['pairs']) for r in records),65)
        self.assertEqual(sum(r['pairs']!='0' for r in records),47)
        self.assertEqual({r['poses'] for r in records},{'17'})
        self.assertEqual({r['unresolved'] for r in records},{'0'})
        self.assertEqual({r['guide_sha256'] for r in records},{digest(OUT/'Guide.json')})
        rows={(r['anchor'],int(r['action'])):r for r in records}
        for mode,pages in self.data['modes'].items():
            manual={s['id']:s for s in self.guide[mode]['steps']}
            for s in pages:
                key=s['id']
                self.assertEqual(sizes.pop(key),(len(s['done']),len(s['actions'])))
                self.assertEqual('Cockpit_02_F' in s['done'],key=='C01')
                previous={k:unpack(s['loose'][k]) if k in s['loose'] else EYE for k in s['done']}
                for i,(_,start,end,action) in enumerate(fixtures([s]),1):
                    self.assertEqual(set(start),set(s['done']))
                    for k in start:
                        np.testing.assert_allclose(start[k],previous[k],atol=2.e-8,rtol=0)
                    previous=end
                    if action:
                        row=rows.pop((key,i))
                        self.assertEqual(row['mode'],mode)
                        self.assertEqual(int(row['pairs']),len(action['mates']))
                        self.assertEqual(row['insert'],action['label'][0])
                        self.assertEqual(row['reverse_en'],action['reverse'][1])
                first=snapshot(manual[key]['actions'][0],'start')
                self.assertEqual(set(first),set(previous))
                for k in first:
                    np.testing.assert_allclose(previous[k],first[k],atol=2.e-8,rtol=0)
        self.assertFalse(sizes or rows)


if __name__=='__main__':
    unittest.main()
