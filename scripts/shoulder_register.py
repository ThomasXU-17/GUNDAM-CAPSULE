"""Final turning of A07's long nose and the F01 double-entry shoulder.

Combined p23 marks the short end for the disk. The depth stop is inferred.
The disk accepts the F21 foot from the other face when it is used as a
stand. Its tapered throat clears the delayed squeeze in snap_motion.ramp.
All coordinates below are in the existing master and split-pin datums.
"""
from pathlib import Path

from solid_mesh import np, solid
from retainers import PINS, block, profile, ring, stock


def _read(folder, key):
    with np.load(folder / (key + ".npz")) as data:
        return solid(data["v"], data["f"], data["t"])


def turn_shoulders(spindle):
    """The two end rings stay on the original Ø.286 envelope.

    Reference the faced ends of the barrel, not the prong roots. The
    .024-wide lands retain the original seating bands and face chamfers.
    Both undercuts are outside the spring roots and insertion pilots.
    """
    from manifold3d import CrossSection

    for center,material in ((.771,2),(1.009,1)):
        lip=CrossSection([[(.132,-.006),(.153,-.012),(.153,.012),(.132,.006)]])
        tool=lip.revolve(64).rotate((0,90,0)).translate((center,.50,1.022))
        spindle-=stock(tool,material)
    return spindle


def finish_shoulder(dest):
    """Return two tagged, unquantized master solids. Do not write to dest."""
    folder = Path(dest)
    disk = _read(folder, "Frame_01_L")
    spindle = turn_shoulders(_read(folder, "Armor_07_L"))
    pin = PINS["shoulder_root"]
    if pin.master != "Armor_07_L" or pin.end != .318 or pin.press >= .017:
        raise ValueError("Check the A07 guide length and remaining split width")

    # The normal short tip reaches z=.290. The F21 foot enters from +Z
    # and requires a flare at the reverse side of the new internal lip.
    bore = profile([(.285, .0793), (.295, .0752), (.301, .07295), (.315, .07295)])
    stop = ring(.295, .304, .086) - bore

    # Leave the long bead, root and slot relief intact. Widen the land
    # just behind the tip so it meets the stop even with the prongs closed.
    pilot = profile([(.290, .069), (.304, .0776), (.316, .0776), (.3178, .0649)])
    pilot -= block((0., 0., .303), (.20, .034, .05))
    return {
        "Armor_07_L": spindle + stock(pilot.transform(pin.frame[:3]), 1),
        "Frame_01_L": disk + stock(stop, 1),
    }
