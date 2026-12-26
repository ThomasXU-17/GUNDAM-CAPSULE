"""Independent fixtures for the support and balance diagnostics."""
import unittest

from solid_mesh import Manifold, arrays, np
from support_check import balance, intersections, supports, STROKE


def box(centre, size=(1.,1.,1.)):
    return Manifold.cube(size,True).translate(centre)


class SupportTests(unittest.TestCase):
    def test_bearing_graph(self):
        gap = STROKE/3
        groups = dict(base=box((0.,0.,.5)),top=box((0.,0.,1.5+gap)),
                      slide=box((1.+gap,0.,1.5+gap)),remote=box((0.,0.,3.)))
        hits = intersections(groups)
        self.assertEqual(set(hits['top']['-Z']),{'base'})
        self.assertEqual(hits['base']['+Z']['top'],hits['top']['-Z']['base'])
        self.assertEqual(set(hits['top']['+X']),{'slide'})
        self.assertFalse(hits['slide']['-Z'])
        self.assertTrue(all(not v for v in hits['remote'].values()))

    def test_only_paths_to_the_table_count(self):
        links = {'left':{'right'},'right':{'left'},'sole':set(),'pin':{'sole'}}
        self.assertEqual(supports(links,['sole']),{'sole':('sole',),'pin':('pin','sole')})
        links['right'].add('pin')
        self.assertEqual(supports(links,['sole'])['left'],('left','right','pin','sole'))

    def test_projection_and_tipping(self):
        base = arrays(box((0.,0.,.5),(2.,2.,1.)))[:2]
        payload = arrays(box((.5,0.,2.),(1.,1.,2.)))[:2]
        v,c,z,feet,hull,margin = balance(dict(a=base,b=payload))
        self.assertEqual(set(feet),{'a'})
        np.testing.assert_allclose(c,[1/6,0.,1.],atol=1.e-12)
        self.assertAlmostEqual(v['a'],4.)
        self.assertAlmostEqual(margin,5/6)
        self.assertAlmostEqual(hull.volume,4.)
        self.assertAlmostEqual(z,0.)
        with self.assertRaisesRegex(ValueError,'polygon'):
            balance(dict(a=base,b=arrays(box((4.,0.,2.),(2.,2.,2.)))[:2]))


if __name__=='__main__':
    unittest.main()
