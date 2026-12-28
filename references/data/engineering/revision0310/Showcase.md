# v0.3.10 装配导览

[整机全开](../../../../release/index.html#play/display/11)　·　[合体头甲开合](../../../../release/index.html#play/helmet)　·　[独立外甲开合](../../../../release/index.html#play/shells)　·　[零件总图](../../archive/docs/Parts_Index.png)　·　[English](#english)

## 保留头角和炮罩，展开合体头甲

打开离线网页，选「玩法演示」里的「合体头甲完整开合」。直接看[全开姿态](../../../../release/index.html#play/helmet/10)后点播放可收回。拖动行程看每个零件怎样转动，或在安装说明末页 M36 第 7 至 24 镜逐步查看。原册装配到第 36 步结束。以下是成品模型的试动，角度和行程按网格检验，照片不能确定实物限位。

![合体头甲按同一视角记录的八个姿态](Playback.png)

| 操作 | 打开 | 收回 |
| --- | --- | --- |
| [顶盖](../../../../release/index.html#install/M36/7)与白色额窗 | 扶住后轴，掀起顶盖至 90°。额窗保持在横销上，向前倾 48°。 | 先回正额窗，最后合顶盖。直立时顶盖的槽口对着扁轴，勿向上拔。 |
| [传感器](../../../../release/index.html#install/M36/9) | 沿两条导槽提起 0.60 BU，到止肩就停。高位需手扶。 | 检查后镜落回槽底。传感器顶着顶盖时不能继续压盖。 |
| [侧甲与颊板](../../../../release/index.html#install/M36/11) | 翻下后盖，托着两块侧甲随臂摆出 68°。保持眼罩在位，再分别沿立轴展开双颊至 90°。 | 先合颊板，再收同侧外甲。前唇落在额架外侧后合上后盖。 |
| [下巴](../../../../release/index.html#install/M36/15) | 开到 90°。也可从闭合态单独下翻，面柱保持在原位。 | 扶住红叉，绕横销向上合拢。 |

**要让出多少角度？** 先把同侧侧甲摆开至少 16°，再把颊板转到 90°。传感器要升满 0.60 BU，先把顶盖打开至少 16°。这两处 16° 均从闭合位置量起，是经过连续运动检查的操作条件。

颊板全开时，侧甲向内收至约 15.20° 就会撞到它。传感器处于高位时，顶盖合至约 15.57° 会受阻。两者都是相对闭合位的剩余角度。用[同截面前后对比](Stops.svg)查看上一版六处干涉，再查[独立角度组合](Sequence.csv)和[运动区间](../assembly/Travel.csv)。

### 只打开一部分

查[半开行程表](Openings.svg)时，先选侧甲或顶盖所在的角度区间。绿色数值在整段都已验证。橙色为保持在区间起点时测到的受阻位置。侧甲开到 8° 至 10°，同侧颊板从零开到 26° 都可通过。顶盖开到 8° 至 10°，传感器可升到 0.40 BU。要试全开，仍按上表分步操作。详见[分段测量](Openings.csv)。

## 胸门、滑舱和头甲一起展开

在[整机展开演示](../../../../release/index.html#play/display)中，先翻开胸门并拉出座舱，再展开头甲。可[停在第 10 段终点](../../../../release/index.html#play/display/11)。前额天线、两边炮罩和眼罩都在原位，传感器留在槽底。额架和两侧甲用不同方向观察，可自行拖动视角。颈座保持在中间位置。复位时先收头甲和座舱，最后关门。

![胸门和头部展开前后的正、斜、侧、背视图](Installed.png)

[整机复测](Installed.json)按 200 mm 名义高度计算，胸门、头甲和座舱展开后约宽 151.79、深 184.69、高 228.81 mm。传感器压下时，114 件均有向下承托路径。提到高位后，传感器要靠手扶或摩擦，模型没有高位锁扣。两种姿态均未测实际保持力。对照[面部各层](Layers.png)可比较 24° 和 90° 试位，隐藏零件只为观察。

实拍还可见白色炮罩单独抬起。当前[两种试转轴](Cowls.json)均受阻。不要把拆装用的横向退出视为翻起动作。

## 其他装配

- [独立外甲](../../../../release/index.html#play/shells)从 A17 第 2 镜开始，省去传感器。[查看独立外甲全开](../../../../release/index.html#play/shells/9)。检查[内构导槽](../../../../release/index.html#play/sensor)以及[合盖前的传感器](../../../../release/index.html#play/optics)时，两处试提行程均为 0.60 BU。
- [预装驾驶员](../../../../release/index.html#prep/C01/1)时先把瞄准镜放在前方。装好座椅、驾驶员和控制台后再[移回瞄准镜](../../../../release/index.html#prep/C01/8)。[预装剖面](Pilot.svg)下排显示过早装回时的干涉。独立驾驶舱可在开盖后[前倾并取出驾驶员](../../../../release/index.html#play/pilot)。
- [翻开胸门](../../../../release/index.html#play/hatch)至 90°，向前拉出座舱。复位后再关门。[颈部俯仰](../../../../release/index.html#pitch/Combined/struts)范围为 −6° 至 +6°，拆头前回零。

完整解压后打开 [Combined.blend](../../../../checkpoints/Combined.blend)。四套工程通过相对路径使用同一份 [Parts.blend](../../../../assets/Parts.blend)。在[动作表](../assembly/Actions.csv)按工位查提示，在[使用表](Usage.csv)按编号查本轮 57 个零件在各形态的 112 处使用记录。名义高度 200 mm，1 BU 约 20.62924 mm。切片、试打、保持力和实物循环寿命未测。

## 两版零件对照 · Part comparisons

左图为 v0.3.9，右图为 v0.3.10。C06 的末行是两版均未采用的试转。表中状态按本轮[九条回执](Receipts.csv)汇总。

| 部位 · v0.3.9 → v0.3.10 | 结论 | Result |
| --- | --- | --- |
| [19/20 颊板](A19.png) | 上肩达眼罩下唇，两侧均可开 90°。 | Both cheeks open to 90° after the shells. |
| [01 侧甲](A01.png) | 风道与压板已改，内衬穿孔待证。 | New vents and recesses. Through slots remain unconfirmed. |
| [13 传感器](F13.png) | 升程统一，镜头偏心待证。 | Both slides reach 0.60 BU. Lens offset unconfirmed. |
| [09 内天线座](F09.png) | 四孔、肩宽和插翼已核。 | Hub and wing fits checked. |
| [26 面柱](A26.png) | 缩短方案挡住内脸，保留原轴。 | The proposed raised pin obstructs face insertion. |
| [11 活动柱](A11.png) | 改圆销端，先解除上端约束再折转。 | Round ends. Unload the top before folding. |
| [24/25 支臂](A24.png) | 上下座已改，07 与 23 等轴位待证。 | Reshaped seats. Extra pin assignments unconfirmed. |
| [06 颈侧护甲](C06.png) | 试转碰颈座，保留原位。 | A quarter turn interferes with the neck seat. |
| [15 进气口](C15.png) | 四片折叶已改。正侧仍被 20 遮挡。 | Four wider vanes. Part 20 blocks a pure side view. |

## English

Choose **English** in the [offline viewer](../../../../release/index.html) and open [the fitted helmet](../../../../release/index.html#play/helmet). M36 shots 7–24 show an optional opening and closing sequence after assembly. Keep the crest, gun covers, visor and inner face installed. Open the [fully extended helmet](../../../../release/index.html#play/helmet/10) or the [standalone version](../../../../release/index.html#play/shells/9) and press play to close.

1. Support the rear hinge and raise the roof to 90°. Tilt the white window forward 48° on its pin. Pulling the window forward first brings it into contact with the brow.
2. Raise the sensor 0.60 BU along its guides. Support it by hand at the top. Seat it fully before closing the roof.
3. Fold down the rear hatch. Swing the shells out 68° with their arms, then open each cheek to 90° on its upright pin. Fold the cheeks in before returning the shells.
4. Lower the chin guard 90° on its cross pin. This motion also works on its own from the closed position. Reverse the full sequence to close.

For full travel, open each shell at least 16° before swinging its cheek out to 90°. Raise the roof at least 16° before lifting the sensor to 0.60 BU. Measure both angles from the closed position.

With a cheek fully open, its shell reaches the cheek about 15.20° short of closed. With the sensor raised, the roof stops about 15.57° short of closed. These angles apply to the model. See the [matched sections](Stops.svg) and the [independent joint tests](Sequence.csv). The [standalone helmet](../../../../release/index.html#play/shells) has no sensor. Test the slide in the [frame](../../../../release/index.html#play/sensor) and [before fitting the roof](../../../../release/index.html#play/optics).

The [partial opening chart](Openings.svg) gives the available motion over each complete angle band. At 8° to 10° of shell swing, the cheek can rotate up to 26°. At 8° to 10° of roof opening, the sensor can rise 0.40 BU. Green values cover the entire band. Orange values show the numerical stop at the lower angle only. No physical fit is implied.

For the [full assembly](../../../../release/index.html#play/display), open the hatch and draw the cabin forward. The sensor stays down. [Jump to the start of move 11](../../../../release/index.html#play/display/11) to compare the [open pose](Installed.png). Close the helmet, retract the seat and then close the hatch. At the nominal scale the open assembly measures 151.79 × 184.69 × 228.81 mm. The raised sensor has no upper latch. Both gun covers stay fitted. Neither proposed pivot for the covers clears the surrounding parts.

[Park the sight forward](../../../../release/index.html#prep/C01/1) until the pilot and console are seated. [Return the sight](../../../../release/index.html#prep/C01/8) last. Try [removing the pilot](../../../../release/index.html#play/pilot) in the separate cockpit. Reseat the cabin before [closing the chest hatch](../../../../release/index.html#play/hatch). Return [neck pitch](../../../../release/index.html#pitch/Combined/struts) to zero before removing the head.

Extract the whole folder to preserve relative links. The four scenes share 114 meshes for 126 parts. At a nominal height of 200 mm, 1 BU represents about 20.62924 mm. Print tolerances, retaining force and durability remain untested.
