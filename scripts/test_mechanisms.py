"""Kinematic invariants. The manufacturing fits are deliberately independent."""
from dataclasses import replace
import json
import math
import unittest

from assembly_review import (Compression, Joint, Slide, assemble, obstacles, operands, prepared,
                             releases, routes, verify_route)
from actuators import Actuator, BraceTravel, ARM_PULL, RISE, OPEN
from carriage import CARRIAGE
from lift_off import BEARINGS, limits
from mechanism_check import read
from motion_check import fixture_spec, parameters, brace_spec, certify
from placements import MODEL, canonical, layouts, translate
from retainers import CATCHES, PINS, FIT
from saddle import CUPS
from solid_mesh import ROOT, Manifold, arrays, np


def catalog():
    index=json.loads((ROOT/'manifests/Parts.json').read_text(encoding='utf-8-sig'))
    poses=layouts({k:v['group'] for k,v in index['meshes'].items()})
    steps=read('Steps')
    result={}
    for mode in MODEL['modes']:
        manifest=json.loads((ROOT/f'manifests/{mode}.json').read_text(encoding='utf-8-sig'))
        groups,_=assemble(mode,[r for r in steps if r['mode']==mode],
                          dict(parts=manifest,pairs=[],surface_only=[]))
        result[mode]=groups,list(routes(mode,groups))
    return poses,result


