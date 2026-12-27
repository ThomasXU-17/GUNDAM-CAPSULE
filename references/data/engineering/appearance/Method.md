# 外观精修的复查方法

[验收记录](Pass.csv)的 sequence 是实际推进次序。order 保留原计划编号。右、左炮座薄框原编号为 124 和 125，随头架在第三批末尾验收，然后进入原计划第 24 件。批内先完成上一件才接着处理下一件。第一次遇到共用母件时，连另一侧、前后同形实例一起检查，轮到它们时还会重查。checked_together 记录当次实际验过的形态和编号。

## 依据怎么读

1. 由[逐件表](../logic/Parts.csv)取编号、页码、所在模式、移动组和邻件。先按[装配逻辑](../../archive/docs/AssemblyLogic.md)核对预装、退让、跨套移交和说明书留件。画幅比例、透视、视频中手持的角度都不能直接当作实物尺寸。
2. 再看[面部与头盔](Head.md)、[内构](Frame.md)、[底座和黄甲](Body.md)、[驾驶舱](Cockpit.md)的图像对照。Pass.csv 的每一行都列出具体帧、时间、K 组。ID 表示[截图索引](../../observations/video/Frames.csv)将该件列为相关件，context 表示对照邻件、对侧或另一个装配状态。两种标签都不保证零件全貌在画面中。V4 等画面有时只能说明遮挡或先后。实际看不见的孔深、圆角与暗部配色仍属推定。
3. 观察局部截面与前后动作，列出保留面，再在[外观配置](../../../../configs/appearance.json)中填写 feature、preserve、frames、ops。修正先在缓存母件上执行。数字检查失败，就停在本件，查真实相接面、原曲面和图示顺序。旧几何有依据时保留。再次改动已通过的母件时，从该处逐件重验后续队列。

## 生成方式

[外观脚本](../../../../scripts/appearance.py)在[原有配合加工](../../../../scripts/solid_build.py)结束后读取每份母件的毛坯与已定位实体。所有操作在同一母件基准下执行，精修时沿用该次毛坯的定位原点。新绘毛坯若因浮点舍入和旧版不同，必须另核对原点与两份网格各自的指纹。不会把本轮变化传播成另一个邻件的自动切口，也不按不同场景重画工作面。参数仍按设计单位 BU 设置，使用[统一比例](../../../../configs/dimensions.json)和[工艺参数](../../../../configs/manufacturing.json)。本轮只验数字模型。

- roll 按截面两条直线求相切弧，并指定作用轴和作用范围。可选的斜推系数让角点随板厚偏移，例如两颊。turn 沿轴心旋转真实截面，适用于炮口、套筒、轮圈和铰接盘。
- scribe 从原表面逐点取法向，沿曲面扫出圆底压线。panel、slot、frame、dial、facet、port、outline 在局部切面上刻出圆角台阶、窄缝、止口和异形小面。切深沿局部法向量取。中心射线只用作防错，不能替代全局壁厚分析。
- restore 只给保留下来的母坯表面找回原材质。匹配使用面心到原始三角形的最近距离，阈值为 0.00002 BU。新加工面保持原有默认材质，另列 shade 的区域才重新着色。具体见两侧内套、座舱和颈部。
- line 用平行移动的圆截面沿空间曲线扫掠，生成的新管段必须与原件实接且有外露面。vane 修平金片凸筋，保留轴台和圆形标记。sight 以 C02_F 的两柱座为界重做眼前侧臂，单独核对后座形状和用料。crown 在 C18 盖线上加工后对表面细分，再让盖面与止口共同起拱。
- extra_palette 只在旧色表尾部追加材料。旧网格按原色槽计算指纹，新网格连同追加色计算。
- polish 是对临界薄三角形的数值整理。它不是新增的装饰特征。锁止、支撑、活动销及螺帽周围需要同时复查轮廓和接触关系。Armor_19、Armor_20 初试时模型闭合但外缘残留尖片，按实际斜度重新取截面后才通过目视。Cockpit_22_L 和 Cockpit_12 在第一次复开后的单精度世界坐标中出现自交，重新整理三角面、重验适用形态并核对 Blender 的 BVH 结果。

## 数据的边界

- preview_actions 是逐件阶段可见该件的动作数，包含预装，也可能是其他零件移动。这些计数不能按实例简单相加当作独立动作总数。对每段按 0、¼、½、¾、1 取样，正逆相同刚体轨迹共享几何位置，按说明处理弹片释放与临时固定。不改变相对位置的重复姿态可以复用结果。
- preview_approaches 只统计经包围盒筛选后需要查近距的样本对。preview_near_gap_BU 为该阶段在 0.002 BU 邻域内的近距样本下限读数，查询上限为 0.00202 BU。outside proximity 表示该阶段没有进入邻域的样本对。该列不能取代整段连续行程验证。
- 所有母件完成后完整重建 Blender、复开四套装配。用 [Delta.csv](../logic/Delta.csv) 核对两次复开库的双向实体差集和表面采样。final_nearest_mm 为成品实际最近邻，paths 包含动件或固定件参加的路线数，final_moving_poses 仅统计该件作为动件参加的说明书演示姿态。分解和换装以[状态表](../logic/States.csv)和[移交表](../assembly/Changeover.csv)为准。flex_cases 和 flex_intervals 分别给出整套复测时该件的弹性变形次数与细分区间数。不同顺序、止挡、保持及完整成品扩展动作另测。
- 模型净距不代表打印公差。名义间隙、握持力、轴孔耐用性、长期保持及工艺补偿需要后续独立的实测。无实测的参数保留未标定状态。

