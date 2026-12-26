"""Infer the sliding joint behind A15/A16 from Armor pp. 12–13.

Both long rails remain guided by the rear bridge as the U is lowered. In
Combined pp. 21–22 the left rail is deliberately free until both bridges
engage. One pair of short pilot pins supports both sequences. All dimensions
are local BU in the fitted Armor datum, before placement in either assembly.
"""

from pathlib import Path


SPREAD = .257
PILOT_YZ = (.882, 1.157)
PILOT_RADIUS = .033
BORE_RADIUS = .0345
PILOT_END = 1.126
PILOT_ROOT = 1.470
BRIDGE = 'Armor_27'
RAILS = ('Armor_29', 'Armor_30')
YELLOW = 1


def finish_collar(dest):
    """Add inward pilots to both rails and bore the upper shoulder on 27."""
    from solid_mesh import Manifold, np, solid
    from retainers import stock

    def source(key):
        with np.load(Path(dest) / (key + '.npz')) as data:
            return solid(data['v'], data['f'], data['t'])

    def along_x(cylinder, x):
        return cylinder.rotate((0, 90, 0)).translate((x, *PILOT_YZ))

    # The rounded-off lead is short enough to retain a cylindrical land
    # when the rail is spread. The opposite end overlaps the solid sidewall.
    pin = along_x(Manifold.cylinder(PILOT_ROOT - PILOT_END - .009,
                                    PILOT_RADIUS, PILOT_RADIUS, 48), -PILOT_ROOT)
    lead = along_x(Manifold.cylinder(.011, PILOT_RADIUS, PILOT_RADIUS - .007, 48),
                   -PILOT_END - .011)
    pin = stock(pin + lead, YELLOW)
    tool = along_x(Manifold.cylinder(.355, BORE_RADIUS, BORE_RADIUS, 48), -1.464)
    tool = stock(tool, YELLOW)
    bridge = source(BRIDGE)
    result = {}
    for rail, bit, stem in zip(RAILS, (tool, tool.mirror((1, 0, 0))),
                              (pin, pin.mirror((1, 0, 0)))):
        bridge -= bit
        result[rail] = source(rail) + stem
    result[BRIDGE] = bridge
    return result
