"""Local checks for the print trial gates. Uses the same dependencies as print_audit."""
from pathlib import Path
import struct
import tempfile
import unittest

import print_audit as audit
import print_build as build
from dimensions import resolve


def clean_part():
    return dict.fromkeys(build.DEFECTS, 0) | dict(
        id='Armor_15', installed=True, separate_groups=1, solid_volume=1.,
        interferences=0, islands=1)


class TrialTests(unittest.TestCase):
    def test_rejects_partial_or_spare_parts(self):
        self.assertEqual(build.blockers(clean_part()), [])
        for key in build.DEFECTS:
            self.assertIn(key, build.blockers(clean_part() | {key: 1}))
        for failure in ({'installed': False}, {'separate_groups': 2}, {'solid_volume': 0}):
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

    def test_disconnected_or_collapsed_mesh(self):
        cube = audit.Manifold.cube()
        with self.assertRaisesRegex(ValueError, 'not_one_shell'):
            build.trial_stl(cube + cube.translate((2, 0, 0)), 1)
        with self.assertRaises(ValueError):
            build.trial_stl(cube.translate((1e9, 0, 0)), 1)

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