class Mechanisms(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.poses,cls.compiled=catalog()

    def motion(self,mode,name):
        return next(path[-1] for path in self.compiled[mode][1] if path[1]==name)

    def test_every_step_and_every_latch(self):
        released=set()
        deflections=set()
        for mode,(groups,entries) in self.compiled.items():
            self.assertEqual(set(groups),{r[0] for r in entries})
            self.assertEqual(len(entries),len({r[1] for r in entries}))
            for s,name,unit,a,b,values,motion in entries:
                self.assertLessEqual(a|b,operands(mode,s,groups),(mode,s,name))
                verify_route(a,b,motion)
                self.assertEqual(min(values),0.)
                self.assertGreater(max(values),0.)
                self.assertTrue(all(math.isfinite(v) for v in values))
                self.assertIn(unit,('deg','BU','ratio'))
                for j in releases(motion):
                    self.assertEqual(mode,j.mode)
                    released.add(j)
                if isinstance(motion,Compression):
                    self.assertEqual(unit,'ratio')
                    self.assertEqual(max(values),1.)
                    self.assertEqual(s,motion.catch.step)
                    deflections.add(motion.catch)
                for spec in [fixture_spec(motion),brace_spec(motion)]:
                    if spec:
                        json.loads(spec)
        self.assertEqual(released,deflections)
        self.assertTrue(set(CATCHES)<=released)
        self.assertIn(CARRIAGE,released)
        self.assertEqual({k.pin for k in CATCHES},set(PINS))

    def test_paired_datums(self):
        for j in CATCHES:
            p=self.poses[j.mode]
            self.assertEqual(canonical(j.male),j.shape.master)
            np.testing.assert_allclose(p[j.female]@j.socket,p[j.male]@j.shape.frame,atol=1.e-11)
            np.testing.assert_allclose(j.world,p[j.female]@j.socket,atol=1.e-11)
            self.assertGreater(j.shape.lip,FIT['bearing'])
            self.assertGreater(j.depth,j.shape.shoulder)
            if j.pin=='clevis':
                # A24/25 are through bearings. The pilot protrudes into
                # A11 beyond the bead shoulder. Verify it lands in A11.
                self.assertLess(j.depth,j.shape.end)
                point=(np.linalg.inv(p['Armor_11'])@j.world)@np.array((0.,0.,j.shape.end,1.))
                self.assertTrue(.144<abs(point[0])<.335)
                np.testing.assert_allclose(point[1:3],(.14,1.67),atol=1.e-11)
                self.assertGreater(.087-j.shape.radius,FIT['bearing'])
            else:
                self.assertGreater(j.depth,j.shape.end)
            self.assertLess(j.entry+.013,j.shape.ramp_start-.005)
        for key in BEARINGS:
            half,mouth=limits(key)
            self.assertTrue(half<mouth<BEARINGS[key]['radius'])
        for cup in CUPS.values():
            self.assertTrue(0.<cup.slit<cup.outer-cup.radius)
            self.assertGreater(cup.undercut,FIT['bearing'])
        self.assertGreater(CARRIAGE.root,CARRIAGE.crest)

    def test_invalid_geometry_and_loads_fail_closed(self):
        pin=PINS['head_post']
        with self.assertRaises(ValueError):
            replace(pin,press=pin.half_slot)
        with self.assertRaises(ValueError):
            replace(pin,axis=pin.bend)
        with self.assertRaises(ValueError):
            replace(CARRIAGE,stroke=.001)
        with self.assertRaises(ValueError):
            Joint((0,0,0),(1,1,0))
        for k in (*PINS.values(),CARRIAGE,*CUPS.values()):
            for ratio in [-.001,1.01,math.inf,math.nan]:
                with self.assertRaises(ValueError):
                    k.deflect(np.zeros((3,3)),ratio)

    def test_mirror_springs_close_without_passing_through(self):
        for pin in PINS.values():
            tip=np.array([[0.,sign*pin.half_slot,pin.crest] for sign in (1.,-1.)])
            self.assertTrue(np.array_equal(pin.deflect(tip,0.),tip))
            closed=pin.deflect(tip,1.)
            np.testing.assert_allclose(closed[:,1],
                                       [pin.half_slot-pin.press,pin.press-pin.half_slot])
            self.assertGreater(closed[0,1],closed[1,1])
            np.testing.assert_array_equal(pin.deflect(np.zeros((2,3))),0.)

    def test_c03_two_hook_stages_are_continuous(self):
        groups,records=self.compiled['Cockpit']
        left,right=[next(r for r in records if r[1]=='seat hook '+side) for side in ('L','R')]
        a,b=left[-1],right[-1]
        self.assertEqual(a.setup,b.setup[:-1])
        ids,pose,degrees=b.setup[-1]
        self.assertEqual(set(ids),groups['C02'])
        np.testing.assert_allclose(pose.matrix(degrees),a.matrix(max(left[-2])))
        forward=self.motion('Cockpit','clear hooks')
        np.testing.assert_allclose(b.matrix(max(right[-2]))@a.matrix(max(left[-2])),
                                   translate(z=forward.setup[-1][2]-a.setup[-1][2]),atol=1.e-11)
        push=self.motion('Cockpit','lift hooks')
        self.assertEqual(len(push.release),2)
        self.assertEqual(a.setup[-1][2],max(next(r for r in records if r[1]=='lift hooks')[5]))
        self.assertGreater(a.matrix(degrees)[2,0],0.)
        self.assertTrue(self.motion('Cockpit','close canopy').release)
        self.assertEqual(parameters(self.motion('Cockpit','installed canopy -RX'))['squeeze'],
                         'Cockpit_02_E canopy_lock held')

    def test_both_kits_open_the_same_cradle(self):
        from installation import transform,compile_guide
        from guide_check import fixtures,law
        modes=compile_guide(True,('Frame','Combined'))['modes']
        def start_pose(mode):
            a=modes[mode]['steps'][0]['actions'][0]
            pose=fixtures(a)
            for r in a['runs']:
                for k in r['moving']:
                    pose[k]=transform(law(r),r['start'])@pose.get(k,np.eye(4))
            parts={k:pose.get(k,np.eye(4))@self.poses[mode][k] for k in a['shown']}
            base=np.linalg.inv(parts['Frame_03_C'])
            return {k:base@m for k,m in parts.items()}
        left,right=map(start_pose,('Frame','Combined'))
        self.assertEqual(set(left),set(right))
        self.assertEqual(len(left),6)
        for k,pose in left.items():
            np.testing.assert_allclose(pose,right[k],atol=3.e-10,err_msg=k)
        np.testing.assert_allclose(left['Frame_03_Neck'],left['Frame_03_A'],atol=1.e-10)

    def test_hinged_shell_is_pulled_on_the_open_axis(self):
        from helmet_links import ANGLE,FLAT,GAP,R
        from installation import transform
        self.assertTrue(0.<FLAT<FLAT+GAP<R)
        for mode in ('Armor','Combined'):
            for side in ('L','R'):
                op=self.motion(mode,'side panel '+side+' release')
                turn=self.motion(mode,'side swing '+side)
                self.assertEqual(op.initial,(turn,ANGLE))
                self.assertIn(((op.release.male,),turn,ANGLE),op.fixtures)
                np.testing.assert_allclose(transform(turn,ANGLE)[:3,:3]@op.release.world[:3,2],
                                           op.direction,atol=1.e-10)
                self.assertEqual(op.release.female,'Armor_01_'+side)
                self.assertEqual(op.release.male,'Armor_01_Arm_'+side)

    def test_front_and_rear_actuators(self):
        for mode in ('Frame','Combined'):
            for side in ('L','R'):
                for end in ('Front','Rear'):
                    a=Actuator(mode,end,side)
                    np.testing.assert_allclose(a.poses[a.sleeve][:3,2],a.axis,atol=1.e-10)
                    self.assertGreater((a.extension(OPEN)[0]-a.axis[0])*a.sign,0.)
                    np.testing.assert_allclose(a.joint().matrix(OPEN)@np.r_[a.pivot,1.],
                                               np.r_[a.pivot,1.],atol=1.e-10)
                if mode=='Combined':
                    op=self.motion(mode,'swing link '+side)
                    self.assertEqual(op.setup[0][-1],ARM_PULL)
                    self.assertEqual(op.fixtures[0][-1],ARM_PULL)
                    self.assertNotEqual(op.setup[0][0],op.fixtures[0][0])

    def test_no_stretch_on_parallel_hinges(self):
        for side in ('L','R'):
            top=self.motion('Combined','brace rod '+side)
            foot=self.motion('Combined','brace case '+side)
            self.assertIsInstance(top,BraceTravel)
            self.assertIsInstance(foot,BraceTravel)
            a,b=np.asarray(top.joint.center),np.asarray(foot.joint.center)
            v0=b-a
            for h in np.linspace(0.,RISE,23):
                axis=top.joint.matrix(top.angle(h))[:3,:3]@v0
                total=axis*(1.-top.stroke(h)/np.linalg.norm(v0))
                np.testing.assert_allclose(a+total,b+(0.,0.,h),atol=1.e-10)
                self.assertAlmostEqual(top.angle(h),foot.angle(h))
                self.assertTrue(0.<=top.stroke(h)<=h+1.e-12)
            with self.assertRaises(ValueError):
                replace(top,drop=RISE)

    def test_prepared_joint_speed_detects_remote_obstacle(self):
        # The slide increases the actual radius almost one hundredfold.
        p=Manifold.cube((.01,.01,.01),True).translate((0.,.03,0.))
        j=Joint((0.,0.,0.),(1.,0.,0.),setup=((('arm',),Slide((0.,1.,0.)),3.),))
        moved=prepared('arm',j,p)
        stop=j(moved,18.23)
        with self.assertRaisesRegex(ValueError,'unresolved'):
            certify('arm',moved,arrays(p)[0],{'stop':stop},j,0.,50.)
        with self.assertRaisesRegex(ValueError,'Invalid pose'):
            verify_route({'wrong'},{'stop'},j)
        with self.assertRaisesRegex(ValueError,'fixture'):
            obstacles({'stop'},replace(j,fixtures=j.setup),lambda k:p)


if __name__=='__main__':
    unittest.main()
