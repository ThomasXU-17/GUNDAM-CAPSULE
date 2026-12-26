"""Compare two orders at M03, using the current Combined checkpoint.

Run python -B scripts/logic_cradle.py after verify.py has populated print_audit.
This is a read-only experiment. It does not change the installation guide.
Printed positions are world BU. Angles are unsigned degrees from the seated
link, with zero denoting the fully inserted upper pin.
"""
from functools import lru_cache
from pathlib import Path

from assembly_review import Hinge, assemble, np, placements, routes
from actuators import ARM_PULL, LINK_ANGLE
from guide_ranges import interval_check
from installation import read_table
from motion_check import CACHE, RESERVE, checked_scan, digest, gap_box
from solid_mesh import solid


ROOT = Path(__file__).resolve().parents[1]
MODE = "Combined"
ARMS = {"L": "Frame_03_C", "R": "Frame_03_B"}
RAM = "Armor_11_Ram"


def scan():
    doc = checked_scan(MODE)
    steps = [r for r in read_table("Steps") if r["mode"] == MODE]
    groups, conflicts = assemble(MODE, steps, doc)
    if conflicts or len(groups["M03"]) != 11:
        raise ValueError("Review the M03 starting assembly")
    paths = {name: op for step, name, *_, op in routes(MODE, groups) if step == "M03"}
    bodies = {}
    for key in sorted(groups["M03"]):
        with np.load(CACHE / MODE / (key + ".npz")) as z:
            bodies[key] = solid(z["xyz"], z["triangles"])
    print("Combined", digest(ROOT / "checkpoints/Combined.blend"))
    print("Parts", digest(ROOT / "assets/Parts.blend"))
    print("mm per BU", doc["mm_per_bu"], "reserve BU", RESERVE)
    return bodies, paths, doc["mm_per_bu"]


def gap(item, other):
    """Only a near-contact probe. Distances at or above .005 BU are clipped."""
    limit = .005
    if gap_box(item.bounding_box(), other.bounding_box()) > limit:
        return limit
    return item.min_gap(other, limit)


def threshold(lo, hi, crossed):
    """Bisection inside a bracket, not a proof of monotonicity elsewhere."""
    if crossed(lo) or not crossed(hi):
        raise ValueError(("Unbracketed local transition", lo, hi))
    for _ in range(20):
        mid = (lo + hi) / 2.
        if crossed(mid):
            hi = mid
        else:
            lo = mid
    return hi


class Arm:
    def __init__(self, side, bodies, paths, scale):
        self.side = side
        self.bodies = bodies
        self.scale = scale
        self.plate = ARMS[side]
        self.link = "Frame_03_Link_" + side
        self.nose = "Cockpit_22_" + side
        self.slide = paths["spread " + side]
        turn = paths["swing link " + side]
        if turn.direction != (-1, 0, 0) or self.slide.direction != ((1 if side == "L" else -1), 0, 0):
            raise ValueError("Check lateral withdrawal and pivot axes")
        self.hinge = Hinge(turn.center, sign=-1)

    def link_at(self, distance, angle):
        return self.slide(self.hinge(self.bodies[self.link], angle), distance)

    def placement(self, distance, angle):
        return {self.link: self.link_at(distance, angle),
                self.plate: self.slide(self.bodies[self.plate], distance)}

    def direct_swing(self):
        """Screen the unrelieved rotation against every other member.

        Locate the first sampled obstruction, then bisect back to the reserve.
        Tests beyond it are deliberately forced and do not describe a safe path.
        """
        sign = self.slide.direction[0]
        pin = placements.point(placements.frame(MODE)[self.link], (sign*.56, .233, 1.179))
        print(self.side, "hinge BU", np.round(self.hinge.center, 8), "pin BU", np.round(pin, 8))
        angles = np.linspace(0., LINK_ANGLE, int(np.ceil(LINK_ANGLE / .25))+1)
        first, peak = {}, {}
        for i, travel in enumerate(angles):
            moving = self.link_at(0., LINK_ANGLE-travel)
            for key, obj in self.bodies.items():
                if key == self.link or gap(moving, obj) > RESERVE:
                    continue
                if key not in first:
                    def hit(at):
                        return gap(self.link_at(0., LINK_ANGLE-at), obj) <= RESERVE
                    first[key] = threshold(angles[i-1], travel, hit) if i else 0.
                shared = moving ^ obj
                volume = shared.volume() * self.scale**3
                if key not in peak or volume > peak[key][0]:
                    peak[key] = (volume, LINK_ANGLE-travel, shared.bounding_box())
        if not first:
            print(self.link, "no obstruction at sampled angles")
        for key, start in first.items():
            volume, remaining, box = peak[key]
            print(self.link, key, f"first from park {start:.6f} deg",
                  f"sample peak {volume:.6f} mm^3 at {remaining:.2f} deg remaining",
                  "intersection AABB BU", np.round(box, 6))

    def relief(self):
        """Compare relative link play and the obstructing nose at mid-stroke."""
        def touches_arm(d):
            return gap(self.link_at(d, LINK_ANGLE), self.bodies[self.plate]) <= RESERVE

        mid = LINK_ANGLE / 2.
        nose = self.bodies[self.nose]

        def clears_nose(d):
            return gap(self.link_at(d, mid), nose) > RESERVE

        print(self.side, "link-only axial first contact mm",
              threshold(0., .04, touches_arm)*self.scale if touches_arm(.04) else "above test range")
        if not clears_nose(0.) and clears_nose(ARM_PULL):
            bound = threshold(0., ARM_PULL, clears_nose)
            print("Midpoint nose transition BU", bound, "mm", bound*self.scale)
        for dist in (ARM_PULL-.002, ARM_PULL):
            obj = self.link_at(dist, mid)
            print("Midpoint BU", dist, "C22 overlap mm^3", (obj ^ nose).volume()*self.scale**3,
                  "near gap mm", gap(obj, nose)*self.scale)
        plate = self.slide(self.bodies[self.plate], ARM_PULL).bounding_box()
        ram = self.bodies[RAM].bounding_box()
        separation = max(plate[0]-ram[3], ram[0]-plate[3])
        print(self.side, "plate X range", np.round(plate[::3], 7),
              "ram X range", np.round(ram[::3], 7), "lateral separation mm", separation*self.scale)


