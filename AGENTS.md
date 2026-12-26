# RX-78-2 Blender 工程约定

- 先阅读 README.md 和 references/README.md。以 Official_Manual 中的清单及装配图为编号和装配依据，保留原图。
- 建模、工程与预览文件使用英文名称。外甲为 Armor，内构为 Frame，核心战机驾驶舱为 Cockpit，合体为 Combined。
- 遵循[版本号约定](CONTRIBUTING.md#版本号约定)。初始版本为 `0.1.0`。`a.b.c` 依次表示大版本里程碑、功能变化、模型变化。标签、预览目录和网页统一使用 `va.b.c`，如 `v0.1.0`。
- checkpoints 和 manifests 中的四套装配只使用装配名，不加阶段号或版本前缀。共享母件清单为 manifests/Parts.json，验收记录为 manifests/assets.json。每次发布用 scripts/preview.py 在新的 previews/va.b.c/ 目录生成四张多视图，避免覆盖历史预览。零件总览为 references/Parts_Index.png。
- 每个 Release 应包含对应的独立交互网页 release/index.html。生成四张多视图后按 viewer/README.md 构建、验证并测试网页，与同一版本的工程和清单一起归档。历史网页保留在对应的 Git 标签和 Release 中。按[网页与发行版](CONTRIBUTING.md#网页与发行版)分别核对本地快照、GitHub 附件和 Pages 部署，发布后更新核对日期和链接。
- 交互网页默认中文，在页眉提供中文和 English 切换按钮。新增界面文字同步维护两种语言。
- 以说明书编号分别建模。每个独立实例保留独立网格对象和稳定的 part_id，同号件用后缀区分。更新模型时同步维护装配位置属性、分册清单和预览。
- 坐标系采用 Z 向上、负 Y 向前。说明书没有零件实测尺寸，几何与清单沿用相对单位。区分图中可见结构与推定结构。
- 四种装配共用 configs/dimensions.json 的固定比例基准，详见 references/Dimensions.md。不要根据各装配的外包尺寸分别缩放。工艺间隙、补偿和公差使用 configs/manufacturing.json 的毫米参数。null 表示未标定，不能当作零。同一实例在不同装配中通过 geometry_id 链接 assets/Parts.blend 中同一份网格。只用刚体位姿换装，实际独立的活动部位分开建模，详见[母件与几何验收](references/Solids.md)。
- 修改共享零件时检查独立装配与合体装配。独立场景保持本套形态。用 scripts/verify.py 检查编号、母件哈希、装配复位、闭合实体、间隙和指定接口。按[打印复核说明](references/print/README.md#重跑)核对步骤分组和运动路径。
- P1 接口尺寸集中维护在 configs/mechanisms.json。对照[机构与拆装](references/Mechanisms.md)同时更新配合面、运动路径、安装与拆卸提示、剖面和两种语言的网页。变更运动或母件后，刷新区间、止挡、支撑、整组拔出和逐动作回放记录，核对安装、拆卸与玩法。从散件进入说明书预装状态时，用 scripts/prepare_kit.py 核对起止位姿、移动路径及换位空间，保留原册步骤编号。换装路线由 scripts/changeover.py 核对。拆卸与换装的双语提示共用 configs/guide_notes.json。切勿将草稿检查结果用于发布。
- 打印修复按[零件索引](references/print/Tasks.md)查找 Issue，记录配合双方的 ID、装配步骤和目标。按[打印构建流程](references/print/Build.md)运行 scripts/print_build.py，在 build/print/ 比较修复前后报告。试件和临时报告不入库。
- 单件几何、切片、试打、接口试装和重复拆装分别验收。按[试验模板](references/print/Trial.md)记录样本、工艺、实测值、失效与复测结果。没有实测依据的阶段标为未测。网页展开、展示模型验收和试件导出均不能证明可制造或可拆装。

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
