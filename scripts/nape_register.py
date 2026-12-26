"""Local post-machining of the two Armor 01 parts that carry the rear hatch.

Combined pp. 25–26 and 33–35 show the hatch still attached while the
occipital rails approach from behind. The hidden bearing is inferred. Leave
the original stock datum in the blank and clearance passes. This operation
only changes the finished carrier and hatch, after their other fits are cut.
"""

from pathlib import Path


CARRIER = 'Armor_01_Frame'
HATCH = 'Armor_01_D'
NAPE_FINAL = (0., 1.307, -.013)
SHAFT_RADIUS = .044
SECTION_X = .530

# One-based slots. A cut inherits the material of the tool's faces.
FRAME_DARK, FRAME_STEEL = 1, 3
HATCH_WHITE, HATCH_DARK = 1, 2


def register(carrier, hatch):
    """Replace the bearing pair on tagged solids in the helmet datum."""
    from solid_mesh import Manifold
    from manifold3d import CrossSection
    from retainers import stock

    def axle(x0, x1, y, z, radius):
        cylinder = Manifold.cylinder(x1 - x0, radius, radius, 48)
        return cylinder.rotate((0, 90, 0)).translate((x0, y, z))

    def rib(x0, x1, profile):
        strip = CrossSection([profile]).extrude(x1 - x0)
        return strip.transform(((0, 0, 1, x0), (1, 0, 0, 0), (0, 1, 0, 0)))

    def block(center, size):
        return Manifold.cube(size, center=True).translate(center)

    def pair(tool, tag):
        one = stock(tool, tag)
        return one + one.mirror((1, 0, 0))

    # Only the old cylindrical journals are removed. Keep the rear shell,
    # its markings, both side-link mounts and the head socket untouched.
    carrier -= pair(axle(.4231, .679, 1.33, .223, .071), FRAME_DARK)
    hatch -= pair(axle(.423, .660, 1.33, .223, .1161), HATCH_WHITE)

    # The spine fits between the inner edges of the rails at X = ±.043.
    # The outer bearing crest ends at Z = .065, below their .0735 floor.
    _, y, z = NAPE_FINAL
    spine = rib(-.036, .036, [
        (y-.058, z), (y+.057, z), (1.484, .117), (1.484, 1.162),
        (1.35, 1.162), (1.35, .126)])
    beam = axle(-.443, .443, y, z, .074)
    carrier += stock(spine + beam, FRAME_DARK)
    pin = axle(.424, .624, y, z, SHAFT_RADIUS)
    flats = block((.524, y, z), (.23, .12, .055))
    carrier += pair(pin ^ flats, FRAME_STEEL)

    # One tongue per ear ties the bearing to the white lower hem. A radial
    # mouth passes the flats only when the hatch has swung down through 90°.
    tongue = rib(.445, .615, [
        (y+.050, z), (1.496, z+.005), (1.526, .042), (1.526, .240),
        (1.478, .267), (1.441, .231), (1.408, .105), (y-.018, .04)])
    sleeve = axle(.445, .615, y, z, .078)
    bore = axle(.442, .619, y, z, .0455)
    mouth = block((SECTION_X, y, z-.050), (.181, .058, .102))
    hatch += pair(tongue, HATCH_WHITE)
    hatch += pair(sleeve, HATCH_DARK)
    hatch -= pair(bore + mouth, HATCH_DARK)
    return {CARRIER: carrier, HATCH: hatch}


def finish_nape(dest):
    """Read the fitted, unplaced, material-tagged pair. Never write the inputs."""
    from solid_mesh import np, solid

    def source(key):
        with np.load(Path(dest) / (key + '.npz')) as data:
            return solid(data['v'], data['f'], data['t'])

    return register(source(CARRIER), source(HATCH))
