# 装配参考

> **GitHub 公开版**　[221 条实拍记录](../../observations/video/Timecodes.md)包含作者、原视频链接、时间码和零基帧号。第三方实拍图片及截图图册仅在本地保存。可直接查询标注、步骤和研究记录。导出含实拍的原图包或重新逐图核验前，需要在清单指定位置备齐哈希一致的图片。

> 本页保留迁移前的资料组织说明。查询和维护请从[资料入口](../../../script/README.md)开始。旧路径和文件指纹见[迁移清单](../migration/README.md)。

**查实拍拍到哪些件**　[确认可见的原图与位置](../legacy/indices/Coverage.md) · [查装配、动作与邻件关联](../legacy/indices/README.md)

**按编号找图**　[逐件索引](../legacy/sources/Index.md) · [原图总表](../legacy/catalog/Originals.md)　　**查历史与依赖**　[分类导航](../legacy/catalog/README.md) · [二手资料修订记录](../legacy/catalog/SecondaryReview.md) · [核查记录](../legacy/catalog/Checks.md)　　**接续修改**　[当前纠正任务](../../research/corrections/Current.md)

## 资料整理与交接规范

| 阶段 | 文件约定 | 如何使用 |
| --- | --- | --- |
| 组织者检索 | `data/archive/legacy/sources/<编号>/Candidates.md` 为候选清单，编号写作 `Armor_01`、`Frame_03`、`Cockpit_02`。同号实例合并找图，实例对应关系见逐件索引。 | 先看清单页、合体取舍页和相关步骤，再按来源核实候选帧。补查范围及未命中项见[检索明细](../legacy/catalog/Routes.csv)。旧图注与关联标签只帮助定位。 |
| 发出一批原图 | 实际选定图片后新建 `data/research/batches/<编号>/B001.md`。同一编号后续依次使用 `B002.md` 等，已发清单原位保留。 | 清单逐项列原图相对路径、页码与区域或来源与帧号、尚缺的画面。补图另列增补或替换项，附完整当批清单。逐件候选页与示例均不占用批次号。 |
| 独立交稿 | 在 `data/research/reports/<编号>/<批次>/` 按参与者代号保存 `P01.md`、`P02.md` 等，`Review.md` 留给交稿后的复核。 | 组织者记录实际参与者、收到的批次、角色和可读范围。每人可补图、判读或复核。新上下文只给中性问题、同批清单与原图。先独立交稿，再读其他答卷、旧报告和工程。 |
| 查证与复用 | 按原图文件名和图中位置，或来源、零基帧号和画面区域引用。旧资料按[分类清单](../legacy/catalog/Files.csv)的原路径查找。 | 外观轮廓、装配关系分别写直接观察、推断和未知。分歧逐项回到原图，复核记录保留反例、依据及待补角度。用户反馈与改后验收沿用纠正单。 |

检索和看图分开记录。“未命中”指该检索途径没有返回候选。“未查”指尚未逐图确认目标。“遮挡”需在实际看图后写明被挡部位和依据。保留未入选的原帧。仅在出现需要处置的旧资料时，登记原相对路径、理由及依赖，交由用户决定。

## 逐件分析，从原图开始

**组织者用[交接说明](../legacy/sources/README.md)选图和准备任务。首次判读者只收到本轮编号、中性问题、当批清单与清单所列原图。** 每次处理一个说明书编号，先记录外观轮廓与装配关系，再打开已有模型和历史结论做对照。

### 资料放在哪里

以下路径相对 `references/`。第一手图像集中在 data/originals/，按件整理时只列文件名或链接。