## 前梁复查

Armor_31 的圆角在前缘，两个开槽弹销的长直段位于后方。第一次圆角加工合并了弹销上的共面三角形，静态几何与装入样本都能通过，但左右各自压缩和双销同时推入的连续形变检查在约 34% 压缩量处不能证明表面分离。保留每条分段边后，再将原材质映射回新面。未改变弹销的根部、直径和行程，也没有降低判定阈值。逐件复验现会按实际单精度位姿复查每个弹片的完整变形区间。

## 复现

正式工程走主构建路径。按[工程 README](../../../../README.md)和[复测命令](../print/README.md)运行。重建母件时，已纳入 `configs/appearance.json` 和 `scripts/appearance.py` 的源码指纹。不依赖逐件试验缓存来生成最终实体。

逐件重放还需要第一轮已验收库和扫描。为保持差异表口径一致，`blanks`、`stock` 固定取 v0.3.2 使用的旧草图与未精修实体。在独立的 v0.3.2 工作副本里，从 Blender 调用 `part_blanks.collect` 生成 `cache/appearance/blanks`，再执行第一条命令。将这两个缓存目录原样带入新工作副本。以下命令以仓库根为工作目录，示例的快照路径指向本机第一轮复开结果，其他机器可改成同内容的快照路径。历史缓存和网页在新一轮开始时分开存放。

```powershell
python -B scripts/solid_build.py cache/appearance/blanks cache/appearance/stock --stock-only
```

从 v0.3.3 开始，在当前工作副本用 Blender 另生成 `forms`。F03 中座采用四道肋的新草图。旧形定位工装仅用于在邻件上重现已验过的配合面，不装入场景。v0.3.5 沿用同一方式处理两只前缸和四条领轨，v0.3.6 用于后框、两只进气口和起落架。颈部扫掠在新版零件自身加工，邻件刀具保留原形。只有配置中指定 `drawing_sha256` 的母件使用新草图，各自核验加工前指纹。`accepted` 和 `progress.json` 只用作本次试验的中间结果，完整重放应从空进度开始。

```powershell
blender -b --factory-startup --python-exit-code 1 --python-expr "import sys,pathlib; sys.path.insert(0,str(pathlib.Path('scripts').resolve())); import part_blanks; part_blanks.collect(pathlib.Path('cache/appearance/forms').resolve())"
python -B scripts/solid_build.py cache/appearance/forms cache/appearance/revised --stock-only
python -B scripts/appearance_review.py --reference ../Backups/Appearance-f07ac7c --through 125
```

逐件重放后，先重建工程，复开 Blender 并完成装拆复测，再将重放指纹与最终库核对。每步都要求上一条命令成功。

```powershell
python -B scripts/appearance_review.py --reference ../Backups/Appearance-f07ac7c --repeat
python -B scripts/appearance_review.py --library
python -B scripts/logic_delta.py --old ../Backups/Appearance-f07ac7c --new . --write
python -B scripts/logic_review.py --write
python -B scripts/appearance_review.py --write
python -B scripts/logic_review.py
python -B scripts/appearance_review.py --check
python -B scripts/appearance_browser.py
python -B scripts/logic_browser.py
python -B scripts/logic_browser.py --check
```

若只检查已有归档的顺序、哈希、图证和装配表，可用 `python -B -m unittest discover -s scripts -p 'test_appearance.py'`。逐件复核页的 PDF 和帧图由相对路径读取。离线三维对照页自带两版三角网格。安装演示页由[网页构建脚本](../../../../viewer/README.md)单独生成。

`Pass.csv` 与 `Delta.csv` 始终对照第一轮。`Iterations.csv` 按版本逐件比较相邻两次复开后的网格指纹，`Checks.csv` 按形态列出当次全量回归计数、静态最近配对与工程指纹。记录的静态净距不能代替整条路径的最小间距。复核网页可用 `--output ../Reviews/v0.3.3/Review.html` 和 `--output ../Reviews/v0.3.3/Compare.html` 指定同一版本目录。生成和 `--check` 使用同一输出路径，按需要替换版本号。

## v0.3.2 快照复验

保存四个工程前清空 Blender 文件浏览器中的本机目录，并覆盖链接库路径缓冲中上次绝对路径的残值。重开后 238 份网格扫描文件的 SHA-256 与清理前逐份一致。重新检查坐标、四份装配清单、静态支撑与平衡、颈部俯仰与锁止、装配说明和逐镜回放。两次完整回放的 364 行检查数据逐列一致，仅整册输入哈希随清单和支撑表更新。无需在工程中写入本机依赖路径。

v0.3.2 的 Blender 复核覆盖 741 个世界变换、1,436,019 个求值顶点。181 个活动剖面核查了 902 个截盖。几何节点与对照坐标的最大误差约 6.14 × 10⁻⁸ BU。82 项脚本测试通过。原册与实拍各自的映射用 `python -B scripts/video_query.py --check` 检查。完整看图复验使用项目本地的截图和图册。
