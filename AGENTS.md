# RX-78-2 Blender 工程约定

## 按本次角色选择入口

比对实物与模型、提交修改意见或根据意见改模时，先看[两类 Agent 的交接流程](references/README.md)。按意见 ID 查原文和最新回执。

| 本次角色 | 读取顺序 |
| --- | --- |
| 资料整理者 | 从 [资料查询与管理](references/script/README.md)进入。用 `python -B references/script/ref.py` 的 `manuals`、`images` 和 `image` 查询原图，区分可见和动作关联。用 `export --blind` 准备原图，仅在实际交付后用 `lock-batch` 封存清单。 |
| 首次独立判读者 | 在全新上下文中只领取中性任务、当批清单和列出的第一手原图。组织者将这些材料单独交付。先逐图记录观察、推断和未知，再提交独立初稿。项目介绍、索引图注、纠正单、工程约定细则、模型与他人答卷留到交稿后。已读过目标件结论的参与者注明“知情复核”。 |
| 交稿后复核者 | 先固定各人初稿及其校验值。按有分歧的原图位置或帧号回看，再对照相关历史报告、有效纠正指导和带版本的工程证据，分别记录相符、偏差和证据缺口。 |
| 工程修改者 | 先读 [项目说明](README.md)和[资料入口](references/script/README.md)。接续已有纠正任务时按下文读取正式纠正单。动母件前完成逐件建模、实拍及[零件专项复核](references/data/archive/docs/EngineeringChecks.md)，验收后回填结果。 |

资料查询代码统一放在 `references/script/`，资料、原件和生成物统一放在 `references/data/`。用 `--number` 查原册编号，`--geometry` 查同款母件，`--instance` 只查具体实例。全新独立检索可用 `export --blind --all-media`。不要将旧候选表或报告交给首次判读者。源表变化后执行 `python -B references/script/ref.py build` 和 `python -B references/script/ref.py check`。

