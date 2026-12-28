"""Generate the offline, synchronized two-view comparison from the exterior audit.

Use python -B scripts/appearance_browser.py --draft during the sequential pass.
The default final target is ../Reviews/Appearance/Compare.html. Its only runtime
dependencies are a local browser with WebGL 2 and gzip DecompressionStream.
The build uses the existing viewer/node_modules installation without a network.
"""
from __future__ import annotations

import argparse
import ast
import base64
import csv
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np

if __package__:
    from .placements import layouts
else:
    from placements import layouts


ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "cache" / "appearance"
DEFAULT = ROOT.parent / "Reviews" / "Appearance" / "Compare.html"
DRAFT = CACHE / "compare" / "Compare.html"
TEMPLATE = Path(__file__).with_suffix(".html")
VIEWER = ROOT / "viewer"
COUNT = 126
DIRECTIONS = {
    "f": (0, -1, 0), "b": (0, 1, 0), "s": (1, 0, 0),
    "l": (-1, 0, 0), "t": (0, 0, 1), "u": (0, 0, -1),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def load(path):
    return json.loads(path.read_bytes())


def colors():
    """Read literal material declarations without importing Blender."""
    palette = {}
    for filename in ("materials.py", "frame.py"):
        tree = ast.parse((ROOT / "scripts" / filename).read_text("utf8"))
        names = {}
        for node in tree.body:
            if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
                key = node.targets[0].id
                if key == "COLORS":
                    palette.update(ast.literal_eval(node.value))
                elif isinstance(node.value, ast.Constant):
                    names[key] = node.value.value
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
                call = node.value
                if ast.unparse(call.func) == "COLORS.setdefault":
                    key = call.args[0]
                    name = names[key.id] if isinstance(key, ast.Name) else ast.literal_eval(key)
                    palette.setdefault(name, ast.literal_eval(call.args[1]))
    return palette


def mesh_bytes(path, palette):
    """Use exactly the buffers of appearance.digest before compact transport."""
    with np.load(path, allow_pickle=False) as d:
        pivot = d["pivot"]
        local = (d["v"] - pivot).astype("<f4")
        faces = d["f"].astype("<i4")
        tags = np.maximum(0, d["t"] - 1).astype("<i4")
    return pack_arrays(path,local,pivot,faces,tags,palette)


def pack_arrays(path,local,pivot,faces,tags,palette):
    """Pack indexed coordinates with the same digest as part_library.mesh_digest."""
    require(local.shape == (len(local), 3) and np.isfinite(local).all()
            and faces.shape == (len(tags), 3) and tags.shape == (len(faces),)
            and 0 <= faces.min() <= faces.max() < len(local)
            and 0 <= tags.min() <= tags.max() < len(palette) <= 256, f"Invalid arrays in {path}")
    h = hashlib.sha256()
    for arr in (local, faces, tags):
        h.update(arr.tobytes())
    h.update(json.dumps(palette).encode("utf8"))
    # Retain exact float32 vertex positions and triangle order. Tags follow indices.
    width = 2 if len(local) <= 65536 else 4
    payload = local.tobytes() + faces.astype(f"<u{width}").tobytes() + tags.astype("u1").tobytes()
    info = dict(sha=h.hexdigest(), vertices=len(local), faces=len(faces), width=width,
                bytes=len(payload))
    return local, pivot, info, payload


def targets(key, ops, pivot):
    """Suggested camera directions and centers from the cutting drawings.

    A drawing location omits one coordinate. The offline page raycasts that
    coordinate on the unmodified triangles when the user asks to inspect it.
    """
    out = []
    # Unlike the adjacent axial finish, the restored inclined window is not a
    # cutter operation. Look straight through its aperture on the matching side.
    if key in ("Armor_32", "Armor_33"):
        side = -1 if key == "Armor_32" else 1
        out.append([[side, -.24, .04], ([1.30 * side, -1.49, .964] - pivot).tolist(), .84, False])
    for op in ops:
        kind = op[0]
        if kind in ("restore", "polish"):
            continue
        if kind == "roll":
            _, axis, lo, hi, point, a, b, r, *_ = op
            i = "xyz".index(axis)
            direction = np.zeros(3)
            direction[i] = 1 if lo + hi >= 0 else -1
            if key in ("Frame_03_Neck", "Armor_28"):
                # The central fillet is hidden behind side plates in an axial projection.
                direction = np.array([.19, 1, .44] if key == "Frame_03_Neck" else [.09, -.22, 1])
            center = np.insert(np.asarray(point, dtype=float), i, (lo + hi) * .5)
            size, project = r * 2.3, False
        elif kind == "line":
            direction = np.asarray(DIRECTIONS[op[1]], dtype=float)
            path = np.asarray(op[2])
            center = (path.min(axis=0)+path.max(axis=0))/2
            size, project = max(np.ptp(path,axis=0).max()*1.7,op[3]*9), False
        elif kind == "turn":
            _, origin, axis, section, _ = op
            direction = np.asarray(axis, dtype=float)
            direction /= np.linalg.norm(direction)
            heights = [p[1] for p in section]
            center = np.asarray(origin) + direction * ((max(heights) + min(heights)) / 2)
            basis = np.eye(3)[np.argmin(np.abs(direction))]
            direction += 1.65 * np.cross(direction, basis)
            size, project = max(max(p[0] for p in section) * 3.5, np.ptp(heights) * 2), False
        elif kind == "shade":
            _, origin, axis, lo, hi, radius, *_ = op
            direction = np.asarray(axis, dtype=float)
            direction /= np.linalg.norm(direction)
            center = np.asarray(origin) + direction * ((lo + hi) / 2)
            size, project = max(hi - lo, 2 * radius) * 2, False
            if key == "Cockpit_02_H":
                direction = np.array([np.sign(origin[0]) * .42, -1, .16])
            elif key in ("Armor_32", "Armor_33"):
                direction = np.array([np.sign(pivot[0]), .22, .2])
                center = np.array([pivot[0], center[1], pivot[2]])
                size = 1.69
        else:
            direction = np.asarray(DIRECTIONS[op[1]], dtype=float)
            if kind == "scribe":
                path = np.asarray(op[2])
                uv, size = path[len(path) // 2], np.ptp(path, axis=0).max() * 2
            else:
                uv, size = op[2:4], max(op[4:6]) * 2
            center = np.insert(np.asarray(uv, dtype=float), np.argmax(abs(direction)), 0.)
            project = True
        out.append([direction.tolist(), (np.asarray(center) - pivot).tolist(), float(size), project])
    return out


def collect(draft, baseline):
    if __package__:
        from .materials import finish_palette
    else:
        from materials import finish_palette

    with (ROOT / "references/data/engineering/logic/Order.csv").open(encoding="utf-8-sig", newline="") as f:
        queue = sorted(csv.DictReader(f), key=lambda row: (int(row["batch"]), int(row["order"])))
    require(len(queue) == len({r["part_id"] for r in queue}) == COUNT, "Expected 126 distinct instances")
    plans = load(ROOT / "configs/appearance.json")
    library = load(ROOT / "manifests/Parts.json")
    previous = load(baseline / "manifests/Parts.json")["meshes"] if baseline else None
    log = load(CACHE / "progress.json")
    require(0 < len(log) <= COUNT and (draft or len(log) == COUNT),
            f"Incomplete exterior audit ({len(log)}/{COUNT}). Use --draft only for a local preview.")
    if not draft:
        require({r["geometry_id"] for r in queue} == set(library["meshes"]) == set(plans),
                "Inconsistent master coverage")
    materials = colors()
    poses = layouts({k: m["group"] for k, m in library["meshes"].items()})
    catalog = dict(draft=draft, total=COUNT, parts=[], models={}, colors=materials)
    packets = []
    for row, trial in zip(queue, log):
        pid, key = row["part_id"], row["geometry_id"]
        require(pid == trial["id"] and key == trial["master"] and re.fullmatch(r"\w+", key)
                and library["shared_instances"].get(pid, pid) == key, f"Mismatched instance {pid}")
        plan = plans[key]
        signature = hashlib.sha256(json.dumps(plan, sort_keys=True).encode()).hexdigest()
        require(signature == trial["plan_hash"], f"Plan changed. Recheck {pid}")
        # The first trial for a shared tool checks all of its installed copies.
        # Later copies must also have a complete individual record.
        members = ({pid} if key in catalog["models"] else
                   {r["part_id"] for r in queue if r["geometry_id"] == key})
        required = {mode + "/" + m for mode, pose in poses.items() for m in members if m in pose}
        checks = trial["checks"]
        require(required and required == set(checks) and all(
                c["shots"] > 0 and c["near"] >= 0 and (c["gap"] is None or c["gap"] > 0)
                and all(v > 0 for v in c["rest"].values()) for c in checks.values()),
                f"Missing or failed instance checks for {pid}")
        if key not in catalog["models"]:
            with np.load(CACHE / "blanks" / (key + ".npz"), allow_pickle=False) as d:
                stock = d["palette"].tolist()
            # The final palette is a strict extension, so both display buffers
            # can use its slot indices while the baseline keeps its own hash.
            palette = finish_palette(stock, plan)
            require(set(palette) <= materials.keys(), f"Unrecognized material for {key}")
            _, pivot, before, a = mesh_bytes(CACHE / "stock" / (key + ".npz"), stock)
            _, post_pivot, after, b = mesh_bytes(CACHE / "accepted" / (key + ".npz"), palette)
            if "drawing_sha256" in plan:
                # Recounting the ribs can shift the fitted drawing's computed
                # centre by a float32 rounding step. Keep both buffers exact.
                with np.load(CACHE / "revised" / (key + ".npz"), allow_pickle=False) as source:
                    require(np.array_equal(source["pivot"], post_pivot), f"Wrong origin for {key}")
                require(np.max(abs(pivot - post_pivot)) <= np.finfo("f4").eps,
                        f"Drawing needs a registered comparison transform for {key}")
            else:
                require(np.array_equal(pivot, post_pivot), f"Changed drawing origin for {key}")
            if previous is not None:
                require(previous[key]["sha256"] == before["sha"], f"Incorrect baseline for {key}")
            if not draft:
                entry = library["meshes"][key]
                require(entry["sha256"] == after["sha"] and entry["faces"] == after["faces"]
                        and entry["vertices"] == after["vertices"], f"Library mismatch for {key}")
            same = before["sha"] == after["sha"]
            cues = targets(key, plan["ops"], post_pivot)
            paint_only = a[:-before["faces"]] == b[:-after["faces"]]
            kind = "保留" if same else ("复色" if paint_only else "精修")
            catalog["models"][key] = dict(before=before, after=after, palette=palette, focus=cues,
                feature=plan["feature"], preserve=plan["preserve"], kind=kind,
                removed=round(float(trial["removed_pct"]), 5))
            raw = gzip.compress(a if same else a + b, compresslevel=4, mtime=0)
            encoded = base64.b64encode(raw).decode("ascii")
            packets.append(f'<script type="application/octet-stream" id="data-{key}">{encoded}</script>')
        info = catalog["models"][key]["after"]
        require(info["sha"] == trial["mesh"] and info["faces"] == trial["faces"],
                f"Stale accepted mesh or progress record for {pid}")
        catalog["parts"].append(dict(id=pid, key=key, number=int(row["order"]),
                                    name=row["objective"].split("。")[0]))
    return catalog, "\n".join(packets)


def bundle(source):
    """Bundle locally to an IIFE so file:// never makes module requests."""
    compiler = """
const esbuild = require('esbuild');
const source = require('node:fs').readFileSync(0,'utf8');
const result = esbuild.buildSync({
    stdin: {contents:source,resolveDir:process.cwd(),sourcefile:'appearance_browser.js'},
    format:'iife',bundle:true,write:false,minify:true,target:'es2021',charset:'utf8',
    legalComments:'inline'
});
process.stdout.write(result.outputFiles[0].contents);
"""
    output = subprocess.run(["node", "-e", compiler], cwd=VIEWER, input=source.encode("utf8"),
                            stdout=subprocess.PIPE, check=True)
    return output.stdout.decode("utf8").replace("</script", r"<\/script")


def render(data, packets):
    text = TEMPLATE.read_text(encoding="utf8")
    prefix, marker, body = text.partition('<script type="module">')
    source, end, footer = body.partition("</script>")
    require(marker and end and prefix.count("<!--CATALOG-->") == 1, "Missing template markers")
    encoded = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    prefix = prefix.replace("<!--CATALOG-->", encoded.replace("<", r"\u003c"))
    license_text = (VIEWER / "node_modules/three/LICENSE").read_text(encoding="utf8")
    return (prefix + packets + "\n<!--\n" + license_text + "\n-->\n<script>"
            + bundle(source) + "</script>" + footer)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--draft", action="store_true", help="Preview completed trials within cache/")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--baseline", type=Path, help="Optional prior repository for stock mesh verification")
    parser.add_argument("--check", action="store_true", help="Verify the existing output without rewriting")
    args = parser.parse_args()
    path = (args.output or (DRAFT if args.draft else DEFAULT)).resolve()
    require(path != TEMPLATE and path.suffix.lower() == ".html", "Expected HTML output")
    if args.draft:
        require(path.is_relative_to((ROOT / "cache").resolve()), "Draft belongs in cache/")
    data, packets = collect(args.draft, args.baseline)
    html = render(data, packets).encode("utf8")
    if args.check:
        require(path.read_bytes() == html, f"Stale comparison {path}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
            temp.write(html)
        os.replace(temp.name, path)
    print(f"{len(data['parts'])} instances, {len(data['models'])} masters, {len(html):,} bytes · {path}")


if __name__ == "__main__":
    main()
