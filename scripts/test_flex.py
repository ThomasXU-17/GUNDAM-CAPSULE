"""Regression tests for contact between samples and local folding at a hinge."""
import unittest

from flex_check import bounds, certify, np
from installation import spring_data
from retainers import CATCHES


class FlexTests(unittest.TestCase):
    def test_contact_between_good_endpoints(self):
        a=np.array([[0,0,0],[1,0,0],[0,1,0]],float)
        p=np.vstack([a,a+[.08,.08,.272]])
        end=p.copy()
        end[3:,2]-=1.
        f=np.array([[0,1,2],[3,4,5]])
        with self.assertRaisesRegex(ValueError,'Unresolved flexure'):
            certify(p,end,f)
        end[3:,2]=.0001
        self.assertEqual(certify(p,end,f)['swept_pairs'],0)

    def test_neighbour_folding_around_common_edge(self):
        p=np.array([[0,0,0],[1,0,0],[0,1,0],[.5,.4,-.33]])
        end=p.copy()
        end[3,2]+=.8
        f=np.array([[0,1,2],[1,0,3]])
        with self.assertRaisesRegex(ValueError,'Unresolved flexure'):
            certify(p,end,f)
        p[3,1]=end[3,1]=-.4
        self.assertEqual(certify(p,end,f)['edge'],1)

    def test_shared_corner_can_turn_but_not_overlap(self):
        p=np.array([[0,0,0],[1,0,0],[0,1,0],[1,0,1],[0,1,1]],float)
        end=p.copy()
        end[3:,2]=-1.
        f=np.array([[0,1,2],[0,3,4]])
        with self.assertRaisesRegex(ValueError,'Unresolved flexure'):
            certify(p,end,f)
        p[3:,:2]*=-1.
        end[3:,:2]*=-1.
        self.assertEqual(certify(p,end,f)['corner'],1)

    def test_bead_flats_use_the_same_rigid_end_in_the_player(self):
        hooks=[c for c in CATCHES if c.pin.startswith('hook_')]
        self.assertEqual(len(hooks),2)
        for j in hooks:
            p=j.shape
            self.assertEqual(spring_data(j)['crest'],p.flex_end)
            self.assertEqual(spring_data(j)['root'],p.flex_start)
            face=np.array([[.01976,.03761142,.08300011],
                           [.01976,.03240603,.07194423],
                           [.01976,.03696841,.08157017]])
            f=np.array([[0,1,2]])
            delta=p.deflect(face)-face
            np.testing.assert_allclose(delta[:,1],-p.press,atol=1.e-14)
            self.assertEqual(certify(face,face+delta,f)['moving_faces'],1)
            # A curved displacement across this short bevel folds it before
            # 30% compression even though no sampled area is exactly zero.
            bad=face.copy()
            bad[:,1]-=[.0065,.00523394,.00644557]
            with self.assertRaisesRegex(ValueError,'Unresolved flexure'):
                certify(face,bad,f)

    def test_swept_candidates_match_all_pairs(self):
        rng=np.random.default_rng(22)
        p=rng.random((144,3))
        q=p+rng.normal(0,.04,size=p.shape)
        f=np.arange(len(p)).reshape(-1,3)
        active=np.arange(len(f))%3==0
        lo=np.minimum(p,q)[f].min(axis=1)
        hi=np.maximum(p,q)[f].max(axis=1)
        want={(i,j) for i in range(len(f)) for j in range(i)
              if (active[i] or active[j]) and (lo[i]<=hi[j]).all() and (lo[j]<=hi[i]).all()}
        pairs=bounds(p,q,f,active)
        self.assertEqual(len(want),len(pairs))
        self.assertEqual({(max(pair),min(pair)) for pair in pairs},want)


if __name__=='__main__':
    unittest.main()
