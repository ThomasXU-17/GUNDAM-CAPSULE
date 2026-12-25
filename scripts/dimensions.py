"""Shared design scale and optional physical allowances. No Blender dependency."""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re

CONFIGS = Path(__file__).resolve().parents[1] / 'configs'
FIELDS = {'min_wall', 'min_feature', 'radial_clearance', 'axial_clearance',
          'diameter_tolerance', 'hole_diameter_offset', 'shaft_diameter_offset'}


def _number(value, key, *, positive=False):
    if type(value) not in (int, float) or not math.isfinite(value) or (positive and value <= 0):
        raise ValueError(f'Invalid {key}: {value!r}')
    return value


def _read(directory, name):
    return json.loads((directory / name).read_text(encoding='utf-8-sig'))


def _validate(values):
    for key, value in values.items():
        if key not in FIELDS:
            raise ValueError(f'Unknown manufacturing parameter: {key}')
        if value is None:
            continue
        _number(value, key, positive=key.startswith('min_'))
        if value < 0 and not key.endswith('_offset'):
            raise ValueError(f'Negative allowance: {key}')


@dataclass(frozen=True)
class Dimensions:
    size: str
    process: str
    anchor: str
    mm_per_bu: float
    references: dict
    allowances: dict
    interfaces: dict

    def mm(self, bu):
        return bu * self.mm_per_bu

    def bu(self, mm):
        return mm / self.mm_per_bu

    @property
    def reference_height_mm(self):
        return self.mm(self.references['combined_height']['reference_bu'])

    def parameters_mm(self, interface=None):
        values = self.allowances.copy()
        if interface is not None:
            values.update(self.interfaces[interface]['overrides_mm'].get(self.process, {}))
        return values

    def allowance_bu(self, name, interface=None):
        value = self.parameters_mm(interface)[name]
        if value is None:
            raise ValueError(f'{self.process}/{interface or "general"}: {name} has not been calibrated')
        return self.bu(value)

    def fit_diameters_bu(self, nominal_shaft_bu, interface):
        """Future parametric joints. Radial clearance is per side, offsets are diametral."""
        nominal = _number(nominal_shaft_bu, 'shaft diameter', positive=True)
        clearance = self.allowance_bu('radial_clearance', interface)
        shaft = nominal + self.allowance_bu('shaft_diameter_offset', interface)
        hole = nominal + 2 * clearance + self.allowance_bu('hole_diameter_offset', interface)
        if min(shaft, hole) <= 0:
            raise ValueError('Compensated diameter must be positive')
        return shaft, hole

    def configure_scene(self, scene):
        # Unit metadata only. Never bake scale into part transforms or mesh coordinates.
        units = scene.unit_settings
        units.system = 'METRIC'
        units.scale_length = self.mm_per_bu / 1000
        units.length_unit = 'MILLIMETERS'
        self.validate_scene(scene)
        scene['ScaleNote'] = 'Nominal reference scale. Physical fits have not been validated.'
        scene['SizePreset'] = self.size
        scene['ScaleAnchor'] = self.anchor
        scene['MMPerBU'] = self.mm_per_bu
        scene['NominalHeightMM'] = self.reference_height_mm
        scene['ProcessProfile'] = self.process
        scene['ProcessParametersMM'] = json.dumps(self.allowances, sort_keys=True)

    def validate_scene(self, scene):
        units = scene.unit_settings
        if (units.system != 'METRIC' or units.length_unit != 'MILLIMETERS'
                or not math.isclose(units.scale_length * 1000, self.mm_per_bu, rel_tol=1e-6)):
            raise ValueError(f'{scene.name}: inconsistent millimetre scale')


def resolve(size=None, process=None, height_mm=None, *, directory=CONFIGS):
    design = _read(directory, 'dimensions.json')
    manufacturing = _read(directory, 'manufacturing.json')
    profiles = manufacturing['processes']
    sizes = design['sizes']
    if size is not None and height_mm is not None:
        raise ValueError('Select either size or height_mm')
    for label in [*profiles, *sizes]:
        if not re.fullmatch('[a-z][a-z0-9_-]*', label):
            raise ValueError(f'Invalid profile name: {label}')
    if sizes.get('original') != 1:
        raise ValueError('The original size must have factor 1')
    for key, factor in sizes.items():
        _number(factor, key, positive=True)
    size = design['default_size'] if size is None else size
    process = manufacturing['default_process'] if process is None else process
    if size not in sizes or process not in profiles:
        raise ValueError(f'Unknown size or process: {size}/{process}')
    refs = design['references']
    for key, ref in refs.items():
        _number(ref['reference_bu'], key, positive=True)
        if ref['physical_mm'] is not None:
            _number(ref['physical_mm'], key, positive=True)
    anchor = design['anchor']
    if anchor not in refs or refs[anchor]['physical_mm'] is None:
        raise ValueError(f'Scale anchor {anchor} needs a physical measurement')
    if height_mm is None:
        scale = refs[anchor]['physical_mm'] * sizes[size] / refs[anchor]['reference_bu']
    else:
        scale = _number(height_mm, 'height_mm', positive=True) / refs['combined_height']['reference_bu']
        anchor, size = 'combined_height', f'height-{float(height_mm)}mm'
    _number(scale, 'mm_per_bu', positive=True)
    defaults = manufacturing['defaults_mm']
    if set(defaults) != FIELDS:
        raise ValueError('Check manufacturing defaults_mm keys')
    _validate(defaults)
    for values in profiles.values():
        _validate(values)
    for item in manufacturing['interfaces'].values():
        for profile, values in item['overrides_mm'].items():
            if profile not in profiles:
                raise ValueError(f'Unknown process in interface: {profile}')
            _validate(values)
    return Dimensions(size, process, anchor, scale, refs,
                      {**defaults, **profiles[process]}, manufacturing['interfaces'])
