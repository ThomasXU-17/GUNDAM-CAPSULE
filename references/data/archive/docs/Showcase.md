# RX-78-2 · v0.3.6

[在线演示](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/)　·　[打开本地网页](../../../../release/index.html)　·　[English walkthrough](#english-walkthrough)　·　[按编号查件](Parts_Index.png)

**一套零件，四种装配。** 在电脑上先用浏览器打开 `release/index.html`，可断网演示。拖动旋转，滚轮缩放。页面顶部切换交互模型、渲染图集和安装说明。在 GitHub 阅读时可直接进入[玩法演示](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#play/hatch)或[颈座剖切](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#slice/M36/1/2)。下表为本地工程内的快捷链接。

**观察颈部联动**　打开[四杆特写](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#pitch/Frame/struts)，拖动「颈部俯仰」或点「往复」。换到合体后，可以在同一角度对照头部与领口。拆头前先「回正」。

## 两分钟演示

| 顺序 | 打开位置 | 演示操作 |
| --- | --- | --- |
| 1 | [合体](../../../../release/index.html) | 把「零件拆解」慢慢拉开。点击一片白色头甲，再点「装拆」，比较同一件在外甲和合体中的装入位置。 |
| 2 | [外甲 · 双侧头甲](../../../../release/index.html#play/wings) | 点击播放，从上方观察两侧活动臂各自绕后轴转动。 |
| 3 | [内构 · 球头](../../../../release/index.html#play/socket) | 拖动行程观察球头杆退出和回装。点「对位」和「动态剖切」，检查杯口的让位。 |
| 4 | [驾驶舱 · 双钩](../../../../release/index.html#play/hooks) | 从侧面看机鼻上的双钩怎样先后脱开。选「原图对照」比较说明书箭头和实际行程。 |
| 5 | [合体 · 开舱](../../../../release/index.html#play/hatch) | 先掀门，再拉出座舱。点「动手试装」拖动圆点。推回导轨锁止位置后合门。 |
| 6 | [合体 · 头颈卡销](../../../../release/index.html#slice/M36/1/2) | 选「最大让位」，再点「看另一侧」。蓝色和金色是两件同一行程下的实时截面。 |
| 7 | [三套 → 合体](../../../../release/index.html#merge) | 点上方的换装进度栏，展开 18 组组件。在「眼罩和反光箔」一行跳转到取下和装回的位置。 |

查看原尺寸七视图可选 [Armor](../../../../previews/v0.3.6/Armor.png)、[Frame](../../../../previews/v0.3.6/Frame.png)、[Cockpit](../../../../previews/v0.3.6/Cockpit.png)、[Combined](../../../../previews/v0.3.6/Combined.png)。打开 Blender 工程时保留 `assets/` 与 `checkpoints/` 的相对位置。

## 反馈一个部件

在「交互模型」里点零件，用截图按钮记录当前视角。反馈时带上版本、装配名、完整编号、步骤和动作号、问题截图与参考图。例如检查 `Armor_31`，可以比较[外甲 A16 的正向双销](../../../../release/index.html#slice/A16/5/1)和[合体 M20 的侧向装入](../../../../release/index.html#install/M20/4)。同号件的改动会同时影响两种装配。

本版完成数字模型与指定动作的几何验证。隐藏结构和公差为推定或待标定参数。实物打印、保持力与装拆寿命留待后续。详见[机构、证据和边界](Mechanisms.md#证据和边界)。

## English walkthrough

Open [the web viewer](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/) or [the offline viewer](../../../../release/index.html) in a browser and select **English**. Use **3D model** to orbit the bust and separate its parts. Pick a component to compare its positions in two assemblies. **Renders** shows the four seven-view sheets.

[Move the four struts](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#pitch/Frame/struts) and watch the front and rear pairs travel as the head tilts.

In **Assembly guide**, try the [helmet panels](../../../../release/index.html#play/wings), [ball joint](../../../../release/index.html#play/socket), [nose hooks](../../../../release/index.html#play/hooks) and [sliding cockpit](../../../../release/index.html#play/hatch). Press play or drag the progress bar. Open the [neck cutaway](../../../../release/index.html#slice/M36/1/2) and choose **Peak flex**. The two colours show the mating surfaces as the pin compresses and releases.

Use **Convert** to move between the three separate builds and the assembled bust. Keep the eighteen listed units together. To report a discrepancy, include the version, assembly, part ID, action, screenshot and the reference drawing. The motion checks cover the digital geometry. The hidden fittings are inferred. Physical fit and durability remain untested.
