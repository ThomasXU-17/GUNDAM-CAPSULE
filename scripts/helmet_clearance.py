# SPDX-License-Identifier: GPL-3.0-or-later
"""Free the A02 rear hinge and the returns behind the A13 brow.

Use drawing dimensions in the unpitched head. These finishes follow the
operation that seats the guns, side arm studs and bearings. None feeds
back into the gauges that determine those seats.
"""
from manifold3d import CrossSection
from end_profiles import polygon, rounded, stamped, transverse
from solid_mesh import np, union
from hinges import FOREHEAD


def handed(shape, sign):
    return shape if sign > 0 else shape.mirror((1., 0., 0.))


def brow_return(sign):
    """Turn the inner ledge above the last vent back to meet the crown."""
    shoulder = polygon([
        (-1.44, 1.91), (-1.28, 1.937), (-1.249, 1.942), (-1.233, 1.949),
        (-1.229, 1.958), (-1.209, 2.047), (-1.44, 2.047)], .004)
    return handed(transverse(shoulder, .97, 1.093, 1), sign)


def vent_bridge():
    """The six vent blades meet a common rolled plate (M p.34).

    Follow the curvature of the helmet at the roots of the vanes. Keep
    the front of the air passages open and the liner behind them intact.
    """
    depth = 1.049 - .465
    band = rounded(depth, 1.786, .027).translate((-.465-depth/2, 1.089))

    def camber(v):
        x, y, z = v.T
        t = (-y-.465)/depth
        y += .008*(1.153-z)*t
        u = -y-.655
        base = 1.477 - .398*u - .254*u*u + .098*np.sin(np.pi*z/2.13) - .032*(1-z/2.1)
        x += base + .021 + .178*t*t*(2.87-1.87*t)
        return v

    root = transverse(band, -.097, 0., 5)
    return stamped(root.refine_to_length(.043).warp_batch(camber), 5)


def long_vane():
    """The third tooth from below follows the forward curve of the lip."""
    tongue = polygon([(-1.146, .912), (-1.365, .915), (-1.389, .900),
                      (-1.389, .843), (-1.366, .827), (-1.146, .827)], .017)

    def curve(v):
        x, y, z = v.T
        t = (y+1.39)/.244
        x += 1.192 + t*(.436-.169*t)
        return v

    return stamped(transverse(tongue, -.166, 0., 1).refine_to_length(.024).warp_batch(curve), 1)


def vent_seats():
    """The two slotted seats are on the outside, with solid floors.

    Keep the original fastener heads at the leading ends. Each floor is
    parallel to the local tangent of the wall under that screw.
    """
    cutting = []
    for x, y, z, dy, dz in ((1.581, -.454, .565, .21, .111),
                            (1.606, -.346, 1.566, .148, -.081)):
        oval = rounded(.246, .125, .061)
        pocket = transverse(oval, 0., .167, 3)
        seat = pocket.transform(((1., dy, dz, x), (0., 1., 0., y), (0., 0., 1., z)))
        pillar = transverse(CrossSection.circle(.053, 48), -.12, .19, 3)
        cutting.append(seat - pillar.translate((x, y-.058, z)))
    return union(cutting)


def cowl_tail(sign):
    """Roll the thin rear tip of the gun cover clear of the moving lug."""
    throat = polygon([
        (1.61, 1.87), (1.595, 2.66), (1.437, 2.605), (1.386, 2.49),
        (1.408, 2.32), (1.437, 1.97)], .038)
    return handed(transverse(throat, .174, .389, 1), sign)


def cowl_lip(sign):
    """Continue the window seam towards the muzzle, with a rounded return."""
    lip = polygon([(.238, 2.521), (.32, 2.563), (.365, 2.616), (.365, 2.841),
                   (.24, 2.845), (.23, 2.66)], .012)
    tool = stamped(lip.extrude(.53).rotate((90, 0, 0)).translate((0, -1.21, 0)), 1)
    return handed(tool, sign)


def camera(body):
    """The white visor slides off the same two half-shafts it tips on.

    Preserve the lens surround and roof seam. The two narrow outer cheeks
    straddle the fixed dark base in Armor p.3 and Combined pp.24–25.
    """
    rake = polygon([(-2., 2.50), (-1.05, 2.50), (-1.05, 2.961),
                    (-1.433, 2.961), (-1.587, 2.806), (-1.665, 2.806),
                    (-1.703, 2.843), (-2., 2.843)], .010)
    body -= transverse(rake, -.278, .278, 1)
    outer = CrossSection.circle(.118, 64)
    slot = CrossSection.circle(.0842, 64) + polygon([
        (0., -.0842), (.24, -.0842), (.25, .0842), (0., .0842)])
    rim = transverse((outer - slot).translate(FOREHEAD[1:]), .278, .3575, 1)
    return body + rim + handed(rim, -1)


def cheek_return(sign):
    # The cheek carrier turns back into the side wall, ahead of the first
    # heat sink. The interrupted edge leaves the yoke arm and pivot exposed.
    lower = polygon([(-.516, .034),(-.408, .043),(-.392, .650),(-.484, .694),
                   (-.656, .694),(-.731, .630),(-.744, .192),(-.727, .164),
                   (-.611, .054)], .022)
    upper = polygon([(-.376, 1.351),(-.354, 1.449),(-.452, 1.533),(-.748, 1.514),
                   (-.761, 1.329),(-.744, 1.136),(-.705, 1.046),(-.620, 1.046),
                   (-.618, 1.348)], .016)
    a = transverse(lower, .848, .927, 1)
    b = transverse(upper, .844, .934, 1)
    return handed(a + b, sign)


def saddles():
    """Two round-bottomed channels either side of the fixed centre ledge."""
    section = polygon([
        (.274, 2.45), (.274, 1.991), (.281, 1.936), (.305, 1.923),
        (.357, 1.923), (.381, 1.936), (.39, 1.991), (.39, 2.45)], .015)
    left = stamped(section.extrude(.399).rotate((90, 0, 0)).translate((0, 1.767, 0)), 1)
    return left + handed(left, -1)


def lamp_hem():
    # The bridge between the two arms clears the stand at mid-stroke.
    # Turn up its trailing corners too, as the lamp faces down at 90 deg.
    notch = polygon([
        (-.283, 2.226), (.283, 2.226), (.283, 2.354), (.246, 2.364),
        (-.246, 2.364), (-.283, 2.354)], .009)
    inner = stamped(notch.extrude(.227).rotate((90, 0, 0)).translate((0, 1.670, 0)), 1)
    edge = polygon([(1.529, 2.295), (1.645, 2.295), (1.645, 2.35), (1.534, 2.335)], .009)
    return inner + transverse(edge, -.426, .426, 1)


def profiles(read):
    yield 'Armor_01_C', read('Armor_01_C') - saddles(), (.219, .220), 0
    yield 'Armor_02_B', read('Armor_02_B') - lamp_hem(), (.497, .498), 0
    yield 'Armor_02_C', camera(read('Armor_02_C')), (.212, .213), 0
    plate = vent_bridge() + long_vane()
    seats = vent_seats()
    for sign, shell, cowl in ((1, 'Armor_01_L', 'Armor_04'),
                              (-1, 'Armor_01_R', 'Armor_03')):
        curved = read(shell) - brow_return(sign) + handed(plate, sign)
        yield shell, curved - handed(seats, sign), (.807, .809), 32
        yield cowl, read(cowl) - cowl_tail(sign) - cowl_lip(sign), (.328, .329), 2