| 资料 | 位置和用途 |
| --- | --- |
| 第一手图像 | [官方说明书原图](../../originals/manuals/原图/)保留编号、图示、日文与箭头。[实拍时间码](../../observations/video/Timecodes.md)保留拍摄画面。文件名中的 V1–V4 表示来源，后面的数字为从 0 起算的帧号。 |
| 定位索引 | [原图清单](../../originals/manuals/原图清单.csv)可按页找原图。[逐件表](../../engineering/logic/Parts.csv)、[步骤表](../../engineering/logic/States.csv)和[截图索引](../../observations/video/Frames.csv)可提取候选路径。关联标签来自既往整理，可能漏选、错选。 |
| 本轮输入 | 需要留档或跨模型复用时，将实际发出的清单存为 `data/research/batches/<编号>/<批次>.md`。只列原图文件、页码或图中区域、V1–V4 的帧号及缺项。标注层、图注、结论和模型截图留在对照阶段。 |
| 二手分析 | 每位参与者单独交回 `data/research/reports/<编号>/<批次>/<参与者代号>.md`。复核人将争议、依据和本轮决定写入同目录的 `Review.md`。按需建目录，保留各自初稿。 |
| 纠正与工程验收 | [当前纠正任务](../../research/corrections/Current.md)和各单的 `evidence/` 保存用户反馈与改前改后对照。现有 `data/engineering/appearance/`、`data/engineering/logic/`、`data/engineering/assembly/`、`data/engineering/print/` 及视频解读用于复核和实施。工程检查的结论只适用于所测模型。 |

### 如何组织一次独立分析

1. **整理资料。** 从原册编号出发，同号工程实例合并检索，保留原图清单页、相关步骤及合体取舍页。逐路检查 V1–V4，沿邻件、前后帧和相邻步骤补查，主动寻找可能推翻选图依据的画面。分别记录“索引未命中”“已查但遮挡”“尚未查看”。先锁定这一批图片，再开始判读。
2. **分别判读。** 给每个模型一个独立的新对话，发相同批次和中性问题。无法访问仓库的参与者需要收到图片本身，可直接回传 Markdown。读过旧结论或其他答卷的参与者注明“知情复核”，可负责找反例。只有一份判读也可以继续，记录实际参与情况。
3. **交稿后对照。** 复核人先逐项回看原图。说明书确定编号及规定的装配方式，实拍记录可见外形和实际动作。分歧处并列原图位置、不同解释和可区分它们的新视角。多份答卷引用同一张图只算一个来源。
4. **检查当前模型。** 此时再打开历史报告、用户指导和工程。记录模型版本，按相同视角比整体轮廓，按相同装配步骤查邻件、朝向和接合顺序。两项分别写“相符、存在偏差或待核”，附能定位到原图的理由。收到真实纠正反馈时，将复核链接、已排除的做法、反证与重查条件写回对应纠正单。

若旧判断被推翻，按图号、帧号或被引用的结论查找受影响的其他零件。补图时给新批次标明新增或替换的文件，只重查受影响的判断。实际改件和验收按[项目约定](../../../../AGENTS.md)执行。

按说明书编号检索原图，见[现行查询说明](../../../script/README.md)。

## 纠正、工程对照与历史资料

**[当前纠正任务](../../research/corrections/Current.md)** 按本轮优先顺序列出待处理的问题。点进纠正单即可查看最新指导、标注图和下一步的判断标准。

**[装配顺序与设计检查](Assembly.md)** 收录 78 个装配步骤、按步骤整理的干涉件对、装入路径抽样和漏接检查。修改时可从下列分册的步骤号追到 PDF 原图和工程实例。

