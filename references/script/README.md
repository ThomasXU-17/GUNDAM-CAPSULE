# 零件资料查询与管理

> **GitHub 公开版**　[221 条实拍记录](../data/observations/video/Timecodes.md)包含作者、原视频链接、时间码和零基帧号。第三方实拍图片及截图图册仅在本地保存。可直接查询标注、步骤和研究记录。导出含实拍的原图包或重新逐图核验前，需要在清单指定位置备齐哈希一致的图片。

提交修改意见、接手建模或回填验收结果，请先看[零件比对与建模协作指南](../README.md)。

在 `GUNDAM-CAPSULE` 根目录运行命令。使用 Python 3.11 或更新版本和支持 STRICT 表的 SQLite 3.37+。本机已用 Python 3.13、SQLite 3.50 验证。查询只用标准库，可完全离线运行。

```powershell
python -B references/script/ref.py part Armor_26
python -B references/script/ref.py images --number Armor_26 --visible
python -B references/script/ref.py image V2_11340
python -B references/script/ref.py coverage --number Frame_03
```

首次查询会自动构建本地索引。每个命令都接受 `--json`，错误信息写入标准错误流，退出码非零。用 `python -B references/script/ref.py --help` 查看全部命令。查询返回的数据路径相对 [references/data](../data/)。

[原册与 PDF](../data/originals/manuals/README.md) · [零件编号图](../data/archive/docs/Parts_Index.png) · [当前纠正任务](../data/research/corrections/Current.md) · [装配分册](../data/archive/docs/Assembly.md) · [迁移记录](../data/archive/migration/README.md)

## 先明确查询对象

| 用法 | 返回范围 |
| --- | --- |
| `part Armor_11` 或 `part A11` | 原册 11 号，包括本体和伸缩杆 |
| `part --instance Armor_11` | 该具体实例 |
| `images --geometry Frame_21_L` | 可辨认这一款母件的实拍，包括无法区分左右的同款画面 |
| `images --instance Frame_21_R` | 明确识别为右侧这一实例的区域 |
| `step A11` | 外甲分册的步骤 A11 |
| `parts --text 摆臂` | 按名称找候选编号。单件查询遇到多个候选会提示明确指定 |
| `parts --assembly Combined --visible --no-independent` | 参与合体、有可见记录且未登记独立报告的编号 |

每帧只返回一次。`images --json` 中 `matches` 保留该帧所有命中位置或关联理由。框用原图像素表示，左上角为原点，`x,y,width,height` 不含右下边界。能确认编号但无法定位具体母件的区域仅参与编号查询。

## 从原图和步骤查证

```powershell
python -B references/script/ref.py manuals Armor_26
python -B references/script/ref.py images --number Armor_26 --source V2 --visible --json
python -B references/script/ref.py images --number Armor_26 --occluded
python -B references/script/ref.py images --number Armor_26 --related --limit 5
python -B references/script/ref.py images --contains Armor_26 Armor_21 --visible
python -B references/script/ref.py regions V2_11919
python -B references/script/ref.py images --step M24 --kind frame
python -B references/script/ref.py images --mechanism 颈 --limit 10
python -B references/script/ref.py images --review-status unreviewed
python -B references/script/ref.py coverage --missing
```

- 指定零件时默认返回 `full`（完整）和 `partial`（局部）两类。用 `--uncertain` 查无法确认，用 `--occluded` 查有依据的遮挡，用 `--all-states` 查四类记录。无记录与已确认遮挡分开处理。核验进度由整图记录单独管理。
- `--related` 用于查图组、步骤、邻件和前后帧等关联。它与可见性筛选分开使用。可叠加 `--action`、`--state`、`--card`、`--source`、`--text`。通过 `--origin legacy` 或 `--origin manual` 区分迁移和新增的记录。
- `V2_11340` 与 `VID-V2-011340` 指向同一张零基视频帧。说明书原图 ID 如 `MAN-ARMOR-002`，末尾是原图序号，实际起止页见 `start_page`、`end_page`。
- 迁移时，面柱可见 5 帧，V2 第 10920 帧被遮挡。内构 03 可见 29 帧，第 11919 和 11955 帧各有两处只认到编号的标注。以上数据来自原有核验记录，追加新证据后统计可变化。

## 查装配、研究和实测

```powershell
python -B references/script/ref.py neighbors Armor_26
python -B references/script/ref.py relation Armor_26 Armor_21
python -B references/script/ref.py dependencies Frame_03
python -B references/script/ref.py step M24 --json
python -B references/script/ref.py research Armor_26 --unresolved
python -B references/script/ref.py research Armor_26 --history
python -B references/script/ref.py search 面柱 --history --limit 10
python -B references/script/ref.py engineering Frame_03 --version v0.3.3
python -B references/script/ref.py datasets
python -B references/script/ref.py records engineering/assembly/Paths.csv --where step=M24 --limit 5
python -B references/script/ref.py records observations/video/Retest.csv --text 颈部
```

`step` 关联说明书、前置步骤、装拆动作、实拍和工程接口。邻件来自逐件记录，接触与间隙来自工程检查。它们只能说明被测模型的情况。

`research` 默认展示当前记录和未解决的问题。`--history` 加入封存报告，`--read` 读取正文。`search` 返回文档路径、标题、行号及命中片段。原有研究的 P03、P04 为独立判读，P01、P02 为辅助记录。[B001 阅读副本](../data/research/batches/Armor_26/B001.read.md)提供有效链接，[封存原件](../data/research/batches/Armor_26/B001.md)保留原始字节及原有路径。

