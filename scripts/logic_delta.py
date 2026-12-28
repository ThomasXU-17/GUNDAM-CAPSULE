"""Compare two reopened libraries, once per geometry_id, in the drawing datum.

    python -B scripts/logic_delta.py --old cache/review_v0311/old --new . --write

The cache arguments default to <corresponding root>/cache/print_audit. Omit
--write to verify the CSV. Each scan must belong to its own library and
checkpoint. Rebuild a missing scan with print_scan.main on that snapshot.

The manifest digest includes paint slots. Compare geometry independently.
Use both directional solid differences, never just the net volume. The small
drift category requires *both* a symmetric difference below print_audit's
numerical reporting volume and a two-way surface sample below solid_check's
minimum gap. The probes are vertices and triangle centroids, not a bound on
Hausdorff distance. These cutoffs classify this report, not printed fits.
"""
import argparse
from collections import Counter, defaultdict
import csv
from hashlib import file_digest, sha256
import io
import json
from pathlib import Path

from solid_mesh import ROOT, np, solid
from igl import point_mesh_squared_distance


OUT = ROOT / "references/data/engineering/logic/Delta.csv"
MODES = ("Armor", "Frame", "Cockpit", "Combined")
SMALL_BU3 = 1.e-6
SMALL_BU = 1.e-4

# Human descriptions of this particular revision, keyed by *both* mesh
# fingerprints so a later change to the same ID won't inherit its caption.
DETAIL = {
    ("dc1ba071e245", "26554661a006"): "机右内翼保留底托与双销，转接到白翼 15 背面的长刃轮廓",
    ("29b03e0ffab1", "827c2aea6033"): "机左内翼保留底托与双销，转接到白翼 16 背面的长刃轮廓",
    ("6df5b7093918", "1b9eb9200ce5"): "后盖下缘增加连接耳和开口轴套",
    ("e66f1808f560", "3b9ad6cafca6"): "后架中心增设下伸支承，降低横轴并改成双扁轴端",
    ("d45f0e62bb81", "cc49f11e250e"): "额窗增加分层红色梯形窗面和内缘",
    ("a54d603d1378", "0e19522433cf"): "肩销长端加宽止挡段，保留开槽",
    ("ce5e64d64af9", "d91276cfa0e9"): "后桥两肩增加导销孔",
    ("f94c476f497a", "3831b3e7d561"): "右领轨增加内伸导销与导入端",
    ("79d564b9268d", "1d3bf01b8bd8"): "左领轨增加内伸导销与导入端",
    ("e2727bbaf6b8", "dabd2cef4f48"): "右纵梁增加耳板、轴孔和长槽",
    ("08458dc59552", "11f8ea32d905"): "左纵梁增加耳板、轴孔和长槽",
    ("d09061a69442", "8f0f4a829fca"): "底座接口改为外高圆台和内低方台，重做孔口",
    ("d75864c16287", "fca49b5329ed"): "右作动杆内侧退台，留出带导入斜面的定位销",
    ("5273a2286845", "1b851dc35ee6"): "左作动杆内侧退台，留出带导入斜面的定位销",
    ("44ae04b87360", "a3ad7a7e4b7c"): "肩盘孔增加内止肩和反向导入斜面",
    ("05cd8d32461b", "b578f71296db"): "主传感器镜片内收，外缘改为分层环肩",
    ("", "5b1ecaf0adae"): "右炮座独立可拆薄框，半架仍保留炮座",
    ("", "fec9b4b8b5f1"): "左炮座独立可拆薄框，半架仍保留炮座",
}


def check_file(path, expected):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"File does not match scan or manifest: {path}")


def read_library(root, cache):
    """Reject stale arrays and divergent copies of the same shared mesh."""
    index = json.loads((root / "manifests/Parts.json").read_bytes())
    check_file(root / index["library"], index["sha256"])
    cache = cache or root / "cache/print_audit"
    library = index["meshes"]
    instances = defaultdict(set)
    arrays = {}
    scales = set()
    for mode in MODES:
        folder = cache / mode
        scan = json.loads((folder / "scan.json").read_bytes())
        if scan["mode"] != mode or scan["parts_sha256"] != index["sha256"]:
            raise ValueError(f"{mode}: scan and master library disagree")
        check_file(root / "checkpoints" / (mode + ".blend"), scan["sha256"])
        scales.add(scan["mm_per_bu"])
        expected = json.loads((root / "manifests" / (mode + ".json")).read_bytes())
        ids = {r["id"]: r["geometry_id"] for r in expected}
        if len(ids) != len(scan["parts"]) or set(ids) != set(scan["arrays_sha256"]):
            raise ValueError(f"{mode}: inconsistent inventory")
        for row in scan["parts"]:
            part, key = row["id"], row["geometry_id"]
            data = (folder / (part + ".npz")).read_bytes()
            if ids.pop(part) != key or sha256(data).hexdigest() != scan["arrays_sha256"][part]:
                raise ValueError(f"{mode}: stale scan for {part}")
            with np.load(io.BytesIO(data)) as z:
                v, f = z["local_xyz"], z["triangles"]
            entry = library[key]
            if v.shape != (entry["vertices"], 3) or f.shape != (entry["faces"], 3):
                raise ValueError(f"{mode}: unexpected mesh size for {part}")
            if key in arrays:
                a, b = arrays[key]
                if not np.array_equal(v, a) or not np.array_equal(f, b):
                    raise ValueError(f"{mode}: inconsistent shared geometry {key}")
            else:
                arrays[key] = v, f
            instances[key].add(part)
    if arrays.keys() != library.keys() or len(scales) != 1:
        raise ValueError("Missing master or inconsistent mm/BU")
    # part_library.write_library stores local coordinates minus the pivot.
    # Add it back before differencing. Never use assembled world positions.
    for key, (v, f) in arrays.items():
        arrays[key] = v.astype(float) + library[key]["pivot"], f
    return library, instances, arrays, scales.pop()


