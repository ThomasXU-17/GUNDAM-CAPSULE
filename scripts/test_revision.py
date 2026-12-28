"""Check the v0.3.10 handover from tracked inputs, without local review caches."""
from collections import Counter
import unittest

from revision_report import compile_rows, action_links
from revision_usage import ROOT, OUT, ASSEMBLY, read, table


# The dated handover remains bound to d1483bb. The crest comparison records
# both library identities. test_crest ties its current side to the rebuilt kit.
BASELINE = read(OUT.parent/'revision0311/Fit.json')['baseline']


class Handover(unittest.TestCase):
    def test_replies(self):
        receipts=[{k:str(v) for k,v in row.items()} for row,_ in compile_rows()]
        self.assertEqual(receipts,table('Receipts',OUT))
        self.assertEqual(Counter(r['priority'] for r in receipts),
                         {'P0':4,'P1':3,'P2':2})
        by_id={r['recommendation']:r for r in receipts}
        self.assertEqual(len(by_id),9)
        cases=table('Usage',OUT)
        placed={(r['mode'],r['part_id']):r for r in cases}
        self.assertEqual(len(placed),len(cases))
        self.assertEqual(len(cases),112)
        affected={p for r in receipts for p in r['parts'].split()}
        self.assertEqual(len(affected),57)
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
        # Playing a joint twice is an optional demonstration. Each
        # moving part has an outward and return cue, both bypassed
        # when generating automatic disassembly.
        for mode,sid,begin,last in [('Armor','A17',2,17),('Combined','M36',7,24)]:
            for index in range(begin,last+1):
                addr='install/'+sid+'/'+str(index)
                matched=[r for r in cases if r['mode']==mode and addr in r['links'].get('install',[])]
                self.assertTrue(matched,addr)
                for r in matched:
                    self.assertNotIn(sid+'.'+str(index),r['reverse_in_forward_numbers'].split())

    def test_pilot_clearance(self):
        row=read(OUT/'Pilot.json')
        self.assertEqual(row['library'],BASELINE['library'])
        self.assertEqual(row['preparation_sha256'],BASELINE['preparation'])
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
        library=BASELINE['library']
        modes={r['scene']:r for r in read(ROOT/'manifests/assets.json')}
        for mode in ('Armor','Combined'):
            obj=read(OUT/(mode+'Paths.json'))
            self.assertEqual(obj['masters_sha256'],library)
            self.assertEqual(obj['scene_sha256'],BASELINE['scenes'][mode])
            self.assertEqual(obj['installed'],modes[mode]['installed'])
            self.assertEqual(obj['script_sha256'],sha256((ROOT/'scripts/mask_paths.py').read_bytes()).hexdigest())
            self.assertTrue(obj['full_cheek_path_with_crest_parked'])
            jaw=[('chin hinge',90)]
            sequence=[('crest local -Y',1.5),('rear panel',90),('side swing L',68),('side swing R',68)]
            sequence.extend([('cheek L',70),('cheek R',70)])
            face=[('rear panel',90),('side swing L',68),('side swing R',68),
                  ('cheek L',90),('cheek R',90),('chin hinge',90),
                  ('crown hinge',90),('forehead tilt',48)]
            if mode=='Combined':
                face.append(('sensor rise',.6))
            installed=[('installed '+k,val) for k,val in face]
            for name,plan in [('jaw_only',jaw),('crest_parked',sequence+jaw),('face_first',installed)]:
                r=obj['sequences'][name]
                self.assertEqual([(s['path'],s['travel']) for s in r['outbound']],plan)
                self.assertEqual(r['reverse'],[k for k,_ in reversed(plan)])
                self.assertLess(r['return_error_BU'],1.e-8)
                for stage in r['outbound']:
                    self.assertEqual(stage['obstacles']+len(stage['moving']),obj['installed'])
                    self.assertEqual(set(stage['bounds']),set(stage['moving']))
                    self.assertTrue(all(s['intervals']>0 for s in stage['bounds'].values()))

    def test_rear_carrier(self):
        prior=OUT.parent/'revision039'
        witness=read(prior/'Rear.json')
        previous={r['geometry_id']:r['new_sha256'] for r in table('Pass-v0.3.9',OUT.parent/'appearance')}
        before={r['geometry_id']:r['new_sha256'] for r in table('Pass-v0.3.8',OUT.parent/'appearance')}
        after=read(ROOT/'manifests/Parts.json')['meshes']
        self.assertEqual(witness['axis_origin_BU'],[0.,1.307,-.013])
        self.assertEqual(set(witness['retained']),{'Armor_01_D','Armor_01_C','Armor_01_Arm_L','Armor_01_Arm_R'})
        for key,h in witness['retained'].items():
            self.assertEqual(before[key],h)
            self.assertEqual(previous[key],h)
            if key=='Armor_01_C':
                self.assertNotEqual(after[key]['sha256'],h)  # Upper channels for the roof.
            else:
                self.assertEqual(after[key]['sha256'],h)
        key='Armor_01_Frame'
        self.assertEqual(after[key]['sha256'],previous[key])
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
        sha=BASELINE['library']
        for name in ('Witness','Roof','Gauges'):
            self.assertEqual(read(OUT/(name+'.json'))['library'],sha)
        hits=table('FirstHits',OUT.parent/'revision039')
        self.assertEqual(Counter(r['version'] for r in hits),{'v0.3.8':12,'v0.3.9':12})
        for row in hits:
            self.assertGreater(float(row['rest_BU']),float(row['reserve_BU']))
            self.assertGreater(int(row['clear_intervals']),0)
            self.assertLess(float(row['clear_through_deg']),float(row['bracket_low_deg']))
            self.assertLess(float(row['bracket_low_deg']),float(row['bracket_high_deg']))
        self.assertEqual({(r['moving'],r['fixed']) for r in hits
                          if r['version']=='v0.3.9' and r['fixed'].startswith('Frame_')},
                         {('Armor_19','Frame_07'),('Armor_20','Frame_08')})

    def test_inner_face_entry(self):
        gauges=read(OUT/'Gauges.json')
        controls=gauges['M26_closed']
        self.assertEqual(set(controls),{'Armor_19','Armor_20'})
        for key,hit in controls.items():
            self.assertEqual(hit['obstacle'],[key])
            self.assertTrue(.2538<hit['certified_to']<hit['low']<hit['high']<.254)
            self.assertGreater(hit['overlap_mm3'],0.)
            self.assertEqual(hit['samples'],401)
            self.assertEqual(hit['overlapping'],332)
        path,=[r for r in table('Travel') if r['step']=='M26' and r['path']=='inner face']
        self.assertEqual(path['covered'],'True')
        self.assertEqual(float(path['maximum']),gauges['Armor_26']['face_slide_BU'])

    def test_timing(self):
        runs=table('Timing',OUT)
        expected={(mode,'Armor_01_'+arm+side,part,rate)
                  for mode in ('Armor','Combined') for arm in ('','Arm_')
                  for side,part in [('L','Armor_20'),('R','Armor_19')] for rate in (1,2,4)}
        expected.update(('Combined','Armor_02_B','Frame_13',rate) for rate in (1,2,4,8))
        self.assertEqual(len(runs),len(expected))
        for row in runs:
            a,b,n=row['first'],row['second'],int(row['rate'])
            expected.remove((row['mode'],a,b,n))
            self.assertGreater(int(row['intervals']),0)
            self.assertGreater(float(row['lower_bound_BU']),float(row['reserve_BU']))
            if (n==4 and a in ('Armor_01_L','Armor_01_R')) or n==8:
                self.assertTrue(0.<float(row['certified_to'])<float(row['low'])<
                                float(row['high'])<float(row['probe_fraction']))
                self.assertGreater(float(row['overlap_mm3']),0.)
                self.assertAlmostEqual(float(row['first_at_high_deg']),
                                       float(row['high'])*float(row['first_deg']))
                self.assertAlmostEqual(float(row['second_at_high']),
                                       float(row['high'])*float(row['second_limit'])*n)
            else:
                self.assertEqual(float(row['certified_to']),1.)
                self.assertEqual(row['overlap_mm3'],'')
        self.assertFalse(expected)

    def test_installed_pairs(self):
        rows=table('PairTests',OUT)
        self.assertEqual(Counter(r['version'] for r in rows),{'v0.3.9':22,'v0.3.10':22})
        expected={('Armor_20','Armor_01_L'),('Armor_19','Armor_01_R')}
        for mode in ('Armor','Combined'):
            new=[r for r in rows if r['version']=='v0.3.10' and r['mode']==mode]
            self.assertEqual({(r['moving'],r['fixed_at_rest']) for r in new if r['result']=='stop'},
                             expected|({('Frame_13','Armor_02_B')} if mode=='Combined' else set()))
        for r in rows:
            self.assertGreater(int(r['intervals']),0)
            self.assertGreater(float(r['rest_BU']),float(r['reserve_BU']))
            if r['result']=='pass':
                self.assertEqual(r['version'],'v0.3.10')
                self.assertEqual(r['certified_to'],r['end'])
                self.assertGreater(float(r['min_sample_BU']),float(r['reserve_BU']))
            else:
                self.assertLess(float(r['certified_to']),float(r['bracket_low']))
                self.assertLess(float(r['bracket_low']),float(r['bracket_high']))

    def test_installed_sweeps(self):
        rows=table('Sweep',OUT)
        from itertools import combinations, product
        from head_display import operations
        phases=table('Sequence',OUT)
        for mode in ('Armor','Combined'):
            groups={name:keys for name,keys,op,limit in operations(mode)}
            expected=Counter(frozenset(pair) for a,b in combinations(groups.values(),2)
                             for pair in product(a,b))
            self.assertEqual(len(expected),43 if mode=='Armor' else 53)
            checked=Counter()
            for row in rows:
                if row['mode']!=mode or row['test']=='pitch':
                    continue
                a,b=groups[row['first']],groups[row['second']]
                self.assertEqual(int(row['pairs']),len(a)*len(b))
                checked.update(frozenset(pair) for pair in product(a,b))
            checked.update(frozenset((r['first'],r['second'])) for r in phases if r['mode']==mode)
            self.assertEqual(checked,expected)
        pitched=[r for r in rows if r['test']=='pitch']
        self.assertEqual({r['second'] for r in pitched},set().union(*groups.values()))
        self.assertEqual(sum(int(r['pairs']) for r in pitched),803)
        for r in rows+phases:
            self.assertGreater(int(r['rectangles']),0)
            self.assertGreater(float(r['lower_bound_BU']),float(r['reserve_BU']))
        controls=[r for r in phases if r['trial_deg']]
        self.assertEqual(len(controls),5)
        for r in controls:
            self.assertLess(15.,float(r['fail_deg']))
            self.assertLess(float(r['fail_deg']),float(r['clear_deg']))
            self.assertLess(float(r['clear_deg']),16.)
            self.assertEqual(float(r['start_deg']),16.)
            self.assertGreater(float(r['at_second_stop_mm3']),0.)

    def test_partial_openings(self):
        from helmet_chart import draw
        rows=table('Openings',OUT)
        self.assertEqual(len(rows),33)
        self.assertEqual((OUT/'Openings.svg').read_text(encoding='utf8'),draw(rows))
        at_rest={r['moving']:r for r in table('PairTests',OUT) if r['version']=='v0.3.10'
                 and r['mode']=='Combined' and r['result']=='stop'}
        self.assertEqual(set(at_rest),{r['second'] for r in rows})
        for part,control in at_rest.items():
            expected={control['fixed_at_rest']}
            if part!='Frame_13':
                expected.add(control['fixed_at_rest'].replace('01_','01_Arm_'))
            bands=[r for r in rows if r['second']==part]
            self.assertEqual([int(r['from_deg']) for r in bands],[0,1,2,4,6,8,10,12,14,15,16])
            self.assertAlmostEqual(float(bands[0]['stop_at_from']),float(control['bracket_high']),delta=.000001)
            for r in bands:
                self.assertEqual(set(r['first'].split()),expected)
                self.assertGreater(int(r['rectangles']),0)
                self.assertGreater(float(r['lower_bound_BU']),float(r['reserve_BU']))
                if not r['stop_at_from']:
                    self.assertEqual(float(r['usable_to']),float(control['end']))
                    self.assertFalse(r['control_part'] or r['overlap_mm3'])
                    continue
                self.assertEqual(r['control_part'],control['fixed_at_rest'])
                self.assertTrue(float(r['usable_to'])<float(r['clear_at_from'])<
                                float(r['stop_at_from'])<float(r['trial_at_from']))
                self.assertGreater(float(r['overlap_mm3']),0.)

    def test_open_machine(self):
        pose=read(OUT/'Installed.json')
        self.assertEqual(pose['library'],BASELINE['library'])
        self.assertEqual(pose['installed'],114)
        self.assertEqual(len(pose['changed_chest']),9)
        for section in ('sensor_with_open_helmet','extended_detent'):
            self.assertGreater(pose[section]['intervals'],0)
        test=pose['chest_pitch']
        self.assertEqual(test['pairs'],49*9)
        self.assertGreater(test['lower_bound_BU'],pose['reserve_BU'])
        self.assertLess(pose['reverse_max_BU'],1.e-8)
        for k,want in [('open',['Frame_13']),('sensor_down',[])]:
            parked=pose[k]
            self.assertEqual(parked['pairs'],6441)
            self.assertGreater(parked['gap_mm'],.008)
            self.assertEqual(parked['supported'],114-len(want))
            self.assertEqual(parked['no_down_path'],want)
        rest=pose['poses']['rest']
        self.assertAlmostEqual(rest['size_mm'][2],200.,places=3)
        for row in pose['poses'].values():
            self.assertGreater(row['uniform_density_margin_mm'],40.)
            self.assertEqual(row['feet'],rest['feet'])
        show=pose['poses']['open with sensor down']
        self.assertAlmostEqual(rest['seat_ymin_BU']-show['seat_ymin_BU'],.60)
        self.assertGreater(show['bottom_of_door_mm'],70.)
        self.assertGreater(show['rear_panel_ymax_BU'],rest['rear_panel_ymax_BU'])

    def test_cowl_controls(self):
        data=read(OUT/'Cowls.json')
        self.assertEqual(data['library'],BASELINE['library'])
        self.assertEqual(len(data['cases']),4)
        self.assertEqual(sum(len(r['attempts']) for r in data['cases']),24)
        for row in data['cases']:
            slide=row['lateral_BU']
            if row['crest_draw_BU']:
                self.assertTrue(slide['clear'])
                self.assertEqual(slide['certified_to'],.16)
            else:
                self.assertEqual(slide['obstacle'],['Armor_13'])
            for item in row['attempts']:
                stop=item['rotation_deg']
                self.assertGreater(stop['certified_to'],0.)
                self.assertLess(stop['certified_to'],stop['low'])
                self.assertLess(stop['high'],.1)
                self.assertGreater(stop['overlap_mm3'],0.)
                self.assertTrue(set(stop['obstacle'])<={'Armor_01_C','Armor_09','Armor_10'})

    def test_brace_stations(self):
        data=read(OUT/'Braces.json')
        self.assertEqual(data['library'],BASELINE['library'])
        for mode in ('Armor','Combined'):
            case=data[mode]
            self.assertGreater(case['ram_angle_to_release_deg'],110.)
            self.assertLess(case['installed_attempt']['high'],.035)
            for key,side in [('Armor_24','R'),('Armor_25','L')]:
                row=case['stations'][key]
                self.assertFalse(row['ear_Y']['Armor_11'])
                self.assertEqual(len(row['clevis_Z']['Armor_08_'+side]),2)
                self.assertFalse(row['lower_Y']['Armor_23'])
                self.assertEqual(len(row['trials']),6)
                for t in row['trials']:
                    for label in ('before_pin','after_pin'):
                        check=t[label]
                        self.assertGreater(check['overlap_mm3'],0.)
                        self.assertLess(check['high'],.12)
                        self.assertLess(check['certified_to'],check['low'])
                    if t['axis']=='shoulder':
                        stop='Armor_23' if mode=='Armor' else 'Cockpit_22_'+side
                        self.assertIn(stop,t['after_pin']['obstacle'])