**[离线实拍查询](../../observations/video/index.html)** 收录 4 段视频、36 组动作和 216 张截图。可按零件编号、装配步骤、视角关键词、开合状态和来源筛选。先查[全舱门展开](../../observations/video/index.html#source=V4)或[装配注意事项](../../observations/video/index.html#source=V3)。脚本调用与 JSON 字段见[查询说明](../../observations/video/Query.md)。

**[装配与联动实拍对照](VideoMechanisms.md)** 与[截图图册（见文字索引）](VideoMechanisms.md)按同一图组编号排列。[截图索引](../../observations/video/Frames.csv)记录来源与关联步骤，[逐帧标注](../../observations/video/Details.csv)另列观察主体、参照件和疑点。颈部的[画面取点](../../observations/video/NeckView.csv)与工程角度分开记录。第 40 页列有 T08–T19 的原始计划。查这些动作的结果与缺口，先看[附录 C 分项进展](../../observations/video/AppendixC.md)，再按版本和工况读[复测表](../../observations/video/Retest.csv)。

**[逐件精修 · Armor_26](MaskSpine.md)**　按外甲和合体两种装配顺序检查面柱与顶架。另按 K08、K11 复核装好头部后的活动空间。

[两分钟演示](Showcase.md) · [颈部俯仰与四杆](NeckPitch.md) · [成品间换装](Mechanisms.md#一套零件换装) · [安装说明与玩法](../../../../release/index.html#install/M01) · [从散件预装](Mechanisms.md#从散件装到开包状态) · [P1 机构和操作要点](Mechanisms.md) · [安装和拆卸动作表](../../engineering/assembly/Actions.csv) · [配合面、锁止与试件](../../engineering/print/Fits.md) · [小样试装](../../engineering/print/Samples.md)

[独立外甲](../../engineering/assembly/Armor.md) · [独立内构](../../engineering/assembly/Frame.md) · [独立驾驶舱](../../engineering/assembly/Cockpit.md) · [三套合体](../../engineering/assembly/Combined.md) · [步骤与分件表](../../engineering/assembly/Steps.csv)

[官方资料目录](../../originals/manuals/README.md) 保存日文原图、A4 分册和图像哈希。文件名中的 00 对应合体，01、02、03 分别对应 Armor、Frame、Cockpit。

| 对照位置 | PDF | 原图 |
| --- | --- | --- |
| 外甲零件 | [第 2 页](../../originals/manuals/01_外甲.pdf#page=2) | [01_img_02](../../originals/manuals/原图/01_外甲/01_img_02.webp) |
| 内构零件 | [第 2 页](../../originals/manuals/02_内构.pdf#page=2) | [02_img_02](../../originals/manuals/原图/02_内构/02_img_02.jpg) |
| 驾驶舱零件 | [第 2 页](../../originals/manuals/03_核心战机驾驶舱.pdf#page=2) | [03_img_02](../../originals/manuals/原图/03_核心战机驾驶舱/03_img_02.jpg) |
| 合体取舍 | [第 2–3 页](../../originals/manuals/04_合体方法.pdf#page=2) | [Armor](../../originals/manuals/原图/04_合体方法/00_img_02.jpg) · [Frame](../../originals/manuals/原图/04_合体方法/00_img_03.jpg) · [Cockpit](../../originals/manuals/原图/04_合体方法/00_img_04.jpg) |
| 合体外观 | [第 39 页](../../originals/manuals/04_合体方法.pdf#page=39) | [00_img_23](../../originals/manuals/原图/04_合体方法/00_img_23.webp) |

## 模型和实物的对应关系

- 外甲 01 拆为两侧头甲、两支活动臂、后箍、后脑承架和后盖，02 拆为两半骨架、顶盖和前额摄像头，06 的反光贴分成左右两片。11 的伸缩杆独立。27 是后横梁，31 是前横梁，34 是蓝色前缘。
- 内构 03 拆为中座、颈部转座、左右摆臂和两支连杆。21 的两个枢轴底脚独立。17 的四根球头杆按前后、左右区分。合体时，支撑盘从底座移到肩部。
- 驾驶舱 02 拆为带驾驶员的座椅、控制台、透明仪表片、左右滑动壁、舱盖和瞄准镜。09 是仪表贴纸，17 为底板和两片独立舱门，22 是左右机首框架。独立版收起瞄准镜，合体版装回瞄准镜并移除舱盖。
- 编号后的字母用于定位实例。螺钉、铭文等固定细节与本体连成同一实体，涂装由面材质保存。参见[母件映射](Solids.md)。零件图中没有独立编号的包装和纸质插页不列入装配。

[零件图版](Parts_Index.png) 中的金色编号表示合体不用的零件。为方便辨认，每个缩略图单独缩放。

[打印与装配检查](../../engineering/print/README.md)收录开放边、零件干涉和装拆路径抽样。下载后可打开[离线交互报告](../../engineering/print/index.html)，按编号筛选。
