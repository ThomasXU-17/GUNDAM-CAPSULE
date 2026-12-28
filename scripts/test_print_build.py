"""Local checks for the print trial gates. Uses the same dependencies as print_audit."""
from pathlib import Path
import struct
import tempfile
import unittest

import print_audit as audit
import print_build as build
from dimensions import resolve
from trial_layouts import read_stl, correspondence, placed_matrix


def clean_part():
    return dict.fromkeys(build.DEFECTS, 0) | dict(
        id='Armor_15', installed=True, separate_groups=1, solid_volume=1.,
        interferences=0, islands=1)


class TrialTests(unittest.TestCase):
    def test_rejects_partial_or_spare_parts(self):
        self.assertEqual(build.blockers(clean_part()), [])
        for key in build.DEFECTS:
            self.assertIn(key, build.blockers(clean_part() | {key: 1}))
        for failure in ({'installed': False}, {'separate_groups': 2}, {'islands': 2}, {'solid_volume': 0}):
            self.assertTrue(build.blockers(clean_part() | failure))

    def test_exact_millimetres_and_binary_layout(self):
        cube = audit.Manifold.cube((1, 2, 3)).translate((-1, 2, -2))
        data, extent = build.trial_stl(cube, 10)
        self.assertEqual(extent, [10, 20, 30])
        count, = struct.unpack_from('<I', data, 80)
        self.assertEqual(count, 12)
        self.assertEqual(len(data), 84 + count * 50)
        vertices = [struct.unpack_from('<9f', data, 96 + 50 * n) for n in range(count)]
        xyz = audit.np.asarray(vertices).reshape(-1, 3)
        self.assertEqual(xyz.min(axis=0).tolist(), [-10, 20, -20])
        self.assertEqual(xyz.max(axis=0).tolist(), [0, 40, 10])

    def test_trial_reassembly_preserves_vertices_and_winding(self):
        np = audit.np
        body = audit.Manifold.cube((1, 2, 3), True)
        mesh = body.to_mesh64()
        source, faces = mesh.vert_properties, mesh.tri_verts
        data, _ = build.trial_stl(body, 7.5)
        _, v, f = read_stl('part', data, len(faces))
        idx = correspondence('part', source, faces, v, np.roll(f[::-1], 1, axis=1), 7.5)
        np.testing.assert_array_equal(v[idx], source*7.5)
        with self.assertRaisesRegex(ValueError, 'triangles'):
            correspondence('part', source, faces, v, f[:,::-1], 7.5)
        with self.assertRaisesRegex(ValueError, 'triangles'):
            correspondence('part', source, faces, v, f, 8.)
        with self.assertRaisesRegex(ValueError, 'record count'):
            read_stl('part', data[:-1], len(faces))

    def test_quantized_corner_frame(self):
        # A V tip just clears the sloping bottom before the coordinates
        # are rounded to float32 millimetres. All 14 vertices stay distinct.
        from manifold3d import CrossSection
        from solid_mesh import self_hits
        from trial_set import nominal_stl
        np=audit.np
        outline=np.float32([(1,1),(2,1.311),(2,2),(1.75,2),
                           (1.40366792678833,1.1255407333374023),(1.25,2),(1,2)])
        mesh=CrossSection([outline.tolist()]).extrude(.5).to_mesh64()
        v=mesh.vert_properties.astype('f').astype(float)
        f=mesh.tri_verts
        scale=20.629243399280288
        bad=(v*scale).astype('f').astype(float)
        self.assertFalse(len(self_hits(v,f)))
        self.assertTrue(len(self_hits(bad,f)))
        data,_,origin,_=nominal_stl('tip',v,f,scale)
        np.testing.assert_array_equal(origin,[1.,1.,0.])
        _,xyz,faces=read_stl('tip',data,len(f))
        idx=correspondence('tip',v-origin,f,xyz,faces,scale)
        pose=np.array([[0.,-1.,0.,7.],[1.,0.,0.,2.],[0.,0.,1.,3.],[0.,0.,0.,1.]])
        matrix=placed_matrix(pose,origin,scale)
        restored=xyz[idx]@matrix[:3,:3].T+matrix[:3,3]
        np.testing.assert_allclose(restored,(v@pose[:3,:3].T+pose[:3,3])*scale,atol=2.e-6,rtol=0.)
        # A real crossing must not be cured by changing coordinates.
        with self.assertRaises(ValueError):
            nominal_stl('crossed',bad,f,1.)

    def test_millimetre_pose_does_not_scale_rotated_parts(self):
        np = audit.np
        pose = np.array([[0., -1., 0., 7.], [1., 0., 0., 2.],
                         [0., 0., 1., 3.], [0., 0., 0., 1.]])
        pivot = (2., 1., 0.)
        matrix = placed_matrix(pose, pivot, 20.)
        np.testing.assert_array_equal(matrix @ [20., 0., 0., 1.], [120.,100.,60.,1.])
        pose[0,1] = 1.
        with self.assertRaisesRegex(ValueError, 'rigid'):
            placed_matrix(pose, pivot, 20.)

    def test_disconnected_or_collapsed_mesh(self):
        cube = audit.Manifold.cube()
        with self.assertRaisesRegex(ValueError, 'not_one_shell'):
            build.trial_stl(cube + cube.translate((2, 0, 0)), 1)
        with self.assertRaises(ValueError):
            build.trial_stl(cube.translate((1e9, 0, 0)), 1)

    def test_sealed_cavity_is_not_one_surface(self):
        hollow = audit.Manifold.cube() - audit.Manifold.cube([.1]*3).translate([.45]*3)
        with self.assertRaisesRegex(ValueError, 'internal shell'):
            build.trial_stl(hollow, 20.)

    def test_partial_geometry_has_no_stl(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            row = clean_part() | dict(excluded_islands=1)
            result = build.candidate(row, folder, resolve(), folder, True)
            self.assertIsNone(result['stl'])
            self.assertFalse(list(folder.iterdir()))

    def test_trial_does_not_claim_fit_or_calibration(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            np = audit.np
            mesh = audit.Manifold.cube().to_mesh64()
            np.savez(folder / 'Armor_15.npz', xyz=mesh.vert_properties, triangles=mesh.tri_verts,
                     crossings=np.empty((0, 2), dtype=np.int32))
            row = clean_part() | dict(interferences=2)
            spec = resolve(height_mm=240, process='fdm')
            dry = build.candidate(row, folder, spec, folder, False)
            self.assertIsNone(dry['stl'])
            self.assertFalse(list(folder.glob('*.stl')))
            trial = build.candidate(row, folder, spec, folder, True)
            self.assertEqual(trial['interferences'], 2)
            self.assertAlmostEqual(trial['world_xyz_mm'][0], spec.mm_per_bu, places=5)
            self.assertEqual(build.digest((folder / trial['stl']['file']).read_bytes()),
                             trial['stl']['sha256'])


if __name__ == '__main__':
    unittest.main()
