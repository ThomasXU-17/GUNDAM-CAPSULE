"""Regression checks for the five balls, telescoping stroke and packing groups."""
import csv
import hashlib
import json
from pathlib import Path
import unittest

import numpy as np

from neck import LIMITS, TOOL, mount
from placements import canonical

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT/'references/data/engineering/assembly'


def rows(name):
    with (BOOK/(name+'.csv')).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


class NeckTest(unittest.TestCase):
    def test_layout_and_rigid_endpoints(self):
        for mode in ('Armor','Cockpit'):
            with self.assertRaises(ValueError):
                mount(mode)
        self.assertLess(TOOL[0], LIMITS[0])
        self.assertLess(LIMITS[0], 0.)
        self.assertLess(0., LIMITS[1])
        self.assertLess(LIMITS[1], TOOL[1])
        for mode in ('Frame','Combined'):
            rig = mount(mode)
            rear = '21' if mode=='Frame' else '18'
            self.assertEqual([j.sleeve for j in rig.links],
                             ['Frame_19','Frame_20','Frame_'+rear+'_L','Frame_'+rear+'_R'])
            self.assertEqual({canonical(j.rod) for j in rig.links},{'Frame_17_Front_L'})
            for a in np.linspace(*LIMITS,49):
                pose = rig.poses(a)
                tilt = pose['Frame_15']
                pivot = np.r_[rig.pivot,1.]
                np.testing.assert_allclose(tilt@pivot,pivot,atol=1.e-12)
                stroke=[]
                for leg in rig.links:
                    tip = pose[leg.rod]@np.r_[leg.top,1.]
                    heel = pose[leg.sleeve]@np.r_[leg.foot,1.]
                    np.testing.assert_allclose(tip,tilt@np.r_[leg.top,1.],atol=1.e-12)
                    delta = heel[:3]-tip[:3]
                    stroke.append(np.linalg.norm(delta)-leg.length)
                    for k in (leg.rod,leg.sleeve):
                        r=pose[k][:3,:3]
                        np.testing.assert_allclose(r.T@r,np.eye(3),atol=1.e-12)
                        self.assertAlmostEqual(np.linalg.det(r),1.)
                        np.testing.assert_allclose(r@leg.axis,delta/np.linalg.norm(delta),atol=1.e-12)
                        np.testing.assert_allclose(r@leg.pin,leg.pin,atol=1.e-12)
                    self.assertLess(np.linalg.norm(np.cross(heel[:3]-leg.foot,leg.pin)),1.e-12)
                    self.assertLess(abs(np.dot(delta,leg.pin)),1.e-12)
                self.assertAlmostEqual(stroke[0],stroke[1])
                self.assertAlmostEqual(stroke[2],stroke[3])
                if abs(a)>1.e-8:
                    self.assertLess(a*stroke[0],0.)
                    self.assertGreater(a*stroke[2],0.)
            for matrix in rig.poses(0.).values():
                np.testing.assert_allclose(matrix,np.eye(4),atol=1.e-12)

    def test_tilted_retention(self):
        locks=json.loads((BOOK/'PitchLocks.json').read_text(encoding='utf8'))
        self.assertEqual(set(locks['modes']),{'Frame','Combined'})
        self.assertIn('references/data/engineering/assembly/Pitch.json',locks['inputs'])
        self.assertIn('scripts/neck_retention.py',locks['inputs'])
        for path,expected in locks['inputs'].items():
            data=(ROOT/path).read_bytes().replace(b'\r\n',b'\n')
            self.assertEqual(hashlib.sha256(data).hexdigest(),expected,path)
        for mode,book in locks['modes'].items():
            keys={'Frame_07','Frame_08','Frame_03_Neck'}|{l.rod for l in mount(mode).links}
            self.assertEqual(len(book['catches']),13)
            np.testing.assert_allclose([p['angle_deg'] for p in book['catches']],np.linspace(*LIMITS,13))
            for test in book['catches']:
                self.assertEqual(set(test['forced_overlap_BU3']),keys)
                self.assertTrue(all(v>1.e-10 for v in test['forced_overlap_BU3'].values()))
            self.assertEqual([r['angle_deg'] for r in book['endpoints']],LIMITS)
            for row in book['endpoints']:
                self.assertEqual({r['axis'] for r in row['axes']},{s+a for a in 'XYZ' for s in '+-'})
                allowed={'+X':'Frame_08_Rim','-X':'Frame_07_Rim'} if mode=='Frame' else {}
                for axis in row['axes']:
                    free=axis['axis'] in allowed
                    self.assertEqual(axis['rigidly_held'],not free)
                    self.assertEqual(axis['installed'],37 if mode=='Frame' else 114)
                    self.assertEqual(axis['single_exits'],int(free))
                    self.assertEqual(axis['group_exits'],0)
                self.assertCountEqual([(p['axis'],p['members']) for p in row['probes']
                                       if p['status']=='clear'],allowed.items())
                for probe in row['probes']:
                    if probe['status']!='clear':
                        self.assertEqual(probe['status'],'blocked')
                        self.assertGreater(float(probe['overlap_BU3']),0.)
                if mode=='Frame':
                    core=row['without_surrounds']
                    self.assertEqual(len(core['axes']),6)
                    for axis in core['axes']:
                        self.assertEqual(axis['installed'],35)
                        self.assertTrue(axis['rigidly_held'])
                    for probe in core['probes']:
                        self.assertEqual(probe['status'],'blocked')
                        self.assertGreater(float(probe['overlap_BU3']),0.)

    def test_certified_pitch(self):
        data=json.loads((BOOK/'Pitch.json').read_text(encoding='utf8'))
        self.assertEqual(set(data['modes']),{'Frame','Combined'})
        for path,expected in data['inputs'].items():
            content=(ROOT/path).read_bytes().replace(b'\r\n',b'\n')
            self.assertEqual(hashlib.sha256(content).hexdigest(),expected,path)
        steps={row['step']:row for row in rows('Steps')}
        def members(step):
            s=steps[step]
            return set(s['parts'].split()).union(*(members(j) for j in s['join'].split()))
        for mode,source in [('Frame','F11'),('Combined','M35')]:
            rig=data['modes'][mode]
            self.assertEqual(set(rig['head']),members(source))
            self.assertEqual(set(rig['shown']),members(rig['step']))
            self.assertEqual(rig['limits'],LIMITS)
            self.assertEqual(len(rig['probes']),13)
            def records(name):
                return [r for r in rows(name) if r['mode']==mode]
            stops=records('PitchStops')
            self.assertEqual({r['stop'] for r in stops},{'Frame_03_Neck','Frame_06'})
            for r in stops:
                self.assertGreater(float(r['forced_overlap_BU3']),0.)
                self.assertGreater(float(r['gap_at_limit_BU']),0.)
                self.assertLess(abs(float(r['nominal_deg'])),abs(float(r['contact_probe_deg'])))
                self.assertLess(abs(float(r['contact_probe_deg'])),abs(float(r['overdrive_deg'])))
            self.assertEqual(len(records('Pitch')),52)
            self.assertEqual(len(records('PitchTravel')),2)
            for r in records('PitchTravel'):
                self.assertEqual(r['covered'],'True')
                self.assertGreater(int(r['intervals']),0)
            self.assertEqual(len(records('PitchSupport')),2)
            for r in records('PitchSupport'):
                self.assertEqual(r['installed'],r['supported'])
                self.assertGreater(float(r['margin_mm']),0.)
            profile=records('PitchBall')
            self.assertEqual(sum(int(r['samples']) for r in profile),165)
            for r in profile:
                self.assertLessEqual(float(r['max_error_BU']),2.e-6)
            measured=records('PitchCapture')
            self.assertEqual({r['rod'] for r in measured},{j['rod'] for j in rig['links']})
            for r in measured:
                for k in ('min_insertion_mm','min_bottom_clearance_mm','min_pin_engagement_mm'):
                    self.assertGreater(float(r[k]),0.)
        self.assertEqual({r['shield'] for r in rows('PitchShields')},{'Cockpit_05','Cockpit_06'})


if __name__=='__main__':
    unittest.main()
