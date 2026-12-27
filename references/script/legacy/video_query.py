"""Query the local video evidence and its assembly references. No Blender required."""

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
REFS = ROOT / "references/data"
PREFIX = {"A": "Armor", "F": "Frame", "C": "Cockpit"}
ROLES = {"focus": "focus_ids", "reference": "reference_ids", "related": "related_part_ids"}


def card_notes(path=REFS / "archive/docs/VideoMechanisms.md"):
    """Keep the editable guide as the single source of the modeling notes."""
    if not path.is_file():
        return {}
    notes = {}
    fields = {"实拍": "observation", "现有工程": "model", "建模与复测": "verification"}
    card = None
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("## "):
            title = re.match(r"## (K\d+)\s+(.+)", line)
            card = title[1] if title else None
            if card:
                notes[card] = {"title": title[2], "page": int(card[1:]) + 1}
        para = re.match(r"\*\*(实拍|现有工程|建模与复测)\*\*\s*(.+)", line)
        if card and para:
            notes[card][fields[para[1]]] = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", para[2])
    return notes


def read_csv(name):
    with (REFS / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def card_ids(value):
    """Expand Retest.csv entries such as K01–04, K10–K11 and K08."""
    result = []
    for lo, hi in re.findall(r"K(\d+)(?:\s*[-–—~至]\s*K?(\d+))?", value.upper()):
        result.extend(f"K{i:02d}" for i in range(int(lo), int(hi or lo) + 1))
    if not result:
        raise ValueError(f"无法识别复测图组 {value!r}")
    return result


def part_ids(terms, catalog):
    """Long IDs are exact. A bare short number includes all instances of that number."""
    result = set()
    for term in terms:
        key = term.strip().upper()
        short = re.fullmatch(r"([AFC])(\d{1,2})(_.+)?", key)
        family = False
        if short:
            prefix, number, suffix = short.groups()
            family = not suffix
            key = f"{PREFIX[prefix].upper()}_{int(number):02d}{suffix or ''}"
        for pid in catalog:
            if pid.upper() == key or (family and pid.upper().startswith(key + "_")):
                result.add(pid)
    return sorted(result)


def load():
    catalog = {}
    for row in read_csv("engineering/print/Parts.csv"):
        item = catalog.setdefault(row["id"], dict(name=row["name"], geometry_id=row["geometry_id"], modes=[]))
        if row["installed"].lower() == "true":
            item["modes"].append(row["mode"])

    steps = read_csv("engineering/assembly/Steps.csv")
    actions = read_csv("engineering/assembly/Actions.csv")
    for row in steps + actions:
        row["parts"] = row["parts"].split()
    for row in steps:
        row["join"] = row["join"].split()
        row["link"] = f"references/data/engineering/assembly/{row['mode']}.md#{row['step']}"
    retests = read_csv("observations/video/Retest.csv")
    for row in retests:
        row["card_ids"] = card_ids(row["cards"])

    details = {}
    if (REFS / "observations/video/Details.csv").is_file():
        for row in read_csv("observations/video/Details.csv"):
            for field in ("file", "focus_ids", "reference_ids", "state", "action", "view", "evidence", "issue"):
                if row.get(field) is None:
                    raise ValueError(f"Details.csv 缺列或记录不完整 {field}")
            if row["file"] in details:
                raise ValueError(f"Details.csv 文件主键重复 {row['file']}")
            details[row["file"]] = row

    frames = read_csv("observations/video/Frames.csv")
    for row in frames:
        detail = details.get(row["file"], {})
        row.update(
            path=f"references/data/originals/videos/{row['file']}",
            card_link=f"references/data/archive/docs/VideoMechanisms.md#{row['card']}",
            frame_0based=int(row["frame_0based"]),
            related_steps=row["related_steps"].split(),
            related_part_ids=row["related_part_ids"].split(),
            focus_ids=detail.get("focus_ids", "").split(),
            reference_ids=detail.get("reference_ids", "").split(),
            detail_state=detail.get("state", ""),
            has_detail=bool(detail),
        )
        for field in ("action", "view", "evidence", "issue"):
            row[field] = detail.get(field, "")
    frames.sort(key=lambda f: (f["card"], f["source"], f["frame_0based"]))
    return frames, catalog, steps, actions, retests, details


def check(frames, catalog, steps, actions, retests, details):
    """Cross-check joins and the local images. Missing optional annotations are reported."""
    errors = []
    files = set()
    known_steps = {s["step"] for s in steps}
    known_cards = {f["card"] for f in frames}
    for f in frames:
        file = f["file"]
        if file in files:
            errors.append(f"Frames.csv 文件主键重复 {file}")
        files.add(file)
        if not (ROOT / f["path"]).is_file():
            errors.append(f"找不到截图 {file}")
        for field in ROLES.values():
            for missing in sorted(set(f[field]) - catalog.keys()):
                errors.append(f"{file} {field} 未知零件 {missing}")
        for missing in sorted(set(f["related_steps"]) - known_steps):
            errors.append(f"{file} 未知步骤 {missing}")
    for row in steps + actions:
        if row["step"] not in known_steps:
            errors.append(f"动作所属步骤不存在 {row['step']}")
        for missing in sorted(set(row["parts"]) - catalog.keys()):
            errors.append(f"{row['step']} 未知零件 {missing}")
    for row in retests:
        for missing in sorted(set(row["card_ids"]) - known_cards):
            errors.append(f"{row['test']} 未知图组 {missing}")
    errors.extend(f"缺少对应截图记录 {file}" for file in sorted(details.keys() - files))
    notes = card_notes()
    for code in sorted(known_cards):
        if not all(notes.get(code, {}).get(field) for field in ("observation", "model", "verification")):
            errors.append(f"{code} 缺少实拍、工程或复测说明")
    return dict(frames=len(frames), details=len(details), unannotated=len(files - details.keys()),
                cards=len(known_cards), parts=len(catalog), steps=len(steps), actions=len(actions),
                retests=len(retests), errors=errors)


def matches(f, args, ids):
    for key in ("state", "view", "evidence"):
        values = getattr(args, key, None)
        if values and f[key] not in values and not (key == "state" and f["detail_state"] in values):
            return False
    if ((args.card and f["card"] not in args.card) or
            (args.source and f["source"] not in args.source) or
            (args.frame and f["frame_0based"] not in args.frame) or
            (args.step and not set(args.step).intersection(f["related_steps"]))):
        return False
    fields = [ROLES[args.role]] if args.role else ROLES.values()
    found = {pid for field in fields for pid in f[field]}
    if args.part and not found.intersection(ids):
        return False
    if args.role and not found:
        return False
    if args.text:
        keys = ("topic", "state", "caption", "file", "author", "detail_state",
                "action", "view", "evidence", "issue")
        text = "\n".join(f[key] for key in keys).casefold()
        if not all(term.casefold() in text for term in args.text):
            return False
    return True


def query(args, frames, catalog, steps, actions, retests, details):
    ids = part_ids(args.part, catalog)
    hits = [i for i, f in enumerate(frames) if matches(f, args, ids)]
    shown = set(hits[:args.limit])
    keep = shown.copy()
    for index in shown:
        center = frames[index]
        for j in range(max(0, index - args.neighbors), min(len(frames), index + args.neighbors + 1)):
            if (frames[j]["card"], frames[j]["source"]) == (center["card"], center["source"]):
                keep.add(j)
    selected = [dict(frames[i], matched=i in shown) for i in sorted(keep)]
    cards = {f["card"] for f in selected}
    step_ids = {step for f in selected for step in f["related_steps"]}
    if args.step:
        step_ids.intersection_update(args.step)
    pids = {pid for f in selected for field in ROLES.values() for pid in f[field]}
    message = f"命中 {len(hits)} 张，显示 {len(shown)} 张，附邻帧 {len(keep - shown)} 张。"
    if not hits:
        message = "没有匹配的截图。可放宽来源、图组、步骤或角色条件。"
        if args.part and not ids:
            message = "零件表未找到对应实例。请用完整 ID 或 A、F、C 短号，装配步骤请用 --step。"
        elif args.role in ("focus", "reference") and not details:
            message = "尚无逐帧标注。请去掉 --role 或改用 --role related 查询图组关联。"
    return dict(message=message, count=len(hits), shown=len(shown), neighbors=len(keep - shown),
                resolved_part_ids=ids, frames=selected,
                card_notes={k: v for k, v in card_notes().items() if k in cards},
                parts={pid: catalog[pid] for pid in sorted(pids.union(ids)) if pid in catalog},
                steps=[s for s in steps if s["step"] in step_ids],
                actions=[a for a in actions if a["step"] in step_ids],
                retests=[r for r in retests if cards.intersection(r["card_ids"])])


def display(result, args):
    print(result["message"])
    for pid in result["resolved_part_ids"]:
        p = result["parts"][pid]
        print(f"  {pid}  母件 {p['geometry_id']}  已装 {' / '.join(p['modes'])}")
    last_group = None
    for f in result["frames"]:
        group = f["card"], f["related_part_ids"], f["related_steps"]
        if group != last_group:
            last_group = group
            print(f"\n{f['card']}  {f['topic']}  {f['state']}  {f['card_link']}")
            if args.card and (guide := result["card_notes"].get(f["card"])):
                for key, label in (("observation", "实拍"), ("model", "工程"), ("verification", "复测")):
                    print(f"  {label}　{guide.get(key, '')}")
            print(f"  图组关联 {' '.join(f['related_part_ids'])}  ·  {' '.join(f['related_steps'])}")
        tag = "命中" if f["matched"] else "邻帧"
        print(f"  {tag}  {f['source']}  {f['time_mm_ss_mmm']}  #{f['frame_0based']}  "
              f"{f['caption']}  {f['path']}")
        if f["has_detail"]:
            print(f"    主体 {' '.join(f['focus_ids']) or '—'}  参照 {' '.join(f['reference_ids']) or '—'}")
            labels = {"detail_state": "状态", "action": "动作", "view": "视角", "evidence": "依据", "issue": "疑点"}
            print("    " + " · ".join(f"{label} {f[k]}" for k, label in labels.items() if f[k]))
        else:
            print("    仅有图组关联，尚无逐帧标注。")
    if not result["frames"]:
        return
    print("\n关联装配步骤")
    shots = defaultdict(list)
    for a in result["actions"]:
        shots[a["step"]].append(a)
    for step in result["steps"]:
        code = step["step"]
        print(f"  {code}  第 {step['pages']} 页  {step['label']}  {step['link']}")
        if args.step:
            for a in shots[code]:
                print(f"    {code}/{a['shot']}  {a['forward']}  {a['travel']}  拆卸 {a['reverse']}")
    print("\n关联复测项目  references/data/observations/video/Retest.csv")
    for r in result["retests"]:
        gap = f"  最小净距 {r['min_gap_mm']} mm" if r["min_gap_mm"] else ""
        print("  " + "  ".join(r[k] for k in ("test", "cards", "start", "actions", "record",
                                              "status", "pose", "first_contact") if r[k]) + gap)


def main():
    parser = argparse.ArgumentParser(description="按零件、装配步骤或实拍标注查截图与复测依据。")
    add = parser.add_argument
    add("--part", action="append", default=[], help="实例 ID 或 A/F/C 短号，如 Armor_26、F17、C02_E")
    add("--role", choices=ROLES, help="只查逐帧主体、参照或图组关联。省略时三者合并")
    for flag, example in (("step", "M24"), ("card", "K08"), ("source", "V1")):
        add("--" + flag, action="append", default=[], type=str.upper, help=f"例如 {example}，可重复")
    add("--frame", action="append", default=[], type=int, help="来源中的零基帧号，建议配合 --source")
    for flag, label in (("state", "图组或画面状态"), ("view", "观察视角"), ("evidence", "证据类型")):
        add("--" + flag, action="append", default=[], help=f"{label}，按中文值精确匹配，可重复")
    add("--text", action="append", default=[], help="在截图文字和逐帧标注中找子串，重复时全部满足")
    add("--neighbors", type=int, nargs="?", default=0, const=1, metavar="N", help="同来源同图组前后各 N 张，默认各 1 张")
    add("--limit", type=int, help="最多显示几张直接命中，邻帧另计")
    add("--check", action="store_true", help="仅校验图像和表间引用")
    add("--json", action="store_true", help="输出 UTF-8 JSON")
    args = parser.parse_args()
    if args.neighbors < 0 or (args.limit is not None and args.limit < 1):
        parser.error("--neighbors 须非负，--limit 须为正整数")
    try:
        tables = load()
        result = check(*tables) if args.check else query(args, *tables)
    except (OSError, KeyError, csv.Error, ValueError) as exc:
        parser.error(f"无法读取参考表 {exc}")
    if args.json or args.check:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        display(result, args)
    return int(bool(result.get("errors")))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
