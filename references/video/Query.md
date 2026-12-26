# 按零件查询实拍、装配与复测

[时间码查询](index.html) · [V3 归位与注意事项](index.html#source=V3) · [V4 全舱门展开](index.html#source=V4) · [顶盖前窗动作](index.html#part=A02_C&role=focus&source=V4) · [背部弧罩](index.html#card=K26) · [滑舱前移](index.html#card=K24)

浏览器直接打开本目录的 `index.html`。选中时间点可查同组题注、原视频链接、逐帧角色、说明书页、图组说明及复测记录。若只记得外形，先搜“带纹圆筒”“百叶”“错台”“脱出”等词。点击零件号可按完整实例筛查，清空图组和来源限制后可跨视频比对。按“关注”查操作部位，按“参照”查邻件，按“整组”找可能受影响的部件。画面中无法分清左右时会列两侧候选，建模前应先查看证据类型。

[实拍对照](../VideoMechanisms.md) · [逐帧索引](Frames.csv) · [复测记录](Retest.csv) · [装配步骤](../assembly/Steps.csv) · [装拆动作](../assembly/Actions.csv) · [零件清单](../print/Parts.csv) · [查询脚本](../../scripts/video_query.py)

在 `GUNDAM-CAPSULE` 目录运行以下命令。脚本只用 Python 3 标准库，直接读仓库里的表格和本地路径，离线可用。更新 CSV 后，下次查询即生效。

> 公开版提供题注、署名、原视频链接与时间码，未附实拍截图或截图图册。查询可离线使用，观看原视频需要联网。若播放器未自动定位，请按标注时间手动跳转。
>
> 完整复核须在本地备齐全部截图，路径与 Frames.csv 的 file 列一致。仅有公开版时，`video_query.py --check`、`logic_review.py`、`test_appearance.py` 及依赖原帧的网页生成和逐件复核脚本不能完成全套检查。

## 从一件零件开始

例如调整面柱 `Armor_26` 时，先查容纳它的顶架、顶盖和传感器，再查合体装入的顺序。最后查看颊板与下巴的动作，检查改动是否影响开脸。

```powershell
python scripts/video_query.py --part Armor_26
python scripts/video_query.py --part A26 --card K08 --step M24
python scripts/video_query.py --source V1 --card K08 --frame 6126 --neighbors
python scripts/video_query.py --part A26 --card K11 --json
```

第三条命令可定位 [V1 第 6126 帧 · 03:24.200](https://xhslink.com/o/A7R7KaOh9nW)，源时间码为 `03:24.200`。前后各带出一个同组时间点。[K08](../VideoMechanisms.md#K08) 记录成品展示，[M24](../assembly/Combined.md#M24) 指向第 4 册第 24–25 页的装配操作。判断能否在成品上完整开盖，还要查 [T03 的首碰和未测项](Retest.csv)。图组关联到 A26 只说明这段动作与面柱有关，画面中可能看不见它。

## 组合筛选

| 参数 | 查找范围 |
| --- | --- |
| `--part Armor_11` | 完整实例 ID 精确匹配，只取 `Armor_11`。共享同一母件的其他实例须另查。 |
| `--part A11` | 短号查同一说明书编号，包括 `Armor_11` 和 `Armor_11_Ram`。A、F、C 分别代表 Armor、Frame、Cockpit。带后缀如 `A11_Ram`、`F17_Front_L`、`C02_E` 精确匹配。 |
| `--step A11` | 查图组关联的装配步骤 A11。A、F、C、M 分别指外甲、内构、驾驶舱和合体分册。文本结果同时列出该步骤的安装、拆卸和行程。 |
| `--source V1`、`--frame 6126` | 按来源和源视频零基帧号定位。不同来源可以有相同帧号，建议一起指定。 |
| `--card K08` | 按图组取帧记录及对应复测记录，包括覆盖多个图组的测试。 |
| `--state 展开`、`--view 侧后`、`--evidence 部件推定` | 按状态、视角、证据类型精确筛选。状态兼查图组和单帧。每项可重复，匹配其中任意一个值。 |
| `--text 顶盖` | 查主题、图组状态、图注、文件名、作者和逐帧的状态、动作、视角、依据、疑点。 |
| `--role focus` | 只取逐帧标为观察主体的零件。省略 `--part` 时取所有有主体的帧。 |
| `--role reference` | 只查逐帧标出的参照件，可用其位置对照相邻零件。 |
| `--role related` | 只查图组关联。省略 `--role` 时合并三种角色。 |
| `--neighbors 2` | 每条命中前后各取最多两条同来源、同图组的记录。省略数字时各取一张，不加此参数时只取命中帧。 |
| `--limit 5` | 最多显示前五条直接命中，另带邻帧。总命中数仍按全部数据统计。 |
| `--json` | 输出 UTF-8 JSON，适合脚本调用。 |
| `--check` | 备齐本地截图后单独运行，核对截图路径、主键、零件、步骤和复测图组引用。输出统计及错误清单。 |

不同筛选条件同时满足才命中。可重复指定 `--part`、`--step`、`--card`、`--source` 或 `--frame`，同一参数的值取并集。多个 `--text` 要求全部子串出现。编号和子串忽略大小写。

```powershell
python scripts/video_query.py --part F17 --role focus --neighbors 2
python scripts/video_query.py --part F03_Neck --role reference --card K03 --card K04
python scripts/video_query.py --step M03 --source V2 --text 红柱
python scripts/video_query.py --part C17 --step M36 --role related
python scripts/video_query.py --source V3 --card K19 --text 凸起 --neighbors
python scripts/video_query.py --source V4 --card K26 --view 侧后 --state 展开 --json
python scripts/video_query.py --source V4 --part A02_C --role focus --neighbors
python scripts/video_query.py --check
```

结果按图组、来源、零基帧号排序。邻帧从完整索引取，可能不满足原筛选条件，重叠的上下文只列一次。两个时间点之间可能隔着剪辑或换机位。时间码始终沿用来源记录，查询时不按固定帧率换算。

## 在建模脚本中调用

以下示例从仓库根目录运行。调用方可用 `source_url` 和 `time_mm_ss_mmm` 定位原片，用 `card_link` 和 `steps[].link` 打开图组及分册说明。

```python
import json
import subprocess
import sys

raw = subprocess.check_output([
    sys.executable, "scripts/video_query.py", "--part", "Armor_26",
    "--step", "M24", "--neighbors", "1", "--json",
])
data = json.loads(raw)
print(data["message"])
for frame in data["frames"]:
    print(frame["matched"], frame["source_url"], frame["time_mm_ss_mmm"], frame["card_link"])
for test in data["retests"]:
    if test["first_contact"]:
        print(test["test"], test["start"], test["pose"], test["first_contact"])
```

| JSON 字段 | 来源与解释 |
| --- | --- |
| `count`、`shown`、`neighbors` | 直接命中总数、显示的直接命中数、附带邻帧数。`frames[].matched` 标明是否属于这次显示的直接命中。 |
| `frames` | 保留 [Frames.csv](Frames.csv) 的图组 `card`、来源 `source`、作者、原链接、`time_mm_ss_mmm`、`frame_0based` 等。`file` 相对本目录，`path` 与 `card_link` 相对仓库根目录。`related_steps` 和 `related_part_ids` 为数组。 |
| `frames[].has_detail` | 是否有对应的逐帧记录。`state` 是原图组状态，`detail_state` 才是逐帧状态。`focus_ids`、`reference_ids` 为完整 ID 数组。`action`、`view`、`evidence`、`issue` 记录动作、视角、证据及疑点。 |
| `resolved_part_ids`、`parts` | 查询短号展开后的实例清单，以及结果中出现的零件信息。按 ID 查 `geometry_id` 和已安装的 `modes`。 |
| `card_notes` | 按图组编号取 `observation` 实拍、`model` 当前工程、`verification` 建模复测及 `page` 本地图册页码。正文取自可编辑的装配联动文档。 |
| `steps`、`actions` | 用 `step` 关联分册页码、就位零件、动作序号 `shot`、正逆操作和行程。指定 `--step` 后只展开所选步骤。这些是工程装拆记录，图组内单帧未必对应某个具体动作。 |
| `retests` | 通过图组关联 [Retest.csv](Retest.csv)，将 `K07–09` 等范围展开为 `card_ids`。查验时结合 `start`、`model_revision`、`status`、`pose`、`first_contact` 和 `min_gap_mm`。空值表示未记录。 |

**维护逐帧标注**　在 [Details.csv](Details.csv) 中维护 `file,focus_ids,reference_ids,state,action,view,evidence,issue`。`file` 与逐帧索引逐字相同，每个路径一行。两个 ID 字段可空，多个完整实例 ID 以空格隔开。缺表或缺行时仍可按图组关联查，主体和参照保持空白。用 `--check` 查看 `unannotated` 和 `errors`，逐帧证据缺失时保留缺口。

**本地维护**　备齐完整截图并同步更新标注和复测表。在项目根目录运行 `python scripts/video_query.py --check`，确认通过后再运行 `python scripts/video_index.py`。后一个命令生成含本地图片链接的工作页。发布时须另行导出时间码索引。

正常查询即使零命中也返回退出码 0，此时 `count` 为 0，`frames` 为空，`message` 提供提示。校验发现引用错误时返回 1，参数或读表出错时返回 2。数字复测、临时几何和实拍观察应分别记录，图中投影角不能直接作为关节限位。
