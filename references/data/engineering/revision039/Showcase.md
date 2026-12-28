# v0.3.9 装配导览

[离线模型](../../../../release/index.html) · [查找零件](../../archive/docs/Parts_Index.png) · [English](#english)

完整解压后，用浏览器打开 `release/index.html`。在「安装说明」里拖动行程条，检查装入、退出和复位。表中链接会定位到对应的装配步骤。要看单件，请在「交互模型」中搜索完整编号。

| 要看什么 | 在哪里看 | 观察要点 |
| --- | --- | --- |
| 驾驶员与座椅 | [C01 散件预装](../../../../release/index.html#prep/C01/1) · [送回瞄准镜](../../../../release/index.html#prep/C01/8) | 瞄准镜先放在前方。让驾驶员前倾，双脚先下，背凹扣入方舌。装好控制台后再装瞄准镜。[错序剖面](Pilot.svg)给出了提前送回时的干涉。 |
| 开盖取人 | [C13 取放](../../../../release/index.html#play/pilot) | 独立驾驶舱的瞄准镜已留出。保持座椅在位，前倾 29° 再上提。完整合体后从头顶上方取人未测。 |
| 后窗框 | [F10 内构](../../../../release/index.html#install/F10/1) · [M31 合体](../../../../release/index.html#install/M31/1) | 观察 04、05 上内角闭合、凸耳朝外。两框从后方装入，注意与两侧炮座弧框区分。 |
| 传感器 | [F11 内构](../../../../release/index.html#play/sensor) · [M24 合盖前](../../../../release/index.html#play/optics) | 沿头架导槽试提再回落，行程分别为 0.30 和 0.18 BU。顶部装好后能否用手抓取未测。 |
| 胸门与滑座 | [M36 拉出座舱](../../../../release/index.html#play/hatch) · [导轨剖面](../../../../release/index.html#slice/M36/3/1) | 开门 90°，整舱向前滑出 0.60 BU。先推回止挡，再关门。 |
| 颈部俯仰 | [内构四杆](../../../../release/index.html#pitch/Frame/struts) · [合体四杆](../../../../release/index.html#pitch/Combined/struts) | 从 −6° 调到 +6°，观察红缸、银杆与扁轴。拆头前回到 0°。 |

**打开头甲要看当前工位。** 装架阶段可以试动顶盖和侧甲。全装后从闭合位单独转动，顶盖会碰炮罩，侧甲会碰额架。即使先让开侧甲，合体颊板仍会碰内构。见[三个截面](Stops.svg)和[两版首碰记录](FirstHits.csv)。实物打印、保持力及反复装拆未测。

**看工程文件**　打开 [Combined.blend](../../../../checkpoints/Combined.blend) 时，保留相邻的 `assets` 和 `checkpoints` 目录。四套工程共用 [Parts.blend](../../../../assets/Parts.blend)。全套 126 个实例、114 份网格，包含独立的座椅 `Cockpit_02_A` 和驾驶员 `Cockpit_02_H`。在[双语动作表](../assembly/Actions.csv)中按编号查步骤，在[使用表](Usage.csv)中查本轮涉及的 51 个实例。1 BU 按合体高 200 mm 换算，约合 20.62924 mm。

## English

Open the [offline viewer](../../../../release/index.html) and select **English**. Keep the full directory structure when extracting the Blender package. The four scenes share one [mesh library](../../../../assets/Parts.blend) with 114 meshes for 126 parts. Search by ID to isolate a part.

- [Seat the pilot](../../../../release/index.html#prep/C01/1) feet first with the sight parked forward. Ease the pilot back onto the seat tab. Fit the console before [returning the sight](../../../../release/index.html#prep/C01/8). The [section sheet](Pilot.svg) shows the working order above and a rejected sequence below.
- [Remove the pilot](../../../../release/index.html#play/pilot) in the separate cockpit. Open the canopy with the sight removed. Tip the pilot forward 29° and lift vertically. Removal from the fully assembled bust has not been tested.
- Fit the rear window frames from behind in [F10](../../../../release/index.html#install/F10/1) or [M31](../../../../release/index.html#install/M31/1). The lugs face out. The two curved gun surrounds come off separately.
- Check the sensor slide on the [inner frame](../../../../release/index.html#play/sensor) and [before fitting the roof](../../../../release/index.html#play/optics). The two test strokes are 0.30 and 0.18 BU. One BU represents about 20.62924 mm at a nominal bust height of 200 mm.
- [Open the chest hatch](../../../../release/index.html#play/hatch) 90° and slide the cabin forward 0.60 BU. Reseat the cabin before closing the hatch. Inspect the [rail section](../../../../release/index.html#slice/M36/3/1) or the [four neck struts](../../../../release/index.html#pitch/Combined/struts). Return pitch to 0° before removing the head.

**Travel limits** apply to the parts present at each step. With all parts installed, the roof and side panels hit adjacent armour almost immediately. The cheeks still meet the inner frame after the sides clear. See the [contact sections](Stops.svg). The digital checks do not establish printable tolerances, holding force or durability.
