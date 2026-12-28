"""Build the offline, per-instance review next to the installation viewer.

Run after logic_review.py --write. No web service, third-party library, or
runtime CSV fetch is needed. Paths to manuals and original frames are relative
to the generated file, so the review and repository can move together.
"""
import argparse
import csv
import json
import math
import os
from pathlib import Path
from urllib.parse import quote

if __package__:
    from .logic_review import review_frames
else:
    from logic_review import review_frames


ROOT = Path(__file__).resolve().parents[1]
DEFAULT = ROOT.parent / "Reviews" / "Appearance" / "Review.html"
TEMPLATE = Path(__file__).with_suffix(".html")
MARKER = "<!--REVIEW_JSON-->"
BOOKS = {
    "Armor": "01_外甲.pdf", "Frame": "02_内构.pdf",
    "Cockpit": "03_核心战机驾驶舱.pdf", "Combined": "04_合体方法.pdf",
}
BATCHES = [
    "面柱与顶架", "颊架与眼窗", "头架与内天线", "后架与后盖",
    "侧甲与外天线", "中座与颈座", "底脚与红柱", "支臂与纵梁",
    "驾驶舱", "侧框与托板", "胸门与侧盖", "颈甲与侧缸",
    "前后缸组", "领框与肩盘", "机首与进气口", "起落架",
]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rows(name):
    path = ROOT / "references/data" / (name + ".csv")
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def indexed(name, key):
    table = rows(name)
    index = {r[key]: r for r in table}
    require(len(index) == len(table), "Duplicate " + key + " in " + name)
    return index


def links(root, dest):
    def relative(path):
        return quote(Path(os.path.relpath(path, dest.parent)).as_posix(), safe="/")

    manuals = {k: root / "references/data/originals/manuals" / file for k, file in BOOKS.items()}
    for path in manuals.values():
        require(path.is_file(), str(path))
    return {"books": {k: relative(v) for k, v in manuals.items()},
            "refs": relative(root / "references/data") + "/"}


def supports(record, ids):
    """Keep the mode explicit even if only one configuration uses this part."""
    key = record["part_id"]
    rests = {}
    for item in record["nearest_at_rest_mm"].split(" | "):
        mode, value = item.split("=")
        other, gap = value.split("@")
        require(other in ids and other != key and 0 < float(gap) < math.inf,
                "Invalid rest gap for " + key)
        rests[mode] = {"mode": mode, "other": other, "gap": gap}
    for item in record["support_paths"].split(" | "):
        mode, value = item.split("=")
        chain = value.split("→")
        require(mode in rests and mode in BOOKS and chain[0] == key and set(chain) <= ids,
                "Invalid support chain for " + key)
        rests[mode]["path"] = chain
    require(rests and all("path" in r for r in rests.values()), "Missing support for " + key)
    return list(rests.values())


