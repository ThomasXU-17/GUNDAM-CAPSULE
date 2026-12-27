"""Command line access to the local RX-78-2 reference collection."""

import argparse
import json
import os
import sqlite3
import sys
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from references.script import ReferenceDB, build
from references.script.core.database import DATA


def parser():
    app = argparse.ArgumentParser(
        description="查询原图、零件、装配、研究和模型验证记录。所有结果支持 --json。"
    )
    app.add_argument("--data", type=Path, default=Path(os.getenv("GUNDAM_REFERENCE_DATA") or DATA))
    commands = app.add_subparsers(dest="cmd", required=True)

    def command(name, text):
        p = commands.add_parser(name, help=text, description=text)
        p.add_argument("--json", action="store_true", help="以 UTF-8 JSON 返回完整记录")
        return p

    def target(p, positional=False):
        target = p.add_mutually_exclusive_group()
        if positional:
            p.add_argument("name", nargs="?", help="原册编号或唯一别名")
        target.add_argument("--number", help="按官方编号")
        target.add_argument("--geometry", help="按同款母件")
        target.add_argument("--instance", help="仅精确实例")

    command("build", "从源数据重新构建 SQLite")
    command("check", "检查原图、坐标、批次指纹与引用").add_argument(
        "--migration", action="store_true", help="另逐项核对迁移完成时封存的文件指纹"
    )
    target(command("part", "查询一个零件"), True)
    target(command("neighbors", "查询邻件及关系依据"), True)
    p = command("parts", "筛选零件或查找别名")
    p.add_argument("--text")
    p.add_argument("--assembly")
    p.add_argument("--visible", dest="has_visible_images", action=argparse.BooleanOptionalAction)
    p.add_argument("--independent", dest="independent_review", action=argparse.BooleanOptionalAction)
    p = command("images", "查实拍。指定零件时默认仅显示明确可见的原图")
    target(p)
    p.add_argument("--contains", nargs="+", help="多个原册编号需出现在同一张图上")
    status = p.add_mutually_exclusive_group()
    for name, states in (
        ("visible", ["full", "partial"]),
        ("occluded", ["occluded"]),
        ("uncertain", ["uncertain"]),
        ("all-states", ["full", "partial", "occluded", "uncertain"]),
    ):
        status.add_argument("--" + name, dest="visibility", action="store_const", const=states)
    status.add_argument("--related", action="store_true", help="查步骤、图组、相邻等关联")
    status.add_argument("--visibility", nargs="+", choices=["full", "partial", "occluded", "uncertain"])
    for key in (
        "source",
        "kind",
        "step",
        "card",
        "mechanism",
        "action",
        "state",
        "text",
        "origin",
        "review-status",
    ):
        p.add_argument("--" + key)
    p.add_argument("--limit", type=int)
    command("image", "按资料 ID 或原帧名反查").add_argument("image")
    command("regions", "按原图查识别区域").add_argument("image")
    command("step", "说明书、实拍与动作").add_argument("step")
    command("manuals", "查原册清单及步骤原图").add_argument("number")
    command("dependencies", "装配步骤先后关系").add_argument("number")
    p = command("relation", "两件的共同步骤、接触与同时可见画面")
    p.add_argument("first")
    p.add_argument("second")
    p = command("coverage", "核验进度及可见性覆盖")
    p.add_argument("--number")
    p.add_argument("--missing", action="store_true")
    p = command("engineering", "按编号查询工程检查")
    p.add_argument("number")
    filters = p.add_mutually_exclusive_group()
    filters.add_argument("--version")
    filters.add_argument("--mode")
    p = command("datasets", "列出可查询的表及字段")
    p.add_argument("--history", action="store_true")
    p = command("records", "按字段筛选任意资料表，默认返回前 100 条记录")
    p.add_argument("dataset")
    p.add_argument("--where", action="append", metavar="字段=值")
    p.add_argument("--text")
    p.add_argument("--history", action="store_true")
    p.add_argument("--limit", type=int, default=100)
    p = command("search", "检索文档正文并定位章节与行号")
    p.add_argument("text")
    p.add_argument("--history", action="store_true")
    p.add_argument("--limit", type=int, default=30)
    p = command("research", "默认查询有效记录和待解决问题")
    p.add_argument("number")
    p.add_argument("--read", action="store_true", help="包含文档正文")
    filters = p.add_mutually_exclusive_group()
    filters.add_argument("--history", action="store_true")
    filters.add_argument("--unresolved", dest="status", action="store_const", const="unresolved")
    filters.add_argument("--status")
    p = command("export", "导出中性分析资料包")
    p.add_argument("--number", required=True)
    p.add_argument("--blind", action="store_true", required=True)
    p.add_argument("--output", type=Path)
    group = p.add_mutually_exclusive_group()
    group.add_argument("--all-media", action="store_true")
    group.add_argument("--batch")
    group.add_argument("--ids", nargs="+")
    p = command("register", "登记新原图或补充帧")
    p.add_argument("file", type=Path)
    p.add_argument("--source", required=True)
    p.add_argument("--frame", type=int)
    p = command("annotate", "导入单条标注 JSON")
    p.add_argument("record", type=Path)
    p.add_argument("--replace", action="store_true")
    p = command("add-report", "导入研究记录 JSON 和报告")
    p.add_argument("record", type=Path)
    p.add_argument("file", type=Path)
    p = command("mark-reviewed", "记录整张原图的核验结果")
    p.add_argument("image")
    p.add_argument("--scan", required=True)
    p = command("lock-batch", "封存实际交付的盲包清单")
    p.add_argument("--number", required=True)
    p.add_argument("--batch", required=True)
    p.add_argument("manifest", type=Path)
    return app


