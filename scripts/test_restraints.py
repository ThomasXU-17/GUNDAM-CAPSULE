"""Independent and group pull regressions for the restraint graph."""
import contextlib
import io
import unittest

from installation import read_table
from restraint_check import STROKE, extend, sink_sets
from solid_mesh import Manifold


def free_rows(items):
    return [dict(part=k,stroke_BU=STROKE,**{
        side+'_'+axis:'' for side in ('plus','minus') for axis in 'xyz'
    }) for k in items]


class PullTest(unittest.TestCase):
    def test_sink_sets(self):
        links={'a':{'b'},'b':{'a'},'c':{'b','d'},'d':set()}
        self.assertEqual(sink_sets(links),[{'d'},{'a','b'}])
        links['a'].add('c')
        self.assertEqual(sink_sets(links),[{'d'}])
        links['d'].add('b')
        self.assertEqual(sink_sets(links),[set(links)])

    def test_held_individually_but_removable_together(self):
        items={'pin':Manifold.cube((.2,.2,.2),True),
               'case':Manifold.cube((2.,2.,2.),True)-Manifold.cube((1.,1.,1.),True)}
        with contextlib.redirect_stdout(io.StringIO()):
            tests,summary=extend('enclosed',free_rows(items),items,1.)
        self.assertTrue(all(r['rigidly_held'] for r in summary))
        self.assertEqual(len(tests),12)
        self.assertTrue(all(r['status']=='blocked' for r in tests))
        items['post']=Manifold.cube((.5,.5,.5),True).translate((3.,0.,0.))
        with contextlib.redirect_stdout(io.StringIO()):
            tests,summary=extend('alongside',free_rows(items),items,1.)
        self.assertTrue(any(r['axis']=='-X' and r['members']=='case pin' and r['status']=='clear'
                            for r in tests))
        self.assertTrue(all(not r['rigidly_held'] for r in summary))


class AssemblyRestraints(unittest.TestCase):
    def test_replay_implications(self):
        probes=read_table('Supports')
        rows=read_table('Withdrawals')
        summary=read_table('Restraints')
        self.assertEqual(len({(r['mode'],r['axis']) for r in summary}),24)
        for data in summary:
            mode,axis=data['mode'],data['axis']
            column=('plus_' if axis[0]=='+' else 'minus_')+axis[1].lower()
            graph={r['part']:set(r[column].split()) for r in probes if r['mode']==mode}
            self.assertEqual(len(graph),int(data['installed']))
            self.assertEqual(sum(map(len,graph.values())),int(data['initial_links']))
            selected=[r for r in rows if r['mode']==mode and r['axis']==axis]
            self.assertEqual({k for k,v in graph.items() if not v},
                             {r['members'] for r in selected if int(r['size'])==1})
            free=[]
            for r in selected:
                group=set(r['members'].split())
                self.assertIn(group,sink_sets(graph))
                self.assertEqual(len(group),int(r['size']))
                if r['status']=='blocked':
                    self.assertIn(r['part'],group)
                    self.assertNotIn(r['blocker'],group)
                    self.assertGreater(float(r['overlap_BU3']),0.)
                    graph[r['part']].add(r['blocker'])
                else:
                    self.assertEqual(r['status'],'clear')
                    free.append(group)
            self.assertEqual(int(data['group_exits']),sum(len(g)>1 for g in free))
            self.assertEqual(int(data['single_exits']),sum(len(g)==1 for g in free))
            self.assertEqual(data['rigidly_held']=='True',not free)
            self.assertEqual(sink_sets(graph),free or [set(graph)])

    def test_installed_exits(self):
        # The display pose leaves the aircraft free to lift off the post,
        # as at C13. C01 is the only downward exit without a tabletop.
        exits={ (r['mode'],r['axis']): r['members'].split()
                for r in read_table('Withdrawals') if r['status']=='clear'}
        # Only the two new empty-gun surrounds can slide free sideways.
        # Once A03/A04 are installed in Combined these same exits must close.
        self.assertEqual(set(exits),{('Cockpit','+Z'),('Cockpit','-Z'),
                                     ('Frame','+X'),('Frame','-X')})
        self.assertEqual(exits['Frame','+X'],['Frame_08_Rim'])
        self.assertEqual(exits['Frame','-X'],['Frame_07_Rim'])
        support={(r['mode'],r['part']):r for r in read_table('Supports')}
        for k in ('Frame_07_Rim','Frame_08_Rim'):
            self.assertTrue(support['Frame',k]['minus_z'])
            self.assertTrue(support['Combined',k]['minus_z'])
        self.assertEqual(exits['Cockpit','-Z'],['Cockpit_01'])
        steps=read_table('Steps')
        plane={key for r in steps if r['mode']=='Cockpit' and r['step']<='C09'
               for key in r['parts'].split()}
        self.assertEqual(len(plane),32)
        self.assertTrue({'Cockpit_02_A','Cockpit_02_H'}<=plane)
        self.assertEqual(set(exits['Cockpit','+Z']),plane)
        self.assertEqual(sum(int(r['group_exits'])+int(r['single_exits'])
                             for r in read_table('Restraints')),4)

    def test_aircraft_without_its_stand(self):
        rows=read_table('Airframe')
        self.assertEqual(len(rows),12)
        for step,doors in (('C09','closed'),('C13','open')):
            selected=[r for r in rows if r['step']==step]
            self.assertEqual({r['axis'] for r in selected},{s+a for s in '+-' for a in 'XYZ'})
            for r in selected:
                self.assertEqual(r['doors'],doors)
                self.assertEqual(int(r['installed']),32)
                self.assertEqual(r['rigidly_held'],'True')
                self.assertEqual(int(r['pairs_checked']),32*31//2)
                self.assertEqual(int(r['volume_overlaps'])+int(r['surface_crossings']),0)

    def test_sloped_fork_and_external_catches(self):
        probes={(r['mode'],r['part']):r for r in read_table('Supports')}
        for mode in ('Frame','Combined'):
            self.assertIn('Frame_03_Neck',probes[mode,'Frame_06']['minus_y'].split())
        for mode in ('Armor','Combined'):
            for k,side,target in [('08_L','plus_x','25'),('08_R','minus_x','24'),
                                  ('29','minus_x','32'),('30','plus_x','33'),
                                  ('31','minus_y','32'),('31','minus_y','33')]:
                self.assertIn('Armor_'+target,probes[mode,'Armor_'+k][side].split())
            self.assertFalse(any(r['mode']==mode and r['members']=='Armor_34' and r['status']=='clear'
                                 for r in read_table('Withdrawals')))


if __name__=='__main__':
    unittest.main()
