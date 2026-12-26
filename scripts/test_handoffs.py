"""A transfer may carry an assembly but may not hide or break its connections."""
import unittest
import numpy as np

from handoffs import Workbench, EYE, relocation, snapshot


def shift(x):
    result=EYE.copy()
    result[0,3]=x
    return result


class Transfers(unittest.TestCase):
    def test_changes_on_the_bench(self):
        bench=Workbench('Fixture',lambda a,b,rel:abs(rel[3])<.1)
        home={'a':EYE,'b':EYE,'c':shift(2.)}
        bench.check('T01',1,home,home)
        moved={'a':shift(.5),'b':shift(.5),'c':shift(2.)}
        bench.check('T01',2,moved,moved)
        self.assertEqual(len(bench.rows),1)
        self.assertEqual(bench.rows[0]['parts'],'a b')
        self.assertEqual(bench.rows[0]['retained_pairs'],1)
        with self.assertRaisesRegex(ValueError,'out of view'):
            bench.check('T01',3,{'b':shift(.5)},{'b':shift(.5)})
        with self.assertRaisesRegex(ValueError,'still connected'):
            bench.check('T01',4,{**moved,'b':shift(1.)},moved)
        with self.assertRaisesRegex(ValueError,'fit changes'):
            bench.check('T01',5,{**moved,'c':shift(.5)},moved)

    def test_orientations_and_link_lengths(self):
        first={'case':EYE,'rod':shift(1.)}
        after={'case':shift(1.),'rod':shift(2.)}
        edges={('case','rod')}
        self.assertEqual(relocation(first,after,edges)[0],['case','rod'])
        for bad in (shift(2.1),np.diag([-1.,1.,1.,1.]),np.diag([1.,.9,1.,1.])):
            with self.assertRaises(ValueError):
                relocation(first,{**after,'rod':bad},edges)
        for bad in (np.diag([-1.,1.,1.,1.]),np.diag([1.,.9,1.,1.])):
            with self.assertRaises(ValueError):
                relocation(first,{k:bad@v for k,v in first.items()},edges)

    def test_m16_treats_foot_and_barrel_as_one_mechanism(self):
        from installation import compile_guide
        mode=compile_guide(True,('Combined',))['modes']['Combined']
        step=next(p for p in mode['steps'] if p['id']=='M16')
        for i in (3,9):
            free,insert,latch=step['actions'][i:i+3]
            self.assertTrue(free['free'])
            self.assertNotIn('cycle',free)
            self.assertNotIn('Cockpit_01',free['shown'])
            self.assertEqual(len(free['shown']),3)
            self.assertEqual(len(latch['locks']),1)
            self.assertIn('Cockpit_01',latch['shown'])
            moved,delta,error=relocation(snapshot(free,'stop'),snapshot(insert,'start'),set())
            self.assertEqual(moved,free['shown'])
            self.assertLess(error,1.e-9)
            self.assertIsNone(relocation(snapshot(insert,'stop'),snapshot(latch,'start'),set()))
            self.assertTrue(np.allclose(delta[:3,:3],np.eye(3)))


if __name__=='__main__':
    unittest.main()