def collect(output):
    order = indexed("engineering/logic/Order", "part_id")
    parts = indexed("engineering/logic/Parts", "part_id")
    checks = indexed("engineering/logic/Review", "part_id")
    delta = indexed("engineering/logic/Delta", "geometry_id")
    steps = indexed("engineering/assembly/Steps", "step")
    exterior = indexed("engineering/appearance/Pass", "part_id")
    require(set(order) == set(exterior), "Refresh exterior review")
    ids = set(order)
    require(ids == set(parts) == set(checks), "Refresh Parts.csv and Review.csv together")
    require({int(row["batch"]) for row in order.values()} == set(range(1, len(BATCHES) + 1)),
            "Update batch titles for the current review order")
    require([int(r["order"]) for r in order.values()] == list(range(1, len(order) + 1)),
            "Non-consecutive review order")

    data = dict(links(ROOT, output), batches=BATCHES, steps={}, frames=[], parts=[], masters={})
    for key, row in steps.items():
        require(row["mode"] in BOOKS, "Unknown manual " + key)
        data["steps"][key] = {k: row[k] for k in ("mode", "pages", "label")}

    for row in review_frames():
        path = ROOT / "references/data/originals/videos" / row["file"]
        require(path.is_file() and path.resolve().is_relative_to((ROOT / "references/data/originals/videos").resolve()),
                str(path))
        data["frames"].append(dict(
            file=quote(Path(row["file"]).as_posix(), safe="/"),
            id=path.stem, card=row["card"], title=row["topic"], state=row["state"],
            source=row["source"], author=row["author"], time=row["time_mm_ss_mmm"],
            caption=row["caption"], frame=row["frame_0based"],
            direct=row["related_part_ids"].split()))

    for key, item in order.items():
        part, check = parts[key], checks[key]
        master = item["geometry_id"]
        diff = delta[master]
        finish = exterior[key]
        chosen = [s.split("@")[0] for s in finish["frames"].split(" | ")]
        require(finish["new_sha256"] == diff["new_sha256"] and
                finish["final_nearest_mm"] == check["nearest_at_rest_mm"] and
                {s[:2] for s in chosen} == {"V1", "V2", "V3", "V4"} and
                set(chosen) <= {f["id"] for f in data["frames"]}, "Stale evidence for " + key)
        for col in ("order", "batch", "geometry_id"):
            require(item[col] == part[col] == check[col], "Inconsistent " + col + " for " + key)
        require(diff["change"] == check["change"] and key in diff["new_part_ids"].split(),
                "Refresh Delta.csv for " + key)
        data["masters"][master] = {k: diff[k] for k in (
            "change", "detail", "new_part_ids", "old_faces", "new_faces",
            "removed_mm3", "added_mm3", "symmetric_difference_mm3", "max_surface_sample_mm")}
        name, _, objective = item["objective"].partition("。")
        related = []
        for entry in part["pages"].split():
            code, pages = entry.split("@")
            require(steps[code]["pages"] == pages, "Stale page number for " + code)
            related.append(code)
        neighbors = part["neighbors"].split()
        require(set(neighbors) <= ids, "Unknown neighbor for " + key)
        shots = part["moving_shots"].split()
        require(len(shots) == int(check["moving_shots"]), "Inconsistent shot count for " + key)
        data["parts"].append(dict(
            id=key, master=master, order=int(item["order"]), batch=int(item["batch"]),
            preserve=finish["preserve"], selected=chosen, sequence=int(finish["sequence"]),
            name=name, objective=objective, modes=part["modes"], handover=check["hand_over"],
            steps=related, shots=shots, poses=int(check["poses_when_moving"]),
            paths=int(check["path_count_as_moving_or_fixed"]), atRest=supports(check, ids),
            neighbors=neighbors, fits=part["engineering_fits"].split(),
            focus=part["focus"].split(), context=part["context"].split(),
            xyz=part["xyz_BU"], faces=int(part["triangles"])))
    return data


def render(data):
    template = TEMPLATE.read_text(encoding="utf-8")
    require(template.count(MARKER) == 1, "Expected a single review data marker")
    # Escape HTML syntax in inline JSON, including a possible closing script tag.
    raw = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return template.replace(MARKER, raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT)
    parser.add_argument("--viewer", type=Path, help="Path to a separate installation page")
    parser.add_argument("--check", action="store_true", help="Fail if the page is stale")
    args = parser.parse_args()
    dest = args.output.resolve()
    require(dest != TEMPLATE and dest.suffix.lower() == ".html", "Expected an HTML output path")
    data = collect(dest)
    if args.viewer:
        viewer = args.viewer.resolve(strict=True)
        require(viewer.is_file() and viewer != dest, "Expected a separate installation page")
        data["viewer"] = quote(Path(os.path.relpath(viewer, dest.parent)).as_posix(), safe="/")
    page = render(data)
    if args.check:
        require(dest.read_text(encoding="utf-8") == page, "Stale file " + str(dest))
    else:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(page, encoding="utf-8", newline="\n")
    print(f"{len(data['parts'])} instances, {len(data['masters'])} masters, "
          f"{len(data['steps'])} steps, {len(data['frames'])} frames · {dest}")


if __name__ == "__main__":
    main()
