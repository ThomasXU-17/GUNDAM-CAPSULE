# SPDX-License-Identifier: GPL-3.0-or-later
"""Audit C13, M09, M11 and M36 against verified scans without editing them.

Run with the project Python after verify.py. Output is an ignored JSON file.
The deliberately obstructed variants are observations, not expected passes.
"""
import argparse
import csv
from collections import Counter
from dataclasses import replace
from functools import lru_cache
import json
import os
from pathlib import Path

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")

from assembly_review import assemble, obstacles, prepared, routes
import motion_check as mc
from solid_mesh import arrays, np, solid


DEST = mc.ROOT / "cache/logic/cockpit"


class Scan:
    def __init__(self, mode):
        self.mode = mode
        self.folder = mc.CACHE / mode
        with (mc.OUT / "Steps.csv").open(encoding="utf-8-sig", newline="") as stream:
            rows = [r for r in csv.DictReader(stream) if r["mode"] == mode]
        groups, _ = assemble(mode, rows, mc.checked_scan(mode))
        self.records = {(step, name): (sorted(m), sorted(f), float(max(limits)), op)
                        for step, name, _, m, f, limits, op in routes(mode, groups)}

    @lru_cache(maxsize=None)
    def mesh(self, key):
        with np.load(self.folder / (key + ".npz")) as data:
            points = data["xyz"]
            return solid(points, data["triangles"]), points

    def body(self, key):
        return self.mesh(key)[0]

    def row(self, step, name):
        return self.records[step, name]

    def certify(self, step, name, *, motion=None, lo=0., hi=None):
        """The original path law is retained, except where explicitly overridden."""
        moving, fixed, end, op = self.row(step, name)
        op = motion if motion is not None else op
        hi = end if hi is None else hi
        targets = obstacles(fixed, op, self.body)
        counts = Counter()
        for key in moving:
            shape, points = self.mesh(key)
            start = prepared(key, op, shape)
            if lo:
                # C13's single fixed-axis joint composes by adding angles.
                start = op(start, lo)
                points = start.to_mesh64().vert_properties[:, :3]
                if any((start ^ b).volume() > 0 for b in targets.values()
                       if mc.gap_box(start.bounding_box(), b.bounding_box()) == 0):
                    raise ValueError("Intersection at start of extension")
            counts.update(mc.certify(key, start, points, targets, op, 0., hi - lo))
        return dict(moving=moving, fixed_count=len(targets), interval=[lo, hi],
                    reserve_BU=mc.RESERVE, covered=True, **counts)


def overlaps(mobile, fixed):
    """CSG volumes at a specified pose. No inference between sample points."""
    rows = []
    for key, body in mobile.items():
        for target, other in fixed.items():
            if mc.gap_box(body.bounding_box(), other.bounding_box()) > 0:
                continue
            if body.min_gap(other, .0001) > mc.RESERVE:
                continue
            value = (body ^ other).volume()
            if value > 0:
                rows.append(dict(moving=key, fixed=target, overlap_BU3=value))
    return rows


def transfer(scan):
    paths = ["first bearing", "approach", "raise cabin", "longeron L", "longeron R"]
    result = {name: scan.certify("M09", name) for name in paths}
    beam = "Cockpit_08"
    wall = scan.body("Cockpit_02_D")
    result["flush_variant_samples"] = []
    for name in paths[1:3]:
        _, fixed, high, op = scan.row("M09", name)
        ids, shift, offset = op.setup[0]
        if tuple(ids) != (beam,):
            raise ValueError("Recheck first bearing fixture")
        result["outward_BU"] = offset
        staged = shift(scan.body(beam), offset)
        result["bearing_gap_BU"] = staged.min_gap(wall, .02)
        result["bearing_y_probe_BU3"] = [(staged.translate((0, y, 0)) ^ wall).volume()
                                       for y in (-.01, .01)]
        # Cancel only the outward offset of C08. The rest of M08 follows its
        # certified approach unchanged, so C08 is the sole changed operand.
        flush = replace(op, setup=op.setup[1:])
        start = prepared(beam, flush, scan.body(beam))
        targets = obstacles(fixed, flush, scan.body)
        for f in np.linspace(1., 0., 21):
            result["flush_variant_samples"].append(
                dict(path=name, fraction_remaining=float(f), offset_BU=high*f,
                     intersections=overlaps({beam: flush(start, high*f)}, targets)))
    return result


