"""Small adversarial regression tests for the geometry gates, outside Blender."""
import json
import unittest

from solid_mesh import ROOT, Manifold, arrays, np
from solid_check import check_mesh, clearance, required_interfaces
from solid_build import exterior
from assembly_review import Hinge, Slide, obstacles
from motion_check import certify, parameters
from placements import MODEL, REPEATS, canonical, installed, layouts


def entry(b):
    return b,*arrays(b)[:2]


class TestSolids(unittest.TestCase):
    def setUp(self):
        self.body=Manifold.cube([1.,1.,1.])
        self.v,self.f,_=arrays(self.body)

    def test_closed_outward_mesh(self):
        result=check_mesh('cube',self.v,self.f)
        self.assertAlmostEqual(result.volume(),1.)

    def test_missing_repeated_and_reversed_faces(self):
        for tris in (self.f[:-1],np.vstack((self.f,self.f[0])),self.f[:,::-1].copy()):
            with self.assertRaises(ValueError):
                check_mesh('bad shell',self.v,tris)

    def test_floating_solid_and_loose_vertex(self):
        with self.assertRaises(ValueError):
            check_mesh('two islands',np.vstack([self.v,self.v+2]),np.vstack([self.f,self.f+8]))
        with self.assertRaises(ValueError):
            check_mesh('loose point',np.vstack([self.v,[2,2,2]]),self.f)

    def test_sealed_negative_surface_and_open_bore(self):
        # A nested negative island is one material volume with two boundaries.
        inner=Manifold.cube([.1]*3).translate([.45]*3)
        points,faces,_=arrays(self.body-inner)
        tags=np.arange(len(faces))
        with self.assertRaisesRegex(ValueError,'internal shell'):
            check_mesh('trapped',points,faces)
        v,f,paint,percent=exterior('stock',points,faces,tags)
        np.testing.assert_array_equal(v[f],points[faces[paint]])
        self.assertAlmostEqual(percent,.1)
        self.assertAlmostEqual(check_mesh('filled',v,f).volume(),1.)
        slot=Manifold.cube([.1,.1,2.]).translate([.45,.45,-.5])
        bore=arrays(self.body-slot)
        self.assertEqual(exterior('through',*bore)[-1],0.)
        self.assertAlmostEqual(check_mesh('through',*bore[:2]).volume(),.99)

    def test_reject_large_pockets_and_separate_stock(self):
        with self.assertRaisesRegex(ValueError,'trapped cavity'):
            exterior('large',*arrays(self.body-Manifold.cube([.5]*3).translate([.25]*3)))
        with self.assertRaisesRegex(ValueError,'floating'):
            exterior('two',*arrays(self.body+self.body.translate((2.,0.,0.))))
        # A disconnected negative surface outside the stock is never a void.
        with self.assertRaisesRegex(ValueError,'strictly inside'):
            exterior('negative',np.vstack([self.v,self.v+2]),
                     np.vstack([self.f,self.f[:,::-1]+8]),np.zeros(24))

    def test_internal_and_external_overlaps(self):
        # Fully contained bodies have no crossing triangles.
        for b in (self.body.translate((.5,0,0)),self.body.translate((1.,0,0)),
                  Manifold.cube([.2]*3).translate([.4]*3)):
            with self.assertRaises(ValueError):
                clearance('bad fit',{'a':entry(self.body),'b':entry(b)})
        with self.assertRaises(ValueError):
            check_mesh('self hit',np.vstack([self.v,self.v+.25]),np.vstack([self.f,self.f+8]))

    def test_contact_graph(self):
        graph={'a':entry(self.body),'b':entry(self.body.translate([1.001,0,0]))}
        summary,links=clearance('valid',graph)
        self.assertEqual(summary['attachment_groups'],1)
        self.assertAlmostEqual(links[0][2],.001)
        graph['c']=entry(self.body.translate([3.,0,0]))
        with self.assertRaises(ValueError):
            clearance('floating part',graph)

    def test_direct_witness_is_required(self):
        rules={'head':{'modes':['Armor'],'pairs':[['left','right']]}}
        links=[('left','middle',.0006),('middle','right',.0007)]
        self.assertEqual(required_interfaces('Frame',links,rules),[])
        with self.assertRaisesRegex(ValueError,'missing direct interface'):
            required_interfaces('Armor',links,rules)
        links.append(('right','left',.0008))
        self.assertEqual(required_interfaces('Armor',links,rules),[('head','left','right',.0008)])

    def test_continuous_slide_detects_a_short_midstroke_collision(self):
        # A 0.1%-wide obstacle between disjoint endpoints and away from the midpoint.
        body=Manifold.cube([.001,.006,.006])
        points=arrays(body)[0]
        gap=body.translate((.27351,0,0))
        slide=Slide((1,0,0))
        for t in (0,.25,.5,.75,1):
            self.assertTrue((slide(body,t)^gap).is_empty())
        with self.assertRaisesRegex(ValueError,'unresolved'):
            certify('slider',body,points,{'pin':gap},slide,0.,1.)
        result=certify('slider',body,points,{'pin':gap.translate((0,.0065,0))},slide,0.,1.)
        self.assertGreater(result['queries'],0)

    def test_hinge_bounds_and_containment(self):
        arm=Manifold.cube([.01,.01,.01],True).translate((0,1,0))
        pts=arrays(arm)[0]
        rotation=Hinge((0,0,0),0,-1)
        stop=rotation(arm,13.375)
        with self.assertRaisesRegex(ValueError,'unresolved'):
            certify('door',arm,pts,{'stop':stop},rotation,0.,90.)
        self.assertGreater(certify('door',arm,pts,{'stop':stop.translate((.0108,0,0))},
                                  rotation,0.,90.)['queries'],0)
        with self.assertRaisesRegex(ValueError,'pre-rotation'):
            certify('tilt',arm,pts,{'box':Manifold.cube([3.]*3,True)},
                    Slide((0,0,1),(rotation,20.)),0.,.25)

    def test_stationary_hatch_is_open_before_the_slide(self):
        # Closed, the hatch blocks the slider near the middle of its stroke.
        tray=Manifold.cube([.12]*3, True).translate((0.,1.,0.))
        hatch=Manifold.cube([.15]*3, True).translate((.5,1.,0.))
        hinge=Hinge((.5,0.,0.),0,-1)
        closed=Slide((1,0,0))
        opened=Slide((1,0,0),stationary=(('leaf',),hinge,90.))
        get={'leaf':hatch}.__getitem__
        points=arrays(tray)[0]
        with self.assertRaisesRegex(ValueError,'unresolved'):
            certify('tray',tray,points,obstacles({'leaf'},closed,get),closed,0.,1.)
        fixed=obstacles({'leaf'},opened,get)
        self.assertGreater(certify('tray',tray,points,fixed,opened,0.,1.)['intervals'],0)
        self.assertIn('leaf | axis -1 0 0 | pivot BU 0.5 0 0 | deg 90',parameters(opened)['pre_rotation'])
        with self.assertRaisesRegex(ValueError,'stationary'):
            obstacles(set(),opened,get)
        with self.assertRaisesRegex(ValueError,'pre-rotation'):
            certify('tray',fixed['leaf'],arrays(fixed['leaf'])[0],fixed,opened,0.,1.)

    def test_rigid_inventory_and_reuse(self):
        index=json.loads((ROOT/'manifests/Parts.json').read_text(encoding='utf-8'))
        masters=index['meshes']
        poses=layouts({key:data['group'] for key,data in masters.items()})
        solo=set()
        for mode,matrices in poses.items():
            self.assertEqual(len(matrices),MODEL['part_counts'][mode])
            for key,m in matrices.items():
                self.assertIn(canonical(key),masters)
                self.assertAlmostEqual(np.linalg.det(m),1.)
                np.testing.assert_allclose(m[:3,:3].T @ m[:3,:3],np.eye(3),atol=1e-10)
            if mode!='Combined':
                self.assertFalse(solo & matrices.keys())
                solo.update(matrices)
        self.assertEqual(solo,set(masters)|REPEATS.keys())
        self.assertLessEqual(poses['Combined'].keys(),solo)
        self.assertFalse(installed('Cockpit_02_F','Cockpit'))
        self.assertTrue(installed('Cockpit_02_F','Combined'))
        self.assertNotIn('Cockpit_02_E',poses['Combined'])
        rods={canonical(k) for k in poses['Combined'] if k.startswith('Frame_17_')}
        self.assertEqual(rods,{'Frame_17_Front_L'})


if __name__=='__main__':
    unittest.main()