def ordered(mesh):
    """Ignore vertex numbering, face order and cyclic starts, retain winding."""
    v, f = mesh
    order = np.lexsort(v.T)
    faces = np.argsort(order)[f]
    starts = faces.argmin(axis=1)[:, None]
    faces = np.take_along_axis(faces, (starts + np.arange(3)) % 3, axis=1)
    return v[order], faces[np.lexsort(faces.T)]


def same(a, b):
    return all(np.array_equal(x, y) for x, y in zip(a, b))


def probe(a, b):
    v, f = a
    points = np.vstack((v, v[f].mean(axis=1)))
    return np.sqrt(point_mesh_squared_distance(points, *b)[0].max())


def measure(a, b, same_digest):
    """Volumes in BU³. Missing members have no corresponding distance."""
    if a is None:
        volume = solid(*b).volume()
        return "新增", None, volume, 0., volume, None
    x = solid(*a)
    before = x.volume()
    if b is None:
        return "删除", before, None, before, 0., None
    if same(a, b):
        return ("未变" if same_digest else "仅指纹变化"), before, before, 0., 0., 0.
    if same(ordered(a), ordered(b)):
        return "仅重排", before, before, 0., 0., 0.
    y = solid(*b)
    after = y.volume()
    removed, added = (x - y).volume(), (y - x).volume()
    distance = max(probe(a, b), probe(b, a))
    if (not np.isfinite([before, after, removed, added, distance]).all()
            or min(removed, added) < 0 or abs(before - after - removed + added) > 1.e-10):
        raise ValueError("Boolean volume balance failed")
    small = removed + added < SMALL_BU3 and distance < SMALL_BU
    return ("仅微差" if small else "实体改形"), before, after, removed, added, distance


def compare(old, new):
    a, left, previous, scale = old
    b, right, current, scale2 = new
    if not scale or scale != scale2:
        raise ValueError("Compare using one fixed scale")

    def mm3(v):
        return "" if v is None else format(v * scale**3, ".12g")

    # Captions belong to one master and a specific pair of fingerprints.
    # The previous exterior pass is a separate, immutable comparison.
    notes={}
    history=OUT.parent.parent/'appearance'/'Pass-v0.3.8.csv'
    scope=OUT.parent.parent/'revision039'/'Scope.csv'
    for source,field in ((history if history.is_file() else history.with_name('Pass.csv'),'feature'),
                         (scope,'operation'), (scope.parents[1]/'revision0310'/'Scope.csv','operation')):
        if not source.is_file():
            continue
        with source.open(encoding='utf-8-sig',newline='') as stream:
            for item in csv.DictReader(stream):
                notes[item['geometry_id'],item['old_sha256'],item['new_sha256']]=item[field]
    pending=ROOT/'cache/appearance/progress.json'
    if pending.is_file():
        with OUT.with_name('FirstPass.csv').open(encoding='utf-8-sig',newline='') as stream:
            first={row['geometry_id']:row['new_sha256'] for row in csv.DictReader(stream)}
        plans=json.loads((ROOT/'configs/appearance.json').read_bytes())
        for item in json.loads(pending.read_bytes()):
            code=item['master']
            if code not in first or code not in plans:continue
            if item['plan_hash']==sha256(json.dumps(plans[code],sort_keys=True).encode()).hexdigest():
                notes[code,first[code],item['mesh']]=plans[code]['feature']
    for key in sorted(a.keys() | b.keys()):
        x, y = a.get(key, {}), b.get(key, {})
        h, k = x.get("sha256", ""), y.get("sha256", "")
        change, v, w, removed, added, dist = measure(previous.get(key), current.get(key), h == k)
        # An unchanged pair can recur in any number of releases. Retention
        # notes from an earlier pass describe that pass, not an operation
        # in this comparison. Keep those notes in the historical table.
        detail="" if h==k else notes.get((key,h,k),DETAIL.get((h[:12], k[:12]), ""))
        yield dict(geometry_id=key, change=change, detail=detail,
                   old_part_ids=" ".join(sorted(left[key])), new_part_ids=" ".join(sorted(right[key])),
                   old_faces=x.get("faces", ""), new_faces=y.get("faces", ""),
                   old_vertices=x.get("vertices", ""), new_vertices=y.get("vertices", ""),
                   old_mm3=mm3(v), new_mm3=mm3(w), removed_mm3=mm3(removed), added_mm3=mm3(added),
                   symmetric_difference_mm3=mm3(removed + added),
                   max_surface_sample_mm="" if dist is None else format(dist * scale, ".12g"),
                   old_sha256=h, new_sha256=k)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for side in ("old", "new"):
        p.add_argument("--" + side, type=Path, required=True, help="snapshot root")
        p.add_argument("--" + side + "-cache", type=Path, help="override print_audit directory")
    p.add_argument("--write", action="store_true", help="replace references/data/engineering/logic/Delta.csv")
    args = p.parse_args()
    old = read_library(args.old, args.old_cache)
    new = read_library(args.new, args.new_cache)
    rows = list(compare(old, new))
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    if args.write:
        OUT.write_text(buf.getvalue(), encoding="utf-8", newline="\n")
    elif OUT.read_text(encoding="utf-8-sig") != buf.getvalue():
        raise ValueError("Stale Delta.csv")
    print(len(old[0]), "->", len(new[0]), "masters,", old[3], "mm/BU")
    print(dict(Counter(r["change"] for r in rows)))


if __name__ == "__main__":
    main()