def seat(scan):
    name = "installed seat -Y door open"
    moving, _, travel, slide = scan.row("M36", name)
    door, rotation, _ = slide.stationary
    result = {}
    for angle in (0, 20, 22, 23, 30, 90):
        op = replace(slide, stationary=(door, rotation, angle))
        terminal = {k: op(prepared(k, op, scan.body(k)), travel) for k in moving}
        barrier = {k: rotation(scan.body(k), angle) for k in door}
        hit = overlaps(terminal, barrier)
        if hit:
            record = dict(covered=False, terminal_intersections=hit)
        else:
            record = scan.certify("M36", name, motion=op)
        result[str(angle)] = record
    return result


def canopy(scan):
    name = "installed canopy -RX"
    moving, fixed, end, op = scan.row("C13", name)
    if end != 90.:
        raise ValueError("Recheck C13 extension against current travel")
    core = {k: prepared(k, op, scan.body(k)) for k in moving}
    targets = obstacles(fixed, op, scan.body)
    samples = {}
    for angle in (110, 113, 114, 115, 120, 135, 150):
        samples[str(angle)] = overlaps({k: op(b, angle) for k, b in core.items()}, targets)
    return dict(pivot_BU=op.center, axis=op.direction, samples=samples,
                extension=scan.certify("C13", name, lo=90., hi=110.))


def interfaces(scan):
    """Finite proximity caps prevent expensive all-triangle comparisons."""
    result = []
    def pair(a, b, cap):
        d = scan.body(a).min_gap(scan.body(b), cap)
        result.append(dict(a=a, b=b, distance_BU=d, lower_bound_only=d >= cap))
    if scan.mode == "Cockpit":
        for a, b in [("10", "14"), ("17", "23"), ("23", "01"), ("23", "24_L"),
                     ("17", "02_A"), ("17", "07"), ("17", "08"), ("17", "15"), ("17", "16")]:
            pair("Cockpit_" + a, "Cockpit_" + b, .008)
        return result
    for rod, leg, beam, wall, cover, shield in [
            ("30", "28", "08", "02_D", "04", "06"), ("29", "27", "07", "02_C", "03", "05")]:
        for a, b, cap in ((rod, beam, .31), (rod, wall, .04), (rod, leg, .008),
                          (cover, beam, .05), (shield, beam, .008)):
            pair("Cockpit_" + a, "Cockpit_" + b, cap)
        pair("Cockpit_" + shield, "Frame_03_Neck", .008)
    v = scan.mesh("Cockpit_19")[1]
    return dict(pairs=result, C19_top_Z_BU=[float(v[mask, 2].max())
                for mask in (v[:, 1] < -1.97, v[:, 1] > -1.70)])


def candidates(folder):
    """Quantize in the local master datum once, then reuse both placements."""
    from cabin_register import finish_register, finish_receiver
    from solid_build import finish
    from solid_mesh import self_hits
    masters, report = {}, {}
    for key, body in {**finish_register(folder), **finish_receiver(folder)}.items():
        src = folder / (key + ".npz")
        with np.load(src) as a:
            raw = solid(a["v"], a["f"], a["t"])
            if key in ("Cockpit_07", "Cockpit_08") and raw.bounding_box()[2] < 1.8:
                raise ValueError("Use the original fitted parts before finish_register")
        v, f, t, _, chip, void, filled = finish(key, body)
        part = solid(v, f, t)
        if (len(body.decompose()) != 1 or len(part.decompose()) != 1 or len(self_hits(v, f))
                or max(chip, void, filled) > 1.e-6 or min(t) < 1):
            raise ValueError(f"Review finish of {key}")
        report[key] = dict(source_sha256=mc.digest(src), triangles=len(f),
                           tags=np.unique(t).tolist(), bounds_BU=part.bounding_box(),
                           volume_change_pct=100.*(part.volume()/raw.volume()-1.))
        masters[key] = part
    return masters, report


