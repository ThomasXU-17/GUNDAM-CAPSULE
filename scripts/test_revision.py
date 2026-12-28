"""Check the v0.3.9 handover from tracked inputs, without local review caches."""
from collections import Counter
import unittest

from revision_report import compile_rows, action_links
from revision_usage import ROOT, OUT, ASSEMBLY, read, table


class Handover(unittest.TestCase):
    def test_replies(self):
        receipts=[{k:str(v) for k,v in row.items()} for row,_ in compile_rows()]
        self.assertEqual(receipts,table('Receipts',OUT))
        self.assertEqual(Counter(r['priority'] for r in receipts),
                         {'P0':9,'P1':12,'P2':7,'P3':2,'核实':1})
        by_id={r['recommendation']:r for r in receipts}
        self.assertEqual(len(by_id),31)
        cases=table('Usage',OUT)
        placed={(r['mode'],r['part_id']):r for r in cases}
        self.assertEqual(len(placed),len(cases))
        self.assertEqual(len(cases),100)
        affected={p for r in receipts for p in r['parts'].split()}
        self.assertEqual(len(affected),51)
        for mode in ('Armor','Frame','Cockpit','Combined'):
            manifest=read(ROOT/'manifests'/(mode+'.json'))
            self.assertEqual({k for m,k in placed if m==mode},
                             {r['id'] for r in manifest if r['installed']} & affected)
        for (mode,part),r in placed.items():
            self.assertEqual(set(r['recommendations'].split()),
                             {k for k,case in by_id.items() if part in case['parts'].split()})
            self.assertGreater(float(r['static_gap_BU']),.0001)
            self.assertGreater(int(r['moving_ranges'])+int(r['fixed_ranges']),0)
        self.assertNotIn(('Combined','Frame_02'),placed)
        self.assertNotIn(('Combined','Cockpit_15'),placed)

    def test_action_links(self):
        cases=table('Usage',OUT)
        guide=read(ASSEMBLY/'Guide.json')
        prep=read(ASSEMBLY/'Preparation.json')
        swap=read(ASSEMBLY/'Changeover.json')
        notes=read(ROOT/'configs/guide_notes.json')
        labels=action_links(cases,guide,prep,swap,notes)
        by_step={s['id']:s for chapter in guide['modes'].values() for s in chapter['steps']}
        for row in cases:
            links=row['links']
            for kind,visits in links.items():
                for addr in visits:
                    self.assertTrue(addr.startswith(kind+'/'))
                    self.assertEqual(len(labels[addr]),2)
                    self.assertTrue(all(labels[addr]))
            # Removal skips short trials. A page number in the teardown
            # must convert back to the source action, including those skips.
            restored=[]
            for addr in links.get('remove',[]):
                _,sid,n=addr.split('/')
                actions=by_step[sid]['actions']
                skip=notes['bypass'].get(sid,[])
                valid=[i for i in range(1,len(actions)+1)
                       if all(i<a or i>b for a,b in skip)]
                pos=valid[-int(n)]
                self.assertEqual(actions[pos-1]['reverse'],labels[addr])
                restored.append(sid+'.'+str(pos))
            self.assertEqual(restored,row['reverse_in_forward_numbers'].split())
            for fwd,back in (('prep','unpack'),('merge','split')):
                self.assertEqual([s.split('/')[1] for s in links.get(fwd,[])],
                                 [s.split('/')[1] for s in reversed(links.get(back,[]))])
        pilot=next(r for r in cases if r['mode']=='Cockpit' and r['part_id']=='Cockpit_02_H')
        self.assertIn('install/C13/5',pilot['links']['install'])
        self.assertIn('prep',pilot['links'])
        self.assertNotIn('C13.5',pilot['reverse_in_forward_numbers'].split())

    def test_pilot_clearance(self):
        from revision_usage import digest
        row=read(OUT/'Pilot.json')
        self.assertEqual(row['library'],read(ROOT/'manifests/Parts.json')['sha256'])
        self.assertEqual(row['preparation_sha256'],digest(ASSEMBLY/'Preparation.json'))
        pilot=row['samples']
        self.assertEqual(len(pilot),17)
        self.assertEqual((pilot[0]['lift_BU'],pilot[-1]['lift_BU']),(1.98,0.))
        self.assertGreater(min(x['forward_y_clearance_BU'] for x in pilot),.47)
        self.assertEqual(pilot[0]['raised_overlap_BU3'],0.)
        self.assertGreater(pilot[4]['raised_overlap_BU3'],1.e-4)
        self.assertGreater(pilot[-1]['raised_overlap_BU3'],1.e-4)
        first=row['early_return']
        lo,hi=first['drop_bracket_BU']
        self.assertAlmostEqual(first['reserve_BU'],1.e-6,places=12)
        self.assertTrue(.29343<first['certified_drop_BU']<lo<hi<.29344)
        self.assertLess(hi-first['certified_drop_BU'],1.2e-7)
        self.assertGreater(first['intervals'],0)
        self.assertAlmostEqual(hi+first['remaining_lift_BU'],1.98)
        self.assertAlmostEqual(first['test_drop_BU']-hi,.002)
        self.assertGreater(first['overlap_BU3'],5.e-7)
        self.assertTrue(-.56<first['seat_local_bounds_BU'][1]<-.50)
        self.assertTrue(.29<first['seat_local_bounds_BU'][5]<.31)

    def test_alternate_face_paths(self):
        from hashlib import sha256
        library=read(ROOT/'manifests/Parts.json')['sha256']
        modes={r['scene']:r for r in read(ROOT/'manifests/assets.json')}
        for mode in ('Armor','Combined'):
            obj=read(OUT/(mode+'Paths.json'))
            self.assertEqual(obj['masters_sha256'],library)
            self.assertEqual(obj['scene_sha256'],modes[mode]['sha256'])
            self.assertEqual(obj['installed'],modes[mode]['installed'])
            self.assertEqual(obj['script_sha256'],sha256((ROOT/'scripts/mask_paths.py').read_bytes()).hexdigest())
            self.assertEqual(obj['full_cheek_path_with_crest_parked'],mode=='Armor')
            jaw=[('chin hinge',90)]
            sequence=[('crest local -Y',1.5),('rear panel',90),('side swing L',68),('side swing R',68)]
            if mode=='Armor':
                sequence.extend([('cheek L',70),('cheek R',70)])
            for name,plan in [('jaw_only',jaw),('crest_parked',sequence+jaw)]:
                r=obj['sequences'][name]
                self.assertEqual([(s['path'],s['travel']) for s in r['outbound']],plan)
                self.assertEqual(r['reverse'],[k for k,_ in reversed(plan)])
                self.assertLess(r['return_error_BU'],1.e-8)
                for stage in r['outbound']:
                    self.assertEqual(stage['obstacles']+len(stage['moving']),obj['installed'])
                    self.assertEqual(set(stage['bounds']),set(stage['moving']))
                    self.assertTrue(all(s['intervals']>0 for s in stage['bounds'].values()))

    def test_rear_carrier(self):
        witness=read(OUT/'Rear.json')
        before={r['geometry_id']:r['new_sha256'] for r in table('Pass-v0.3.8',OUT.parent/'appearance')}
        after=read(ROOT/'manifests/Parts.json')['meshes']
        self.assertEqual(witness['axis_origin_BU'],[0.,1.307,-.013])
        self.assertEqual(set(witness['retained']),{'Armor_01_D','Armor_01_C','Armor_01_Arm_L','Armor_01_Arm_R'})
        for key,h in witness['retained'].items():
            self.assertEqual(before[key],h)
            self.assertEqual(after[key]['sha256'],h)
        key='Armor_01_Frame'
        for version,h in [('v0.3.8',before[key]),('v0.3.9',after[key]['sha256'])]:
            row=witness['samples'][version]
            self.assertEqual(row['sha256'],h)
            self.assertGreater(row['outside_count'],13000)
            self.assertLess(row['outside_max_BU'],.0001)
            self.assertLess(row['lower_max_BU'],1.e-6)
            self.assertEqual(len(row['side_rays_BU']),10)
            for p in row['side_rays_BU']:
                self.assertEqual(bool(p['y']),version=='v0.3.8')
            for sign in (-1,1):
                for x,edges in [(.21,[-.087,.061]),(.53,[-.0405,.0145])]:
                    cut=row['shaft_x_to_z_BU'][str(x*sign)]
                    self.assertEqual(len(cut),2)
                    for z,value in zip(cut,edges):
                        self.assertAlmostEqual(z,value,delta=1.e-6)

    def test_counterexamples(self):
        sha=read(ROOT/'manifests/Parts.json')['sha256']
        for name in ('Witness','Roof'):
            self.assertEqual(read(OUT/(name+'.json'))['library'],sha)
        hits=table('FirstHits',OUT)
        self.assertEqual(Counter(r['version'] for r in hits),{'v0.3.8':12,'v0.3.9':12})
        for row in hits:
            self.assertGreater(float(row['rest_BU']),float(row['reserve_BU']))
            self.assertGreater(int(row['clear_intervals']),0)
            self.assertLess(float(row['clear_through_deg']),float(row['bracket_low_deg']))
            self.assertLess(float(row['bracket_low_deg']),float(row['bracket_high_deg']))
        self.assertEqual({(r['moving'],r['fixed']) for r in hits
                          if r['version']=='v0.3.9' and r['fixed'].startswith('Frame_')},
                         {('Armor_19','Frame_07'),('Armor_20','Frame_08')})
