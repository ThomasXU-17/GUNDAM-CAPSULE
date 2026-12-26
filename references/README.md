# 装配参考

**[装配顺序与设计检查](Assembly.md)** 收录 78 个装配步骤、按步骤整理的干涉件对、装入路径抽样和漏接检查。修改时可从下列分册的步骤号追到 PDF 原图和工程实例。

**[实拍时间码查询](video/index.html)** 提供 4 段原视频的链接、36 组动作和 216 个时间点。可按零件编号、装配步骤、视角关键词、开合状态和来源筛选。先查[全舱门展开](video/index.html#source=V4)或[装配注意事项](video/index.html#source=V3)。脚本调用与 JSON 字段见[查询说明](video/Query.md)。

**[装配与联动实拍对照](VideoMechanisms.md)** 按图组列出装配观察、现有模型和复测建议。[时间码索引](video/Frames.csv)记录来源与关联步骤，[逐帧标注](video/Details.csv)另列观察主体、参照件和疑点。颈部的[画面取点](video/NeckView.csv)与工程角度分开记录。数字检验和待测项见[复测表](video/Retest.csv)。

> 公开版提供题注、署名、原视频链接与时间码，未附实拍截图或截图图册。查询可离线使用，观看原视频需要联网。若播放器未自动定位，请按标注时间手动跳转。
>
> 完整复核须在本地备齐全部截图，路径与 Frames.csv 的 file 列一致。仅有公开版时，`video_query.py --check`、`logic_review.py`、`test_appearance.py` 及依赖原帧的网页生成和逐件复核脚本不能完成全套检查。

**[逐件精修 · Armor_26](MaskSpine.md)**　按外甲和合体两种装配顺序检查面柱与顶架。另按 K08、K11 复核装好头部后的活动空间。

[两分钟演示](Showcase.md) · [颈部俯仰与四杆](NeckPitch.md) · [成品间换装](Mechanisms.md#一套零件换装) · [安装说明与玩法](../release/index.html#install/M01) · [从散件预装](Mechanisms.md#从散件装到开包状态) · [P1 机构和操作要点](Mechanisms.md) · [安装和拆卸动作表](assembly/Actions.csv) · [配合面、锁止与试件](print/Fits.md) · [小样试装](print/Samples.md)

[独立外甲](assembly/Armor.md) · [独立内构](assembly/Frame.md) · [独立驾驶舱](assembly/Cockpit.md) · [三套合体](assembly/Combined.md) · [步骤与分件表](assembly/Steps.csv)

[官方资料目录](../Official_Manual/README.md) 保存日文原图、A4 分册和图像哈希。文件名中的 00 对应合体，01、02、03 分别对应 Armor、Frame、Cockpit。

| 对照位置 | PDF | 原图 |
| --- | --- | --- |
| 外甲零件 | [第 2 页](../Official_Manual/01_外甲.pdf#page=2) | [01_img_02](../Official_Manual/原图/01_外甲/01_img_02.webp) |
| 内构零件 | [第 2 页](../Official_Manual/02_内构.pdf#page=2) | [02_img_02](../Official_Manual/原图/02_内构/02_img_02.jpg) |
| 驾驶舱零件 | [第 2 页](../Official_Manual/03_核心战机驾驶舱.pdf#page=2) | [03_img_02](../Official_Manual/原图/03_核心战机驾驶舱/03_img_02.jpg) |
| 合体取舍 | [第 2–3 页](../Official_Manual/04_合体方法.pdf#page=2) | [Armor](../Official_Manual/原图/04_合体方法/00_img_02.jpg) · [Frame](../Official_Manual/原图/04_合体方法/00_img_03.jpg) · [Cockpit](../Official_Manual/原图/04_合体方法/00_img_04.jpg) |
| 合体外观 | [第 39 页](../Official_Manual/04_合体方法.pdf#page=39) | [00_img_23](../Official_Manual/原图/04_合体方法/00_img_23.webp) |

## 模型和实物的对应关系

- 外甲 01 拆为两侧头甲、两支活动臂、后箍、后脑承架和后盖，02 拆为两半骨架、顶盖和前额摄像头，06 的反光贴分成左右两片。11 的伸缩杆独立。27 是后横梁，31 是前横梁，34 是蓝色前缘。
- 内构 03 拆为中座、颈部转座、左右摆臂和两支连杆。21 的两个枢轴底脚独立。17 的四根球头杆按前后、左右区分。合体时，支撑盘从底座移到肩部。
- 驾驶舱 02 拆为带驾驶员的座椅、控制台、透明仪表片、左右滑动壁、舱盖和瞄准镜。09 是仪表贴纸，17 为底板和两片独立舱门，22 是左右机首框架。独立版收起瞄准镜，合体版装回瞄准镜并移除舱盖。
- 编号后的字母用于定位实例。螺钉、铭文等固定细节与本体连成同一实体，涂装由面材质保存。参见[母件映射](Solids.md)。零件图中没有独立编号的包装和纸质插页不列入装配。

[零件图版](Parts_Index.png) 中的金色编号表示合体不用的零件。为方便辨认，每个缩略图单独缩放。

[打印与装配检查](print/README.md)收录开放边、零件干涉和装拆路径抽样。下载后可打开[离线交互报告](print/index.html)，按编号筛选。