def trial(scan, masters):
    """Repeat the affected pairs of all routes in both baseline assemblies."""
    from placements import cockpit
    poses = cockpit(scan.mode)
    changes = {key: part.transform(poses[key][:3]) for key, part in masters.items()}

    def get(key):
        return changes[key] if key in changes else scan.body(key)

    installed = [row["id"] for row in mc.read(scan.folder / "scan.json")["parts"]
                 if row["installed"]]
    probes, checks = {}, {}
    for key, body in changes.items():
        hit = overlaps({key: body}, {k: get(k) for k in installed if k != key})
        if hit:
            raise ValueError(f"Candidate at rest in {scan.mode}: {hit}")
    if scan.mode == "Combined":
        for beam, rod in [("Cockpit_08", "Cockpit_30"), ("Cockpit_07", "Cockpit_29")]:
            u, v = get(beam), get(rod)
            shifts = [(0, .006, 0), (0, -.006, 0), (0, 0, .006), (0, 0, -.006)]
            forced = [(u ^ v.translate(d)).volume() for d in shifts]
            gap = u.min_gap(v, .01)
            if min(forced) <= 0 or not mc.RESERVE < gap < .002:
                raise ValueError(f"{rod} lacks radial indexing")
            probes[rod] = dict(beam=beam, gap_BU=gap, offsets_BU=shifts, forced_BU3=forced)
        v = arrays(get("Cockpit_19"))[0]
        probes["Cockpit_19"] = dict(top_Z_BU=[float(v[mask, 2].max())
                                              for mask in (v[:, 1] < -1.97, v[:, 1] > -1.70)])
    for (step, name), (moving, fixed, hi, op) in scan.records.items():
        if not changes.keys().intersection(moving + fixed):
            continue
        targets = obstacles(fixed, op, get)
        counts = Counter()
        for k in moving:
            relevant = {j: obj for j, obj in targets.items() if k in changes or j in changes}
            if relevant:
                obj = prepared(k, op, get(k))
                xyz = obj.to_mesh64().vert_properties[:, :3].copy()
                counts["pairs"] += len(relevant)
                counts.update(mc.certify(k, obj, xyz, relevant, op, 0., hi))
        if counts:
            checks[step + " " + name] = dict(counts)
    return dict(probes=probes, routes=checks, static_overlaps=0, segments=len(checks),
                pairs=sum(c["pairs"] for c in checks.values()),
                intervals=sum(c["intervals"] for c in checks.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--only", choices=["M09", "M36", "C13", "interfaces"])
    selection.add_argument("--candidate", type=Path, metavar="BASELINE_NPZ",
                           help="Read unmodified fitted masters and check the proposed five parts")
    args = parser.parse_args()
    DEST.mkdir(exist_ok=True, parents=True)
    if args.candidate:
        masters, report = candidates(args.candidate)
    for mode, jobs in [("Combined", {"M09": transfer, "M36": seat, "interfaces": interfaces}),
                       ("Cockpit", {"C13": canopy, "interfaces": interfaces})]:
        if args.only and args.only not in jobs:
            continue
        scan = Scan(mode)
        if args.candidate:
            jobs = {"candidate": lambda assembly: dict(masters=report, **trial(assembly, masters))}
        for label, run in jobs.items():
            if args.only and label != args.only:
                continue
            data = dict(mode=mode, scan_sha256=mc.digest(scan.folder / "scan.json"), result=run(scan))
            target = DEST / f"{mode}_{label}.json"
            target.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False),
                              encoding="utf-8")
            print(target.relative_to(mc.ROOT), flush=True)
        scan.mesh.cache_clear()


if __name__ == "__main__":
    main()