def certify(stage, arm, pose, to, state):
    """Hold the other side in its actual pose and check all changing pairs."""
    x0, a0 = pose
    x1, a1 = to
    if (x0 == x1) == (a0 == a1):
        raise ValueError("Each segment must have exactly one moving coordinate")
    if x0 != x1:
        moving = {arm.plate, arm.link}
        speed = abs(x1-x0)
    else:
        moving = {arm.link}
        points = state[arm.link].to_mesh64().vert_properties[:, :3].copy()
        speed = abs(a1-a0)*arm.hinge.speed(points)

    @lru_cache(maxsize=2)
    def at(t):
        return arm.placement(x0+(x1-x0)*t, a0+(a1-a0)*t)

    pairs = {(u, v) for u in moving for v in set(state)-moving}
    curves = {u: (0., lambda t, mesh=m: mesh) for u, m in state.items()}
    for u in moving:
        curves[u] = (speed, lambda t, key=u: at(t)[key])
    for t in (0., 1.):
        for u, v in sorted(pairs):
            a, b = at(t)[u], state[v]
            if gap_box(a.bounding_box(), b.bounding_box()) == 0 and not (a ^ b).is_empty():
                raise ValueError((stage, u, v, t, "endpoint overlap"))
    counts = interval_check(stage, curves, pairs)
    state.update(at(1.))
    print(stage, len(pairs), "changing pairs", dict(counts), flush=True)
    return counts


def main():
    bodies, paths, scale = scan()
    arms = [Arm(side, bodies, paths, scale) for side in ("L", "R")]
    opened, closed = (ARM_PULL, LINK_ANGLE), (0., LINK_ANGLE)
    aligned, home = (ARM_PULL, 0.), (0., 0.)
    state = dict(bodies)
    for arm in arms:
        arm.direct_swing()
        arm.relief()
        state.update(arm.placement(*opened))
    # Begin after trunk insertion, with both links still parked. Both arms
    # first return over the trunnions. Then repeat the relief one side at a time.
    segments = [("close parked " + a.side, a, opened, closed) for a in arms]
    for a in arms:
        segments.extend([("ease " + a.side, a, closed, opened),
                         ("turn " + a.side, a, opened, aligned),
                         ("seat " + a.side, a, aligned, home)])
    counts = [certify(label, a, start, end, state) for label, a, start, end in segments]
    print("Alternative route", len(counts), "segments", sum(x["intervals"] for x in counts),
          "intervals", sum(x["queries"] for x in counts), "queries")
    print("Reverse follows the same rigid poses. No force, grip or retention test.")


if __name__ == "__main__":
    main()
