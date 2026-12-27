# 资料核查记录

**全库实拍核验**　[221 张实拍的可见性与缺口](../indices/Coverage.md)及[关联查询](../indices/README.md)单独维护。下方候选索引与 B001 批次保留原盘点时的范围和判读状态。

**后续逐件验证**　[Armor_26 · B001](../../../research/reports/Armor_26/B001/Review.md) 已完成首组 38 张逐图判读。[检索明细](Routes.csv)已按来源回填首组可见范围。下文数量保留首次全目录盘点口径。

[逐件索引](../sources/Index.md) · [原图总表](Originals.md) · [分类清单](Files.csv) · [检索明细](Routes.csv) · [旧资料核查结果](#legacy)

本次盘点以本地工作副本为准，工程基线为 `500a895`，包含盘点开始时已有的未提交资料。原目录中的 320 项均按原路径登记。两份入口增补了规范和导航，首次增补前的指纹保存在分类清单。候选清单供组织者选图，实际批次在发图时另建。

## 第一手图像

| 核查对象 | 结果 |
| --- | --- |
| [官方原图清单](../../../originals/manuals/原图清单.csv) | 四册 6、5、10、23 张，共 44 张，覆盖 77 页。原路径、字节数、像素尺寸、SHA-256 和解码检查均通过。 |
| [步骤与原图](../../../engineering/logic/States.csv) | 78 步均能按分册页码追到对应原图。同页有多张原图时都列出。41 张进入逐件首组。[外甲首页](../../../originals/manuals/原图/01_外甲/01_img_01.jpg)、[内构首页](../../../originals/manuals/原图/02_内构/02_img_01.jpg)和[合体首页](../../../originals/manuals/原图/04_合体方法/00_img_01.jpg)保留在原图总表。 |
| [实拍时间码](../../../observations/video/Timecodes.md) | V1、V2、V3、V4 各 68、28、36、84 张。全部 216 张能解码，文件名与来源、零基帧号吻合，内容与本地 Git 基线一致。两份截图索引的路径集合与目录相符。 |

按三册清单下部的数字查件。合体取舍图省略了单件编号，须与原册同位置对照。下表的图位数把原图上同号重复出现的位置分别计入，工程实例数来自[逐件表](../../../engineering/logic/Parts.csv)。

| 原册清单 | 编号数 | 带号图位 | 工程实例 | 合体取舍原图与对照位置 |
| --- | ---: | ---: | ---: | --- |
| [外甲](../../../originals/manuals/原图/01_外甲/01_img_02.webp) | 34 | 36 | 47 | [合体第 2 页](../../../originals/manuals/原图/04_合体方法/00_img_02.jpg)下部红框，对照 22。 |
| [内构](../../../originals/manuals/原图/02_内构/02_img_02.jpg) | 21 | 28 | 37 | [合体第 2 页](../../../originals/manuals/原图/04_合体方法/00_img_03.jpg)左侧红框，对照 02。 |
| [驾驶舱](../../../originals/manuals/原图/03_核心战机驾驶舱/03_img_02.jpg) | 30 | 32 | 41 | [合体第 3 页](../../../originals/manuals/原图/04_合体方法/00_img_04.jpg)红框对照 10、15、16、18、20、21、23 和两枚 24。左侧 02 的旁注单指舱盖。 |
| 合计 | 85 | 96 | 125 | 合体取舍以原图红框和日文旁注为准。 |

<a id="method"></a>

## 如何复查候选范围

按编号合并同号实例，从 [Parts.csv](../../../engineering/logic/Parts.csv) 提取相关步骤，再与 [States.csv](../../../engineering/logic/States.csv) 中的引入、留出字段及[步骤表](../../../engineering/assembly/Steps.csv)、[动作表](../../../engineering/assembly/Actions.csv)交叉检查。各编号的首组包含所属分册的清单、合体取舍图和相关步骤原图。折叠区另列同册前后各一步新增的原图。

[检索明细](Routes.csv)按编号和来源分成 340 行。各途径的新增帧从左到右去重，后续补查也覆盖已有命中的组合。以下按**首次获得候选**的途径统计，每组只计一次。

| 检索次序 | V1 | V2 | V3 | V4 | 合计 | 查找方法 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| 零件 | 57 | 53 | 32 | 46 | 188 | 同号实例与[截图索引](../../../observations/video/Frames.csv)的 related_part_ids 取交集。 |
| 步骤 | 24 | 24 | 22 | 22 | 92 | 比对 related_steps。该路零件未命中时，步骤候选进入首组。 |
| 邻件 | 4 | 3 | 18 | 6 | 31 | 从 neighbors 取相邻实例，排除目标编号自身。 |
| 相邻步骤 | 0 | 5 | 8 | 5 | 18 | 同册每个相关步骤前、后各一步。 |
| 邻件步骤 | 0 | 0 | 0 | 3 | 3 | 用相邻实例的步骤再查，涉及驾驶舱 18、20、21。 |
| 人工补图 | 0 | 0 | 2 | 2 | 4 | 从底座入镜的画面补查，具体位置见下方。 |
| 未命中 | 0 | 0 | 3 | 1 | 4 | 保留该路全部原帧，缺项见下方。 |

再按同一来源的帧号排序，对以上命中帧各取前、后最近的已存截图，去重后列入“前后帧补查”。只向外取一层。相邻截图的拍摄时间可能相距很远，复核动作时需先检查镜头是否连续。

20 个编号在四路中都缺少直接零件标签，靠步骤找到首批候选。外甲为 06、22、23、30、32、33，内构为 02，驾驶舱为 03、04、10、11、12、13、15、16、18、20、21、29、30。另有 17 步缺少视频步骤标签，分别为 A13–A17、F02、F07、F09–F11、C03–C05、C07–C09、M12。说明书仍可按步骤检索。

## 人工补查与剩余缺口

本次看过四路截图的缩略总览，并对照底座相关大图补充选图线索。逐件是否可见仍需在对应批次核实。检索表的“未查”指尚未完成逐件判读，“未命中”指未找到该组合的候选。记录“遮挡”时，需给出可复查的画面位置和被挡范围。

- [驾驶舱 13](../sources/Cockpit_13/Candidates.md)与[驾驶舱 19](../sources/Cockpit_19/Candidates.md)在 V3、V4 各补到一组底座线索。[原册第 13 页](../../../originals/manuals/原图/03_核心战机驾驶舱/03_img_09.jpg)与[合体第 7 页](../../../originals/manuals/原图/04_合体方法/00_img_07.jpg)可定位底座区域。V3 看[05490 左侧小图下缘](../../../observations/video/Timecodes.md#v3_05490)和[08280 左半图底边](../../../observations/video/Timecodes.md#v3_08280)。V4 看[00029](../../../observations/video/Timecodes.md#v4_00029)、[00060](../../../observations/video/Timecodes.md#v4_00060)、[00077](../../../observations/video/Timecodes.md#v4_00077)、[00115](../../../observations/video/Timecodes.md#v4_00115)、[00178](../../../observations/video/Timecodes.md#v4_00178)下缘。上述线索也已列入同一底座的 [01](../sources/Cockpit_01/Candidates.md) 补查区。字幕遮住部分底缘，单件边界待核。
- [驾驶舱 20](../sources/Cockpit_20/Candidates.md)、[驾驶舱 21](../sources/Cockpit_21/Candidates.md)缺 V3 候选。优先补独立机体侧面件装入前后的近景，对照[第 9–10 页](../../../originals/manuals/原图/03_核心战机驾驶舱/03_img_07.jpg)和[第 10–12 页](../../../originals/manuals/原图/03_核心战机驾驶舱/03_img_08.webp)。V4 目前只有邻件步骤和前后帧线索。
- [驾驶舱 24](../sources/Cockpit_24/Candidates.md)缺 V3、V4 候选。需能看清[第 14 页上部](../../../originals/manuals/原图/03_核心战机驾驶舱/03_img_10.webp)两处 24 的独立起落架画面。合体取舍页另有红框，现有合体底座画面不足以核实这两件。

<a id="legacy"></a>

## 旧资料核查结果

下表保留首轮疑点、依赖和最终处置。颈部试拔、打印用量及查询字段的修订另见[八项执行记录](SecondaryReview.md)。

第一列路径相对 `references/`。

| 旧材料 | 初查发现 | 依赖及处置结果 |
| --- | --- | --- |
| [logic/Parts.csv](../../../engineering/logic/Parts.csv) | 单查 Cockpit_02_B、G 的 pages 会漏掉 C01，单查 C、D 会漏掉 M07。按编号合并已经覆盖两步。 | 对照 [logic/States.csv](../../../engineering/logic/States.csv) 的 introduced、[生成脚本](../../../../../scripts/logic_review.py)及[逐件清单](../sources/Cockpit_02/Candidates.md)。已按原字段含义保留。查随组引入时合读状态表。 |
| [assembly/Armor.md](../../../engineering/assembly/Armor.md) | 早期排查表中 crown、face、Brow_Bridge 链到 128、388、405 行，本次工作副本对应 132、402、480 行。 | 依赖 [armor_head.py](../../../../../scripts/armor_head.py) 和 [armor_body.py](../../../../../scripts/armor_body.py) 的历史版本。已将早期源码、工程和排查依据固定到 `c1ef9db`。 |
| [assembly/Frame.md](../../../engineering/assembly/Frame.md) | 早期 F01 两处源码链接指向 909、944 行，当前落在 barrel_blank 和 actuator_carrier 内。F03–F05、F12 的旧行号也需对版本。 | 依赖 [frame.py](../../../../../scripts/frame.py)、[geometry.py](../../../../../scripts/geometry.py) 和 [Paths.csv](../../../engineering/assembly/Paths.csv)。已用 `c1ef9db` 固定旧行号、函数和检测样本。 |
| [VideoMechanisms.md](../../docs/VideoMechanisms.md) | 正文采用早期 123 实例口径，文末 T08–T19 说明记录当时进度。 | [video_index.py](../../../../../scripts/video_index.py) 和 [video_query.py](../../../../../scripts/video_query.py) 读取图组说明。K01–K36 的独立查询结果已带工程记录的版本线索。 |
| [VideoMechanisms.pdf（见文字索引）](../../docs/VideoMechanisms.md) | 第 40 页附录 C 的任务状态早于分项复测记录。 | [图组正文](../../docs/VideoMechanisms.md)和[离线查询页](../../../observations/video/index.html)引用固定页码。原版原位保留，现从[附录 C 分项进展](../../../observations/video/AppendixC.md)查已测与待测条件。 |
| [video/Retest.csv](../../../observations/video/Retest.csv) | T08–T19 总项与后续分项并存。例如 T08 总项待测，M32 路径已有 v0.3.2 的数字结果。 | 两个视频查询脚本按图组载入该表。按 test、model_revision 和工况合读。分项表原位保留，附录 C 按测试号列版本和原表行号。 |