def dispatch(cmd, data, **args):
    if cmd == "build":
        return build(data)
    if cmd == "lock-batch":
        from references.script.manage.batch import lock_batch

        return lock_batch(data, **args)
    if cmd in ("register", "annotate", "add-report", "mark-reviewed"):
        from references.script.manage import edit

        if "record" in args:
            args["record"] = json.loads(args["record"].read_text(encoding="utf-8-sig"))
        return getattr(edit, cmd.replace("-", "_"))(data, **args)
    args.pop("blind", None)
    if name := args.pop("name", None):
        if any(args.values()):
            raise ValueError("位置参数和目标筛选条件不能同时使用")
        args["number"] = name
    limit = args.pop("limit", None) if cmd == "images" else None
    with ReferenceDB(data) as db:
        result = getattr(db, cmd)(**args)
        if limit is not None:
            if limit < 0:
                raise ValueError("--limit 不能为负")
            return result[:limit]
        return result


def media_label(item):
    location = item["path"]
    if item.get("available") is False:
        location = item.get("url") or "原图未附"
    return "  ".join(filter(None, (item["id"], item.get("timecode"), location)))


def render(cmd, result):
    if cmd == "image":
        lines = [media_label(result), f"识别记录 {len(result['regions'])} 条"]
        for r in result["regions"]:
            subject = r["instance"] or r["geometry"] or r["number"]
            box = f"({r['x']},{r['y']},{r['width']},{r['height']})" if r["x"] is not None else ""
            lines.append(f"{subject}  {r['level']}  {r['status']}  {box}  {r['evidence']}")
        lines.append(f"另有 {len(result['related'])} 条关联记录，可用 --json 查看")
        return "\n".join(lines)
    if cmd == "images":
        return "\n".join(
            [f"共 {len(result)} 项"]
              + [f"{media_label(r)}  {r.get('action') or ''}" for r in result]
        )
    if cmd == "coverage" and isinstance(result, dict):
        return (
            f"有实拍记录的编号 {result['covered']}/{result['numbers']}，"
            f"母件 {result['covered_geometries']}/{result['geometries']}\n"
            f"缺少可见画面的编号 {', '.join(result['missing']) or '无'}\n"
            + "\n".join(f"{r['geometry']}  {r['frames']} 张" for r in result["by_geometry"])
        )
    if cmd == "part":
        return "\n".join(
            [
                f"{result['number']}  {result['label']}",
                f"明确可见 {result['visible_frames']} 张，关联 {result['related_frames']} 张",
                "实例 → 母件",
            ]
            + [f"  {i['id']} → {i['geometry']}  {i['label']}" for i in result["instances"]]
            + ["相关步骤"]
            + [f"  {s['step']}  {s['label']}  第 {s['pages']} 页" for s in result["steps"]]
            + ["说明书原图  " + "  ".join(result["manuals"])]
        )
    return json.dumps(result, ensure_ascii=False, indent=2)


def main():
    args = vars(parser().parse_args())
    machine = args.pop("json")
    try:
        result = dispatch(**args)
        print(json.dumps(result, ensure_ascii=False) if machine else render(args["cmd"], result))
    except (OSError, ValueError, TypeError, sqlite3.Error, KeyError) as exc:
        print(
            json.dumps({"error": str(exc)}, ensure_ascii=False) if machine else str(exc), file=sys.stderr
        )
        return 1
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
