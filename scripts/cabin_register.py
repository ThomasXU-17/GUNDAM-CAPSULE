# SPDX-License-Identifier: GPL-3.0-or-later
"""Final machining of the cockpit's two rear registers and stand receiver.

Run after the neck sweep so the shoulder bores on C07/C08 are retained.
The arrows on Combined p.13 show the round end registering on the longeron.
The pin radius, clearance and tapered support are digital design choices.
All output remains in the one master datum shared by both display modes.
"""
from solid_mesh import Manifold, np, solid
from placements import cockpit, point, SIDE_LINK
from retainers import stock


def _source(folder, key):
    with np.load(folder / (key + ".npz")) as ar:
        return solid(ar["v"], ar["f"], ar["t"])


def _pair(folder, sign, beam, actuator):
    # The two existing actuator ends are already indexed to the intake slot
    # and the gold vane. Keep the journal in the large hub, slightly above
    # its new centre. The small off-axis eye has its own through hole.
    pose = cockpit("Combined")
    beam_pose, rod_pose = pose[beam], pose[actuator]
    _, y, z = point(rod_pose, (sign * 2.102, *SIDE_LINK['rear_register_yz']))
    inside, outside = .883, .966
    radius, clearance = SIDE_LINK['register_radius'], SIDE_LINK['register_clearance']
    face = outside + .008

    def cylinder(lo, hi, cy, cz, r, end_radius=None):
        body = Manifold.cylinder(hi - lo, r, r if end_radius is None else end_radius,
                                 48, center=True)
        return body.rotate((0, sign * 90, 0)).translate((sign * (lo + hi) / 2, cy, cz))

    def to_local(tool, frame, tag):
        return stock(tool.transform(np.linalg.inv(frame)[:3]), tag)

    # Leave the existing rotor bore above the web clear. A larger root
    # intersects A07 in Combined and the transverse intake pin in flight.
    web = Manifold.batch_hull([cylinder(inside, outside, y, z, .095),
                               cylinder(inside, outside, -.140, 4.061, .060)])
    hole = cylinder(inside - .010, outside + .010, y, z, radius + clearance)
    slot = Manifold.batch_hull([cylinder(inside - .010, outside + .010, y - .006, z + .186, .033),
                                cylinder(inside - .010, outside + .010, y - .013, z + .462, .024)])
    # One-based source material tags. The web is gray and its cut walls are gunmetal.
    fitted = _source(folder, beam) + to_local(web, beam_pose, 1)
    fitted -= to_local(hole, beam_pose, 3)
    fitted -= to_local(slot, beam_pose, 3)

    # Recess only the inboard face. The existing hub, rods and outboard
    # ornament keep their indexed paint. The tapered lead is part of the pin.
    recess = cylinder(.70, face, y, z, .347)
    pin = cylinder(inside, face + .015, y, z, radius)
    pin += cylinder(inside - .008, inside, y, z, radius - .006, radius)
    rod = _source(folder, actuator) - to_local(recess, rod_pose, 5)
    rod += to_local(pin, rod_pose, 1)
    return {beam: fitted, actuator: rod}


def finish_register(dest):
    """Return the four tagged masters, without writing to the input folder."""
    return {**_pair(dest, 1, "Cockpit_08", "Cockpit_30"),
            **_pair(dest, -1, "Cockpit_07", "Cockpit_29")}


def finish_receiver(dest):
    """Combined p.7 shows taller round posts outboard, lower square seats inboard."""
    key = "Cockpit_19"
    body = _source(dest, key)
    for x in (-.445, .445):
        for y, outer in ((-1.81, True), (-1.32, False)):
            top = .970 if outer else .908

            def disc(height, base, r, end_radius=None):
                return Manifold.cylinder(height, r, r if end_radius is None else end_radius,
                                         40).translate((x, y, base))

            # Keep both underside pegs, the saddle and its fitted bottom unchanged.
            body -= stock(disc(.22, .854, .170), 1)
            if outer:
                rim = disc(top - .850, .840, .137) + disc(.010, top - .010, .137, .127)
            else:
                stem = Manifold.cube((.275, .275, .047), center=True).translate((x, y, .8635))
                cap = Manifold.cube((.247, .247, .010), center=True).translate((x, y, top - .005))
                rim = Manifold.batch_hull([stem, cap])
            body += stock(rim, 1)
            bore = disc(.28, .769, .069)
            bore += disc(.020, top - .010, .069, .087)
            body -= stock(bore, 4)
    return {key: body}
