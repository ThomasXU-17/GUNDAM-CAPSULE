"""Run with python scripts/test_dimensions.py. No Blender or fabrication data needed."""
import json
from pathlib import Path
import tempfile
import unittest

from dimensions import CONFIGS, resolve


class DimensionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.design, self.manufacturing = [
            json.loads((CONFIGS / name).read_text(encoding='utf-8-sig'))
            for name in ('dimensions.json', 'manufacturing.json')]
        self.design['anchor'] = 'combined_height'
        self.design['default_size'] = 'original'
        self.design['references']['combined_height']['physical_mm'] = 200

    def spec(self, **kwargs):
        for name, data in [('dimensions', self.design), ('manufacturing', self.manufacturing)]:
            (self.directory / (name + '.json')).write_text(json.dumps(data), encoding='utf-8')
        return resolve(directory=self.directory, **kwargs)

    def test_scale(self):
        base = self.spec()
        self.assertAlmostEqual(base.reference_height_mm, 200)
        self.assertAlmostEqual(base.bu(base.mm(4.5)), 4.5)
        self.assertAlmostEqual(self.spec(height_mm=250).mm(4.5), 1.25*base.mm(4.5))
        self.design['sizes']['double'] = 2
        self.assertAlmostEqual(self.spec(size='double').mm(4.5), 2*base.mm(4.5))

    def test_measurement_anchor(self):
        self.design['anchor'] = 'plinth_diameter'
        ref = self.design['references']['plinth_diameter']
        ref['physical_mm'] = None
        with self.assertRaises(ValueError):
            self.spec()
        ref['physical_mm'] = 90  # Synthetic test input only.
        self.assertAlmostEqual(self.spec().mm(4.5), 90)
        self.assertAlmostEqual(self.spec(height_mm=300).reference_height_mm, 300)

    def test_allowances_are_absolute(self):
        self.manufacturing['processes']['test'] = {
            'min_wall': 1, 'radial_clearance': .12,
            'hole_diameter_offset': .03, 'shaft_diameter_offset': -.02}
        self.manufacturing['interfaces']['shoulder']['overrides_mm']['test'] = {
            'radial_clearance': .18}
        for height in (150, 300):
            model = self.spec(height_mm=height, process='test')
            self.assertAlmostEqual(model.mm(model.allowance_bu('min_wall')), 1)
            self.assertAlmostEqual(model.mm(model.allowance_bu('radial_clearance')), .12)
            shaft,hole = model.fit_diameters_bu(.156, 'shoulder')
            self.assertAlmostEqual(model.mm(hole-shaft), 2*.18+.03+.02)

    def test_unknown_is_not_zero(self):
        self.manufacturing['processes']['test'] = {'diameter_tolerance': None}
        with self.assertRaises(ValueError):
            self.spec(process='test').allowance_bu('diameter_tolerance')

    def test_bad_values_fail_early(self):
        for kwargs in [dict(height_mm=0), dict(height_mm=-1), dict(height_mm=float('nan')),
                       dict(height_mm=200, size='original'), dict(size='../invalid'),
                       dict(process='missing')]:
            with self.assertRaises(ValueError):
                self.spec(**kwargs)
        self.manufacturing['processes']['test'] = {'unknown': 1}
        with self.assertRaises(ValueError):
            self.spec(process='test')


if __name__ == '__main__':
    unittest.main()