`engineering` 按 `--version` 查逐版修改，按 `--mode` 查装配形态的接触、几何和接口。其他工程表由 `datasets` 列出，`records` 按列名精确匹配，多个 `--where` 同时生效。结果含命中总数、从 1 开始的数据行号和记录。历史 CSV 需显式加 `--history`。

## 给独立判读者准备原图

```powershell
python -B references/script/ref.py export --number Armor_26 --blind --batch B001
python -B references/script/ref.py export --number Frame_03 --blind --all-media
python -B references/script/ref.py export --number Frame_03 --blind --ids VID-V2-011919 VID-V2-011955
```

只交付导出目录中的 `Task.md`、`manifest.json` 和 `images/`。导出时逐项检查 SHA-256，图片按序号命名，保留原始字节。默认新建在 `data/generated/exports/`，可用 `--output` 指定不存在的目录。

- `--batch` 严格回放封存顺序。B001 包含 9 张说明书原图和 29 张实拍，5 张后补帧另存。
- `--all-media` 包含全部原图，排除 PDF。全新独立检索优先使用此方式，避免先前选图影响覆盖。
- `--ids` 只导出手选的图片。省略以上选项时合并相关册图、可见图和关联图。默认选图使用既有判断，包内不包含结论、模型和标注。

实际交付后，组织者用 `lock-batch --number Frame_03 --batch B001 <导出目录>/manifest.json` 固定新批次。清单的编号、顺序、来源和原图哈希必须匹配。同一编号下的批次不可覆盖。所有导出动作本身都不会登记交付。

## 用 Python 组合查询

```python
from references.script import ReferenceDB

with ReferenceDB() as db:
    part = db.part(number="Armor_26")
    hits = db.images(number="Armor_26", source="V2", visibility=["full", "partial"])
    for hit in hits:
        print(db.data / hit["path"], hit["matches"])
    regions = db.regions(image="V2_11919")
    candidates = db.parts(assembly="Combined", has_visible_images=True, independent_review=False)
    gaps = db.research(number="Armor_26", status="unresolved")
    path_samples = db.records("engineering/assembly/Paths.csv", where={"step": "M24"}, limit=5)
```

`ReferenceDB(data=...)` 可读取隔离副本，命令行用 `ref.py --data <目录> <命令>`。也可设置 `GUNDAM_REFERENCE_DATA`。SQLite 连接只读。请在结束查询后再写入源数据和重建索引。

## 新增与修订

以下是命令格式，尖括号表示调用时替换的参数。

| 命令 | 保存内容 |
| --- | --- |
| `register <原图> --source <来源> [--frame <零基帧号>]` | 登记 JPEG、PNG 或 WebP。缺省为照片，指定帧号时登记视频补帧 |
| `annotate <标注.json>` | 新增一处观察。修订需给出原 ID 和完整新记录，并加 `--replace` |
| `mark-reviewed <图片ID> --scan "<整图观察>"` | 显式标记整图已核验。登记单个框不会自动改变核验状态 |
| `add-report <元数据.json> <报告.md>` | 保存正文和指纹。元数据至少包含 `number`、`role`、`status`，可附 `batch`、`summary` 和唯一 `id` |

标注字段包括 `media_id`、`number`、`status`、`evidence`。能定位时加 `geometry` 或 `instance`。可见记录必须附整数 `x,y,width,height`，遮挡与无法确认时不填坐标。修订前后的内容记录在 `data/archive/edits/`。写入后会重新校验并构建，出错时回退本次改动。

## 数据和校验

| 数据目录 | 维护内容 |
| --- | --- |
| [originals](../data/originals/) | 说明书、视频截图、照片和统一原图清单。本地保存实拍截图，公开版按时间码索引 |
| [entities](../data/entities/) | 编号、母件、实例及别名 |
| [observations](../data/observations/) | 逐处识别、逐图核验、原视频表和补帧动作 |
| [relations](../data/relations/) | 邻件、步骤、说明书清单图、可追溯的关联记录 |
| [research](../data/research/) | 批次、独立报告、复核、问题和纠正单 |
| [engineering](../data/engineering/) | 装配、逻辑、外观和打印的版本化记录。工程脚本仍直接读写这些表 |
| [archive](../data/archive/) | 原有导航、旧表、历史文档和迁移映射。旧表中的相对路径按[迁移清单](../data/archive/migration/files.jsonl)解释 |
| `generated/` | 本地可再生的 SQLite 和导出目录，Git 忽略 |

结构化数据位于 JSONL 和 CSV。数据库表结构及字段约束见 [core/database.py](core/database.py)。保留既有工程表作为工程脚本的读写依据。旧关联记录按来源封存为可查询数据，新增关联需在 `relations/relevance.jsonl` 登记，单条观察不会推断邻件、装配顺序或动作。旧版 [216 帧查询页](../data/observations/video/index.html)提供图组查询。旧脚本校验和网页重建需要完整原帧，查询全部补帧请通过新入口。

```powershell
python -B references/script/ref.py build
python -B references/script/ref.py check
python -B references/script/ref.py check --migration
python -B -m unittest discover -s references/script/tests -v
```

直接修改源表后先执行 `build`。只有通过校验的新数据库才会替换旧索引。日常用 `check` 查原图、指纹、识别层级、坐标、批次、步骤和工程清单。可选的 `--migration` 额外对比迁移时的固定文件指纹，后续合法修改也会产生差异。迁移前四个旧索引脚本只保存在工程外备份。资料迁移后的工作版网页按[网页复核流程](../../viewer/README.md)使用 `--review` 复验。
