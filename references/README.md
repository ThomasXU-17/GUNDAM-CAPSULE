# 零件比对与建模协作指南

> **GitHub 公开版**　[221 条实拍记录](data/observations/video/Timecodes.md)包含作者、原视频链接、时间码和零基帧号。第三方实拍图片及截图图册仅在本地保存。可直接查询标注、步骤和研究记录。导出含实拍的原图包或重新逐图核验前，需要在清单指定位置备齐哈希一致的图片。

一次交接围绕一个能验收的问题展开。**比对 Agent 写清哪里有偏差、依据是什么、怎样算改好。建模 Agent 按意见编号取回原文，核对后改模，再用同一编号回传结果。** 两者不需要共享聊天记录。

| 你的任务 | 从哪里开始 | 完成时交付什么 |
| --- | --- | --- |
| 比对原图与模型，提出修改意见 | [一、比对并提交意见](#一比对并提交意见) | 可查询的意见 ID、证据位置、修改范围和验收标准 |
| 根据意见修改模型 | [二、取回意见并改模](#二取回意见并改模) | 改动或保留原状的依据、工程版本、复测结果及回执 ID |
| 接续上一轮工作 | [三、判断哪些意见还要处理](#三判断哪些意见还要处理) | 每条意见的最近处理结果和下一步 |

所有命令都在 `GUNDAM-CAPSULE/` 根目录运行。查询返回的资料路径相对 [references/data/](data/)。详见[查询命令与 Python API](script/README.md)和[工程约定](../AGENTS.md)。

**先确认任务来源。** 用户已有[正式纠正单](data/research/corrections/Current.md)时，先读单页的“当前有效指导”和最新标注图，交接时引用该单，验收后回填原单。Agent 自行发现的问题走下述意见流程，保留意见作者和证据来源，不代用户开单。若任务是首次独立判读，只领取[中性资料包](script/README.md#给独立判读者准备原图)，交稿后再开始模型比对。

## 一、比对并提交意见

### 1. 定位原件和模型

以下用外甲 26 号面柱演示。先查已有意见和回执，避免重复提单，再打开原图与对应版本的模型。

```powershell
python -B references/script/ref.py research Armor_26 --history --json
python -B references/script/ref.py part Armor_26 --json
python -B references/script/ref.py manuals Armor_26
python -B references/script/ref.py images --number Armor_26 --visible --json
python -B references/script/ref.py image V2_11340
python -B references/script/ref.py step M24 --json
```

- 用 `--number` 查官方编号，`--geometry` 查同款母件，`--instance` 查特定实例。只认到编号时保留这一层精度。例如看到 `Frame_03` 的连杆轮廓，仍可能无法判断左右。
- 用说明书确认分件、方向和装配顺序。实拍用来核对外形、遮挡和实际动作。`--related` 可以补查邻件和前后过程，关联命中本身不能证明零件可见。
- 记录实际查看的模型版本或提交、母件、实例、装配形态、步骤和视角。对齐姿态、投影和比例后再判断偏差。若视角足以解释差异，先写明需要补拍或复核的条件。

### 2. 一条意见写一个可验证的问题

用 UTF-8 准备 `opinion.md`。下面的字段可以直接作为正文提纲。

```markdown
# 〈意见 ID〉 · 〈零件和具体部位〉

- 比对人及基线：〈Agent 代号、日期、模型版本或提交、形态、步骤、视角〉
- 对象：〈原册编号、geometry_id、part_id、相关邻件和受影响形态〉
- 原始依据：〈册图 ID、页码及箭头位置，实拍 ID、零基帧号及画面区域〉
- 直接观察：〈实物能看清什么，当前模型同一位置是什么样〉
- 判断与未知：〈差异、可能的其他解释、反例、还缺什么证据〉
- 修改建议：〈改哪里、保留哪些边界或配合面、哪些地方暂时别改〉
- 验收标准：〈用哪个视角或哪段动作复核，满足什么条件才通过〉
```

例如，面柱在正视图里显得偏窄时，先对照原册和不同偏航角的等高投影。若改变视角就能解释差异，建议补拍正面带尺照片，并保留现有宽度。不要把单张图片的像素比例直接换算成改模毫米数。

### 3. 把意见登记到资料库

在临时工作目录准备与正文配套的 `opinion.json`。下例只演示格式，实际提交时替换 ID、编号和摘要。建议 ID 采用 `REC-原册编号-日期-序号`，全库唯一。同一问题涉及多件时选一个主编号，正文列全受影响的零件。

```json
{
  "id": "REC-Armor_26-20261227-01",
  "number": "Armor_26",
  "role": "recommendation",
  "status": "proposed",
  "summary": "复核面柱正面宽度。先排除视角差异，再判断是否需要改形。"
}
```

下面假设两份文件位于项目的 `cache/`。执行前换成实际文件路径。只有确实使用了已交付批次时才填写可选的 `batch` 字段。

```powershell
python -B references/script/ref.py add-report cache/opinion.json cache/opinion.md
python -B references/script/ref.py research Armor_26 --status proposed --read --json
python -B references/script/ref.py check
```

确认能按 ID 取回完整正文后，交给建模 Agent **原册编号、意见 ID 和一句话目标**。工具将正文复制到 `data/research/reports/<编号>/`，在 [records.jsonl](data/research/records.jsonl) 登记路径和哈希并重建索引。不要只把意见留在聊天、临时文件或 SQLite 中。

## 二、取回意见并改模

### 1. 先核对意见是否仍适用

```powershell
python -B references/script/ref.py research Armor_26 --history --read --json
python -B references/script/ref.py neighbors Armor_26
python -B references/script/ref.py dependencies Armor_26
python -B references/script/ref.py engineering Armor_26 --mode Combined
```

按指定 ID 找到意见正文和已有回执，再打开引用的原图。核对当前母件是否已经变化、问题能否复现、有没有更新的用户指导。发现意见冲突时并列说明证据和适用条件。若当前版本已符合要求，记录验证依据即可。证据不足时写清缺口，保留有争议的几何。

### 2. 修改并逐项验收

1. 按[逐件表](data/engineering/logic/Parts.csv)、[精修顺序](data/engineering/logic/Order.csv)和[专项复核](data/archive/docs/EngineeringChecks.md)确认母件、全部共享实例、邻件和适用形态。保存与原图同视角的改前对照。
2. 在工程中修改有依据的部位。保持稳定的零件 ID，检查独立装配与合体装配中的装入、逆拆、换装、成品活动和复位。遇到干涉先核对预装、次序和轴心，避免直接按碰撞框切除材料。
3. 逐项对照意见的验收标准，记录改后同视角对照、首碰位置或最小净距、测试条件与单位。按[工程约定](../AGENTS.md#逐件建模与实拍复核)运行适用的工程检查并更新关联记录。未做的试验写“未测”。`ref.py check` 只验证资料库，模型仍需工程验收。

### 3. 用新报告回传处理结果

回执 ID 使用原意见 ID 加 `-R001`，下一轮用 `-R002`，依次递增。正文 `result.md` 写明**原意见 ID、执行人、改前和改后版本、实际改动或未改原因、逐条验收结果、证据路径、未测项与下一步**。以下 `result.json` 是证据不足时的示例。

```json
{
  "id": "REC-Armor_26-20261227-01-R001",
  "number": "Armor_26",
  "role": "implementation",
  "status": "blocked",
  "summary": "现有视角无法排除透视差异，暂未调整宽度。需要正面同平面带尺照片。"
}
```

```powershell
python -B references/script/ref.py add-report cache/result.json cache/result.md
python -B references/script/ref.py research Armor_26 --history --read --json
python -B references/script/ref.py check
```

如果还改过工程生成的源表，先运行 `python -B references/script/ref.py build`。核实意见和回执都能查到。涉及正式纠正单时，把结果及回执 ID 同步写回原单。

## 三、判断哪些意见还要处理

**按同一意见下序号最大的回执判断进度。** 这是协作约定。现有 `add-report` 只追加报告，不会自动改变原意见的 `proposed` 状态。仅查 `--status proposed` 会看到已处理的意见，`--unresolved` 只查标成 `unresolved` 的研究记录。不要覆盖原文或用同一个 ID 重交。

| 最新回执状态 | 接手动作 |
| --- | --- |
| 暂无回执 | 读取意见，核对当前模型 |
| `blocked` | 先解决回执中列出的证据或工程缺口 |
| `partial` | 继续未完成的修改或复测 |
| `verified` | 验收标准已满足，保留可复查的依据 |
| `declined` | 有反证或意见已不适用，查阅原因后避免重复改动 |

在项目根目录运行以下 Python 代码，可列出全部尚需跟进的建议。拿到编号后按第二节读取原文。新证据推翻旧建议时，在旧建议下追加说明原因的回执，再用新 ID 提交修订意见并引用旧 ID。

```python
from references.script import ReferenceDB

with ReferenceDB() as db:
    for part in db.parts():
        rows = db.research(part["number"], history=True)
        for note in rows:
            if note["role"] != "recommendation" or note["status"] != "proposed":
                continue
            prefix = note["id"] + "-R"
            replies = {
                int(r["id"][len(prefix):]): r for r in rows
                if r["role"] == "implementation" and r["id"].startswith(prefix)
                and r["id"][len(prefix):].isdigit()
            }
            latest = replies[max(replies)] if replies else note
            if latest["status"] not in {"verified", "declined"}:
                print(note["number"], note["id"], latest["status"], latest["summary"])
```
