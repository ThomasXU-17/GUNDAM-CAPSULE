"""Handoffs between the three booklets and the combined model."""
import csv
import json
import unittest

from changeover import begin, digest, moves, plan
from handoffs import EYE, Workbench
from installation import ROOT, OUT
from solid_mesh import np


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


class Conversion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.books=read(OUT/'Guide.json')['modes']
        cls.swap=read(OUT/'Changeover.json')
        cls.notes=read(ROOT/'configs/guide_notes.json')
        with (OUT/'Changeover.csv').open(encoding='utf-8-sig',newline='') as stream:
            cls.rows=list(csv.DictReader(stream))

    def test_coverage(self):
        self.assertFalse(self.swap['draft'])
        names={'references/data/engineering/assembly/Guide.json','references/data/engineering/assembly/Changeover.csv',
               'manifests/assets.json','scripts/changeover.py','scripts/handoffs.py','configs/guide_notes.json'}
        self.assertEqual({k:digest(k) for k in names},self.swap['inputs'])
        self.assertEqual({m:plan(b) for m,b in self.books.items()},self.swap['modes'])
        pages=self.swap['modes']
        self.assertEqual({k:(len(v),sum(map(len,v.values()))) for k,v in pages.items()},
            {'Armor':(16,42),'Frame':(11,37),'Cockpit':(11,41),'Combined':(34,143)})
        self.assertEqual(self.notes['titles'].keys(),{s['id'] for b in self.books.values() for s in b['steps']})
        for p in self.notes.values():
            if p is self.notes['bypass']:
                continue
            for pair in p.values():
                self.assertIn(len(pair),(2,4))
                self.assertTrue(all(isinstance(t,str) and t.strip() for t in pair))
        omitted=0
        for m,book in self.books.items():
            for s in book['steps']:
                key=s['id']
                for a,b in self.notes['bypass'].get(key,[]):
                    self.assertTrue(set(range(a,b+1)).isdisjoint(pages[m].get(key,[])))
                    omitted+=b+1-a
        # The 46 existing inspection moves and 34 reversible helmet
        # moves are skipped. None removes a piece during changeover.
        helmets={'A17':(2,17),'M36':(7,24)}
        for step,(lo,hi) in helmets.items():
            self.assertIn([lo,hi],self.notes['bypass'][step])
            actions=next(s['actions'] for b in self.books.values() for s in b['steps'] if s['id']==step)
            self.assertEqual(len(actions),hi)
            self.assertTrue(all(a['demo'] and all(r['path'].startswith('installed ')
                                for r in a['runs']) for a in actions[lo-1:]))
        self.assertEqual(omitted,46+sum(hi-lo+1 for lo,hi in helmets.values()))

    def test_inventory(self):
        inventory={r['id'] for m in ('Armor','Frame','Cockpit')
                   for r in read(ROOT/'manifests'/(m+'.json'))}
        used={r['id'] for r in read(ROOT/'manifests/Combined.json') if r['installed']}
        carried=[k for r in self.rows for k in r['parts'].split()]
        self.assertEqual(len(self.rows),76)
        self.assertEqual(len(carried),114)
        self.assertEqual(set(carried),(used-{'Cockpit_02_F'})|{'Cockpit_02_E'})
        self.assertEqual(set(self.swap['parked']),inventory-used-{'Cockpit_02_E'})
        groups=[dict(standalone=r['standalone'],combined=r['combined'],keys=r['parts'].split())
                for r in self.rows if int(r['count'])>1]
        self.assertEqual(groups,self.swap['groups'])
        self.assertEqual(len(groups),18)
        self.assertEqual(set(self.notes['groups']),{g['keys'][0] for g in groups})
        self.assertIn(['Armor_06_L','Armor_06_R','Armor_17'],[g['keys'] for g in groups])
        self.assertIn(['Cockpit_02_B','Cockpit_02_G','Cockpit_09'],[g['keys'] for g in groups])
        self.assertIn(['Cockpit_02_A','Cockpit_02_C','Cockpit_02_D','Cockpit_02_E','Cockpit_02_H'],
                      [g['keys'] for g in groups])

    def test_registration(self):
        start={k:set(a) for m,book in self.books.items()
               for k,a,_ in moves(book,self.swap['modes'][m])}
        for r in self.rows:
            keys=r['parts'].split()
            self.assertEqual(int(r['count']),len(keys))
            self.assertTrue(set(keys)<=start[r['standalone']] & start[r['combined']])
            self.assertLess(float(r['rigid_error']),2.e-8)
            self.assertLess(float(r['max_vertex_error_BU']),1.e-5)
            matrix=np.array(r['transform'].split(),float).reshape(3,4)
            self.assertTrue(np.isfinite(matrix).all())
            np.testing.assert_allclose(matrix[:,:3].T@matrix[:,:3],np.eye(3),rtol=0,atol=1.e-9)
            self.assertAlmostEqual(np.linalg.det(matrix[:,:3]),1.,places=9)

    def test_unfold_in_hand(self):
        mode='Cockpit'
        steps=list(moves(self.books[mode],{'C06':self.swap['modes'][mode]['C06']}))
        self.assertEqual([s[0] for s in steps],['C06.door.7','C06.door.6','C06.5','C06.6','C06.7'])
        keys={'Cockpit_17','Cockpit_17_Door_L','Cockpit_17_Door_R'}
        for j in (0,1):
            for mark in (1,2):
                self.assertEqual(set(steps[j][mark]),keys)
                for k in keys:
                    np.testing.assert_allclose(steps[j][mark][k],steps[-1-j][3-mark][k],atol=2.e-8)
        for k in keys:
            np.testing.assert_allclose(steps[0][2][k],steps[1][1][k],atol=2.e-8)

    def test_no_hidden_release_or_slide(self):
        def fixture():
            work=Workbench('test',lambda a,b,r: abs(r[3])<1.)
            work.observe({'jaw':EYE,'pin':EYE},'start')
            return work
        for x,error in [(.3,'unseen joint motion'),(2.,'a fit changed out of view')]:
            pin=EYE.copy()
            pin[0,3]=x
            with self.assertRaisesRegex(ValueError,error):
                begin(fixture(),{'jaw':EYE,'pin':pin},'next')


if __name__=='__main__':
    unittest.main()