以下各节用于工程、纠正和发行任务。以 references/data/originals/manuals 中的清单及装配图为编号和装配依据，保留原图。
- 建模、工程与预览文件使用英文名称。外甲为 Armor，内构为 Frame，核心战机驾驶舱为 Cockpit，合体为 Combined。
- 遵循[版本号约定](CONTRIBUTING.md#版本号约定)。初始版本为 `0.1.0`。`a.b.c` 依次表示大版本里程碑、功能变化、模型变化。标签、预览目录和网页统一使用 `va.b.c`，如 `v0.1.0`。
- checkpoints 和 manifests 中的四套装配只使用装配名，不加阶段号或版本前缀。共享母件清单为 manifests/Parts.json，验收记录为 manifests/assets.json。每次发布用 scripts/preview.py 在新的 previews/va.b.c/ 目录生成四张多视图，避免覆盖历史预览。零件总览为 references/data/archive/docs/Parts_Index.png。
- 每个 Release 应包含对应的独立交互网页 release/index.html。生成四张多视图后按 viewer/README.md 构建、验证并测试网页，与同一版本的工程和清单一起归档。历史网页保留在对应的 Git 标签和 Release 中。按[网页与发行版](CONTRIBUTING.md#网页与发行版)分别核对本地快照、GitHub 附件和 Pages 部署，发布后更新核对日期和链接。
- 交互网页默认中文，在页眉提供中文和 English 切换按钮。新增界面文字同步维护两种语言。
- 以说明书编号分别建模。每个独立实例保留独立网格对象和稳定的 part_id，同号件用后缀区分。更新模型时同步维护装配位置属性、分册清单和预览。
- 坐标系采用 Z 向上、负 Y 向前。说明书没有零件实测尺寸，几何与清单沿用相对单位。区分图中可见结构与推定结构。
- 四种装配共用 configs/dimensions.json 的固定比例基准，详见 references/data/archive/docs/Dimensions.md。不要根据各装配的外包尺寸分别缩放。工艺间隙、补偿和公差使用 configs/manufacturing.json 的毫米参数。null 表示未标定，不能当作零。同一实例在不同装配中通过 geometry_id 链接 assets/Parts.blend 中同一份网格。只用刚体位姿换装，实际独立的活动部位分开建模，详见[母件与几何验收](references/data/archive/docs/Solids.md)。
- 修改共享零件时检查独立装配与合体装配。独立场景保持本套形态。用 scripts/verify.py 检查编号、母件哈希、装配复位、闭合实体、间隙和指定接口。按[打印复核说明](references/data/engineering/print/README.md#重跑)核对步骤分组和运动路径。
- P1 接口尺寸集中维护在 configs/mechanisms.json。对照[机构与拆装](references/data/archive/docs/Mechanisms.md)同时更新配合面、运动路径、安装与拆卸提示、剖面和两种语言的网页。变更运动或母件后，刷新区间、止挡、支撑、整组拔出和逐动作回放记录，核对安装、拆卸与玩法。从散件进入说明书预装状态时，用 scripts/prepare_kit.py 核对起止位姿、移动路径及换位空间，保留原册步骤编号。换装路线由 scripts/changeover.py 核对。拆卸与换装的双语提示共用 configs/guide_notes.json。切勿将草稿检查结果用于发布。
- 打印修复按[零件索引](references/data/engineering/print/Tasks.md)查找 Issue，记录配合双方的 ID、装配步骤和目标。按[打印构建流程](references/data/engineering/print/Build.md)运行 scripts/print_build.py，在 build/print/ 比较修复前后报告。试件和临时报告不入库。
- 单件几何、切片、试打、接口试装和重复拆装分别验收。按[试验模板](references/data/engineering/print/Trial.md)记录样本、工艺、实测值、失效与复测结果。没有实测依据的阶段标为未测。网页展开、展示模型验收和试件导出均不能证明可制造或可拆装。

## 接续纠正任务时的读取顺序

1. 从[当前纠正任务](references/data/research/corrections/Current.md)进入，打开用户指定或排在最前的正式纠正单 `Issue.md`。入口为空时，等待新的纠正反馈。填写示例只供开单时参考。
2. 先读单页顶部的“当前有效指导”，再打开其中链接的最新标注图和仍适用的补充图。核对装配状态、圈注的边缘或动作、本轮交付物和判断标准。同一问题以后续明确的指导为准。需要追查某个结论时再读单页底部的变更记录。
3. 按单内“本轮依据”打开指定的说明书页、实拍原帧或专项记录。先完成当前的对照或定位。确定要动母件时，按下节规定重查逐件表、精修顺序、相关原图与关联动作，复核各适用形态。验收时回到同一张单，按所列判断标准记录结果和复测依据。
4. 收到同一问题的新反馈，把原图追加到该单的 `evidence/`，更新顶部的原话、依据和下一步。若改变了之前的判断，在变更记录说明哪一条被替代以及缘由，并同步更新当前任务入口。不同问题另用[模板](references/data/research/corrections/template/Issue.md)开单。问题结束后把结果留在原单，从入口移除该项。

同类问题在多张正式单中反复出现时，再将共通的判断方法写入 `references/data/research/corrections/rules/`，列出来源纠正单，并从适用的单子链接到该条准则。

## 逐件建模与实拍复核

- 所有零件先按 [装配逻辑](references/data/archive/docs/AssemblyLogic.md) 复核。以 `references/data/originals/manuals/原图` 的图文、箭头、分件、预装及留件为第一依据。已有装配演示与工程验收只证明对应模型和路径。发现矛盾先在逻辑文档列证据和反例，更新 [状态表](references/data/engineering/logic/States.csv) 和受影响的分册记录。
- 只还原官方说明书规定的装配和玩法。四路实拍用于观察轮廓、可见配合、遮挡及先后。实拍独有的姿态只作参考。工程试拆、故意错装和诊断用扫掠与原册步骤分别标记。看不清的内部结构允许经过验证的推定，需比较候选、排除反例并标明仍不确定的部分。
- 每次动母件前重新查 [逐件表](references/data/engineering/logic/Parts.csv)、[精修顺序](references/data/engineering/logic/Order.csv)、四册相关页与截图。先写清形状、曲率、分件边界、剖面、受力或定位面、邻件、移动组和每个使用形态，再修改。发现首碰先查预装状态、插入次序、轴心、手扶和让位、独立分件。禁止按碰撞包围盒直接切除材料。证据支持的原有结构可核实保留，不为增加更新数量而改件。
- 每个稳定 ID 分别记录正装、逆拆、换装和适用的成品动作。一份母件的所有实例都要重查。新增可独立拆下的子件时，沿用原编号加英文后缀，更新对应母件、清点与换装、网页、前后映射和验收数量。刷新检查记录后运行 `python -B scripts/logic_review.py --write` 更新逐件和状态表，再不带参数复查。

- 每次优化单个零件，建模前和验收时都要对照[官方说明书](references/data/originals/manuals/README.md)与[实拍视频分析](references/data/archive/docs/VideoMechanisms.md)。通过[查询入口](references/script/README.md)按编号、母件、具体实例和装配步骤查图，查看相关原帧和前后动作。用说明书确认编号、取舍和标准装配关系，用实拍校核轮廓、曲率、分件边界、操作顺序和成品活动方式。
- 在所有使用该母件的形态下，分别检查装入、拆出以及成品状态下的活动和复位。修改支撑件时，也要检查相邻机构运动时扫过的空间。为后续活动机构保留必要的让位空间，同时复核承托面、定位和锁止。未实现的运动可用临时几何估算所需空间，单独标注假设和待测范围。
- 验收记录写明零件 ID、说明书页码或步骤、视频图组及帧号或时间码、模型改动、对照结果、首碰位置或最小净距及待验证项。相关动作按[机构复测表](references/data/observations/video/Retest.csv)记录。实拍看不清的内部结构、轴心和联动关系标为推定，缺少直接画面时注明证据缺口。不要把二维投影角直接当作三维关节限位。
- 每次优化单件时同时执行[零件专项复核](references/data/archive/docs/EngineeringChecks.md)中对应编号的要求。

## Git 提交与生成物管理

- 日常逐件迭代时，Git 只提交源码（含网页源码）、参数配置、文档和必要的验收记录。按路径暂存，提交前检查暂存区。已跟踪的正式工程、离线网页和预览图继续保留，不取消跟踪。
- 正式版本验收通过后，再提交共享母件库 `assets/Parts.blend`、四套 `checkpoints/*.blend` 工程、对应清单、`release/index.html` 和当版 `previews/va.b.c/` 的四张多视图。保留所有历史版本预览。
- `build/` 和 `exports/` 在 Git 中都只跟踪 `.gitkeep`。验收完成并确认所需成果已导出后，清空 `build/` 的生成内容。`exports/` 只保留当前版本的发行成果和校验清单。清理时保留两个目录的 `.gitkeep`。

## 里程碑清理、复验与镜像

每次里程碑验收后按以下顺序执行。任一环节失败，先修复并重新核对，再继续备份。

1. 检查 Git 已跟踪、未跟踪和忽略的文件，逐项核对 `cache/` 下的试验副本、`before_*`、网页测试副本及临时构建。确认有效改动已合并，目录已停止使用。尚未合并的独有试验先另存并验证，记录位置。保护唯一数据、源码、依赖清单与锁文件、全部 Git 历史、正式工程、历史预览和当版发行成果。
2. 在本地清理确认为冗余的试验副本、重复备份、临时文件、可重建依赖及缓存，按上节整理 `build/` 和 `exports/`。不能只用忽略规则或上传过滤替代清理。
3. 用 Blender 重新打开 Armor、Frame、Cockpit、Combined，检查相对链接、共享母件及清单哈希。运行 `scripts/verify.py` 和 `viewer/README.md` 中的正式网页测试，核对交互模型、渲染图集及安装说明。可在仓库外的干净副本运行会写入缓存或报告的测试。核对发行包校验和，清除复验临时文件，再确认正式文件未变。
4. 以清理并复验后的本地项目为准，在 ModelScope 私有项目中做整仓 1:1 镜像，包含 Git 忽略的保留文件。按相对路径、文件大小和 SHA-256 逐项核对，查明缺失、多余和内容差异。平台无法直接表示的 `.git/` 和空目录用同版本的恢复包保存并验证还原。清单和回执存放在仓库外。不得在代码、仓库或日志中保存凭据或临时签名链接。
