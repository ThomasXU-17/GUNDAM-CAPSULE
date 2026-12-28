"""Reconcile the manuals, kit state, master library, guide and review evidence.

Run from any folder. Without --write, stale tables fail instead of being overwritten.
Rows in the engineering replay do not establish that a movement is official.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import csv
import io
import json

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "references/data"
BOOK = REF / "originals/manuals"
ASSEMBLY = REF / "engineering/assembly"
OUT = REF / "engineering/logic"
M = ROOT / "manifests"
MODES = ("Armor", "Frame", "Cockpit", "Combined")
OMIT = set("Armor_22 Frame_02 Cockpit_02_E Cockpit_10 Cockpit_15 Cockpit_16 Cockpit_18 "
           "Cockpit_20 Cockpit_21 Cockpit_23 Cockpit_24_L Cockpit_24_R".split())
SIGHT = "Cockpit_02_F"
COVER = "Cockpit_02_E"
# These are already attached at the start of the packet even though the book
# first calls out the ID in the following step.
PACKED = {"C01": {"Cockpit_02_B", "Cockpit_02_G"},
          "M07": {"Cockpit_02_C", "Cockpit_02_D", COVER}}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def rows(name, directory=ASSEMBLY):
    with (directory / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(path):
    return json.loads(path.read_bytes())


def report(name, records, write):
    output = io.StringIO()
    w = csv.DictWriter(output, fieldnames=list(records[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(records)
    path = OUT / (name + ".csv")
    if write:
        path.write_text(output.getvalue(), encoding="utf-8", newline="\n")
    else:
        require(path.read_text(encoding="utf-8-sig") == output.getvalue(), f"stale {path}")


def review_frames():
    """Index reviewed instance regions for splits absent from the original video cards."""
    frames = rows("Frames", REF/"observations/video")
    details = {x["file"]:x for x in rows("Details", REF/"observations/video")}
    require({x["file"] for x in frames} == set(details), "frame details")
    inventory = {r["part_id"]:r["geometry_id"] for r in rows("Order", OUT)}
    missing = inventory.keys() - {k for f in frames for k in f["related_part_ids"].split()}

    def records(name):
        return map(json.loads, (REF/name).read_text(encoding="utf-8-sig").splitlines())

    by_file = {r["path"]:r["id"] for r in records("originals/manifest.jsonl") if r["kind"]=="frame"}
    reviewed = {r["media_id"] for r in records("observations/reviews.jsonl") if r["review_status"]=="reviewed"}
    additions = defaultdict(set)
    for r in records("observations/visibility.jsonl"):
        k = r.get("instance")
        if (k in missing and r["media_id"] in reviewed and r["origin"]=="manual"
                and r["level"]=="instance" and r["status"] in {"full","partial"}):
            require(r["geometry"]==inventory[k], k+" region vs master")
            additions[r["media_id"]].add(k)
    plans = load(ROOT/"configs/appearance.json")
    for f in frames:
        f["focus_ids"] = details[f["file"]]["focus_ids"]
        media = by_file["originals/videos/"+f["file"]]
        for k in sorted(additions[media]):
            f["related_part_ids"] = (f["related_part_ids"]+" "+k).strip()
            if Path(f["file"]).stem in plans[inventory[k]]["frames"] and k not in f["focus_ids"].split():
                f["focus_ids"] = (f["focus_ids"]+" "+k).strip()
    return frames


def sources():
    pages = defaultdict(set)
    for row in rows("原图清单", BOOK):
        p = BOOK / row["原图相对路径"]
        require(sha256(p.read_bytes()).hexdigest() == row["SHA256"], str(p))
        for i in range(int(row["起始页"]), int(row["结束页"]) + 1):
            pages[p.parent.name[:2], i].add(p.name)
    require(len(pages) == 77, "manual page index")
    return pages


def sequence(steps, mode, guide, installed, pages, records):
    live = {}
    for step in steps:
        sid = step["step"]
        chapter = guide[sid]
        incoming = step["join"].split()
        require(incoming == chapter["join"], sid + " ancestry")
        carry = set()
        for base in incoming:
            group = live.pop(base)
            require(not group & carry, sid + " duplicate ancestor")
            carry |= group
        add = set(step["parts"].split())
        require(add == set(chapter["add"]), sid + " inventory")
        reserved = {COVER} if sid == "M08" else set()
        active = (carry | add | PACKED.get(sid, set())) - reserved
        require(active == set(chapter["done"]), sid + " end state")
        require(not any(active & other for other in live.values()), sid + " cloned part")
        a, *b = map(int, step["pages"].split("–"))
        refs = set()
        for page in range(a, (b or [a])[0]+1):
            found = pages[f"{MODES.index(mode)+1:02}", page]
            require(found, sid + " page")
            refs |= found
        records.append(dict(step=sid, title=step["label"], pages=step["pages"],
                            original=" ".join(sorted(refs)), from_steps=step["join"],
                            introduced=" ".join(sorted(active-carry)),
                            put_aside=" ".join(sorted(reserved | ({SIGHT} if sid=="C01" else set()))),
                            packet_total=len(active), engineering_shots=len(chapter["actions"]),
                            forward=" → ".join(x["forward"] for x in step["shots"]),
                            reverse=" → ".join(x["reverse"] for x in reversed(step["shots"])
                                               if int(x["shot"]) not in step["skip"]),
                            reverse_count=len(step["shots"])-len(step["skip"]),
                            skip_in_reverse=" ".join(str(n) for n in sorted(step["skip"])),
                            changeover_shots=" ".join(map(str,step["conversion"]))))
        live[sid] = active
    require(list(live.values()) == [installed], mode + " final state")
    # Reverse the packet tree. Recover every consumed subassembly in full.
    for step in reversed(steps):
        sid = step["step"]
        end = live.pop(sid)
        for parent in step["join"].split():
            keep = set(guide[parent]["done"])
            require(keep <= end | ({COVER} if sid=="M08" else set()), sid + " loses " + parent)
            live[parent] = keep
    require(not live, mode + " reverse")


def audit(write=False):
    pages = sources()
    seq = rows("Order", OUT)
    inventory = {mode: load(M / (mode + ".json")) for mode in MODES}
    parts = {x["id"]: x for mode in MODES[:-1] for x in inventory[mode]}
    require(Counter(r["part_id"] for r in seq) == Counter(parts.keys()), "review order")
    require([int(r["order"]) for r in seq] == list(range(1,len(parts)+1)), "order numbers")
    require(len(set((x["capsule"], x["number"]) for x in parts.values())) == 85, "manual numbers")
    models = load(M / "Parts.json")
    require(set(models["meshes"]) == {x["geometry_id"] for x in parts.values()}, "master IDs")
    require(sha256((ROOT/"assets/Parts.blend").read_bytes()).hexdigest() == models["sha256"], "library")
    for entry in load(M / "assets.json"):
        mode = entry["scene"]
        require(sha256((ROOT/"checkpoints"/(mode+".blend")).read_bytes()).hexdigest() == entry["sha256"]
                and entry["parts_sha256"]==models["sha256"], mode + " stale hash")
    for mode, records in inventory.items():
        require(len({x["id"] for x in records})==len(records), mode+" cloned ID")
        for x in records:
            require(x["geometry_id"] == parts[x["id"]]["geometry_id"],x["id"])
            require(x["installed"] == (mode!="Cockpit" or x["id"]!=SIGHT),x["id"])
    combined = {x["id"] for x in inventory["Combined"]}
    require(combined == set(parts)-OMIT, "Combined inventory")
    changes = rows("Changeover")
    # The incoming packet still contains the canopy. M07 adds the loose
    # sight, then M08 releases the canopy. Counts alone miss this swap.
    received = Counter(k for x in changes for k in x["parts"].split())
    require(received + Counter([SIGHT]) == Counter(combined) + Counter([COVER]),
            "changeover packet does not balance after sight/canopy exchange")
    require(all(float(x["max_vertex_error_BU"])<1e-5 for x in changes), "non-rigid transfer")
    steps = rows("Steps")
    book = {x["step"]:x for x in steps}
    path = ASSEMBLY / "Guide.json"
    compiled = load(path)["modes"]
    digest = sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    checks = rows("GuideCheck")
    actions = rows("Actions")
    for r in checks + rows("Transfers") + rows("Preparation"):
        require(r["guide_sha256"] == digest and int(r.get("unresolved",0)) == 0, "stale or failed paths")
    require(all(r["covered"]=="True" for r in rows("Travel")), "incomplete interval")
    ids = [(x["step"],x["shot"]) for x in actions]
    require(len(ids)==len(set(ids)) and set(ids)=={(x["step"],x["shot"]) for x in checks}
            and all(int(x["poses"])>=17 for x in checks),"shot evidence")
    skip = load(ROOT/"configs"/"guide_notes.json")["bypass"]
    conversion = load(ASSEMBLY/"Changeover.json")
    require(not conversion["draft"] and conversion["inputs"]["references/data/engineering/assembly/Guide.json"]==digest,
            "stale changeover order")
    for s in steps:
        sid=s["step"]
        s["skip"]={n for lo,hi in skip.get(sid,[]) for n in range(lo,hi+1)}
        s["conversion"]=conversion["modes"][s["mode"]].get(sid,[])
        s["shots"]=[x for x in actions if x["step"]==s["step"]]
        require(s["shots"] and all(x["reverse"] for x in s["shots"]),sid)
        numbers=set(range(1,len(s["shots"])+1))
        require(s["skip"]<=numbers and all(abs(n) in numbers-s["skip"] for n in s["conversion"]),
                sid+" reverse or conversion selection")
    state = []
    for mode in MODES:
        chapters = {x["id"]:x for x in compiled[mode]["steps"]}
        group = [s for s in steps if s["mode"]==mode]
        require([s["step"] for s in group]==list(chapters),mode+" order")
        for k,s in chapters.items():
            require(len(book[k]["shots"])==len(s["actions"]),k+" actions")
        sequence(group,mode,chapters,{x["id"] for x in inventory[mode] if x["installed"]},pages,state)
    frames = review_frames()
    for f in frames:
        require((REF/"originals/videos"/f["file"]).is_file(),f["file"])
    interfaces = rows("Interfaces")
    deltas = rows("Delta", OUT)
    by_master = {r["geometry_id"]:r for r in deltas if r["new_sha256"]}
    require({k:r["new_sha256"] for k,r in by_master.items()} ==
            {k:r["sha256"] for k,r in models["meshes"].items()}, "refresh the comparison against this library")
    supports = rows("Supports")
    placed = {(m,x["id"]) for m,items in inventory.items() for x in items if x["installed"]}
    require(Counter((x["mode"],x["part"]) for x in supports)==Counter(placed), "support coverage")
    near_pairs = rows("Contacts", REF/"engineering/print")
    motion = rows("Travel")
    checks_by_id = {(x["step"],x["shot"]):x for x in checks}
    cards, outcomes = [], []
    for record in seq:
        k = record["part_id"]
        part = parts[k]
        require(part["geometry_id"]==record["geometry_id"], k+" master")
        related = [r for r in interfaces if k in (r["a"],r["b"])]
        near = {p for r in related for p in [r["a"],r["b"]]}-{k}
        first = [r["step"] for r in steps if k in r["parts"].split()]
        motions = [x for x in actions if k in x["parts"].split()]
        relevant = set(first) | {x["step"] for x in motions+related}
        direct = [f for f in frames if k in f["related_part_ids"].split()]
        other = sorted({f["card"] for f in frames if near.intersection(f["related_part_ids"].split())
                        or relevant.intersection(f["related_steps"].split())}-{f["card"] for f in direct})
        cards.append(dict(**record, modes=part["capsule"]+(" 暂存" if not part["installed"] else "")+
                          (" → Combined" if k in combined else " → 留出"),
                          pages=" ".join(s+"@"+book[s]["pages"] for s in book if s in relevant),
                          moving_shots=" ".join(x["step"]+"."+x["shot"] for x in motions),
                          neighbors=" ".join(sorted(near)),
                          engineering_fits=" ".join(r["step"]+"/"+r["interface"]+"@"+r["nominal_gap_mm"] for r in related),
                          direct=" ".join(sorted({f["card"] for f in direct})) or "补查",
                          context=" ".join(other), focus=" ".join(f["file"].split("/")[-1].split(".")[0]
                              for f in frames if k in f["focus_ids"].split()),
                          xyz_BU=" × ".join(map(str,part["dimensions"])), triangles=part["faces"]))
        # Separate the moving role, the fixture role, and the stationary rest
        # clearance. A gap at rest is not a minimum over a moving path.
        delta = by_master[part["geometry_id"]]
        require(k in delta["new_part_ids"].split(), k+" instance not in mesh comparison")
        transfer = [x["standalone"]+" → "+x["combined"] for x in changes if k in x["parts"].split()]
        moving_checks=[checks_by_id[x["step"],x["shot"]] for x in motions]
        related_paths=[x for x in motion if k in x["moving"].split() or k in x["fixed"].split()]
        direct_frames=[f["source"]+"@"+f["time_mm_ss_mmm"] for f in direct]
        resting, chains = [], []
        for mode in MODES:
            if (mode,k) not in placed:
                continue
            group = [x for x in supports if x["part"]==k and x["mode"]==mode]
            chain = group[0]["down_to_base"].split()
            require(chain and chain[0]==k and all((mode,j) in placed for j in chain), k+" support")
            chains.append(mode+"="+"→".join(chain))
            neighbors = [(float(r["nominal_gap_mm"]), r["b"] if r["a"]==k else r["a"])
                         for r in near_pairs if r["mode"]==mode and k in (r["a"],r["b"])]
            require(neighbors,mode+" "+k+" isolated")
            distance,other=min(neighbors)
            require(distance>0.,mode+" "+k+" rest gap")
            resting.append(f"{mode}={other}@{distance:.7f}")
        outcomes.append(dict(order=record["order"],batch=record["batch"],part_id=k,geometry_id=part["geometry_id"],
                             change=delta["change"],hand_over=" ".join(transfer) or
                             ("M07 加入瞄准镜" if k==SIGHT else "独立装配留出"),
                             nearest_at_rest_mm=" | ".join(resting),support_paths=" | ".join(chains),
                             moving_shots=len(moving_checks),poses_when_moving=sum(int(r["poses"]) for r in moving_checks),
                             path_count_as_moving_or_fixed=len(related_paths),
                             video_times=" ".join(direct_frames) or "仅邻件或同组线索",
                             evidence=" ".join(sorted({f["source"] for f in direct})) or "见 Parts.csv · context"))
    report("Review",outcomes,write)
    report("States",state,write)
    report("Parts",cards,write)
    print(f"{len(pages)} pages, {len(state)} steps, {len(actions)} shots, "
          f"{len(parts)} IDs, {len(models['meshes'])} masters, {len(changes)} transfers, "
          f"{len(combined)} installed + {len(OMIT)} reserved, {len(frames)} frames")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    audit(parser.parse_args().write)
