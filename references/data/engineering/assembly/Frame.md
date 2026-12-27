# Frame · 独立内构装配与核查

[装配与检查总表](../../archive/docs/Assembly.md) · [第 2 册](../../originals/manuals/02_内构.pdf) · [分件清单](../../../../manifests/Frame.json) · [工程](../../../../checkpoints/Frame.blend) · [模型七视图](../../../../previews/v0.3.0/Frame.png)

先拼基座，再单独合拢头部，最后将整个头部插到颈座上。**独立展示时，01 是两个后支脚，02 装在后脑。** 要做合体，请改按[第 4 册](../../originals/manuals/04_合体方法.pdf#page=2)配置，01 改装到肩部，02 留出，活塞的配对也有变化。

点步骤号打开本地安装演示，点「拆」打开对应的退出动作。图中的页码链接到原册。[中座复位](../../../../release/index.html#play/cradle) · [球窝剖面](../../../../release/index.html#cut/F04/1) · [底脚脱轴](../../../../release/index.html#play/heel)。

[F03 中座预装](../../../../release/index.html#prep/F01) 需要 6 件。先装两支连杆和中央球座，折下中座，再把两臂套到轴上。恢复开包状态后，接着从 F01 开始。

## 开封与编号

按[第 1 页](../../originals/manuals/02_内构.pdf#page=1)双手分开胶囊，取出三袋零件。对照[第 2 页清单](../../originals/manuals/02_内构.pdf#page=2)核对袋内件及胶囊上的预装件。红号是 **01 × 2、02、03、04、05、18 × 2、19、20、21 × 2**。特别留意外壳上的圆盘、后盖和两只后框，后续均要用到。

- 下文省略工程前缀 `Frame_`。例如 `03_B` 在 Blender 中查 `Frame_03_B`。01–21 共 21 个图号，03 分为中座、蓝灰转座、左右摆臂和两支连杆。01、16、18 各两件，17 四根杆，21 两只缸和两只活动底脚。07、08 的炮座薄框分别记作 `07_Rim`、`08_Rim`，各自沿用原图编号。
- F01–F12 是本文的复核号。表中“图左、图右”以所引图片为准。模型 `L` 在 +X，`R` 在 −X，机体面向 −Y，竖直向上为 +Z。字母后缀、零件名称及模型方位是工程标记。
- [开封和清单原图](../../originals/manuals/原图/02_内构/02_img_02.jpg) · [基座原图](../../originals/manuals/原图/02_内构/02_img_03.webp) · [头部原图](../../originals/manuals/原图/02_内构/02_img_04.webp) · [对接和成品原图](../../originals/manuals/原图/02_内构/02_img_05.jpg)

## 基座与颈座

| 复核号与图示 | 操作 | 就位后核对 |
| --- | --- | --- |
| <a id="F01"></a>[F01](../../../../release/index.html#install/F01) · [拆](../../../../release/index.html#remove/F01) · [第 2 页，基部 1](../../originals/manuals/02_内构.pdf#page=2) | 将预装摆臂 03_C（机左）与 03_B（机右）分别沿大轴抽开。蓝灰色球座 03_Neck 留在中座 03_A 上，转动中座至直立。将两臂逐侧装回，同时对准大圆轴和 03_Link_L/R 上端小销。 | 两臂平行向前，金色圆饰朝外，最前端两孔留给 F06。球座与连杆的试拆演示可以跳过。 |
| <a id="F02"></a>[F02](../../../../release/index.html#install/F02) · [拆](../../../../release/index.html#remove/F02) · [第 3 页上，基部 1](../../originals/manuals/02_内构.pdf#page=3) | 从上方将 06 背面的两个定位柱同时对准中座前孔，竖直压入。 | 金色双筒在上，银杆向前下方倾斜。模型用一圆一削边的两柱定位，拆时沿原方向上提。 |
| <a id="F03"></a>[F03](../../../../release/index.html#install/F03) · [拆](../../../../release/index.html#remove/F03) · [第 3 页中下，基部 1](../../originals/manuals/02_内构.pdf#page=3) | 分别将 16 的直杆端套进 18，按图摆正上下弯头，两销均朝中座。同侧[上销](../../../../release/index.html#slice/F03/2/1)对准蓝灰球座下方侧孔，下销对准摆臂中段侧孔，同时向内推。 | 检查 16 的开槽上销回弹，两侧互为镜像。上下弯头斜面按红圈图辨向。 |
| <a id="F04"></a>[F04](../../../../release/index.html#install/F04) · [拆](../../../../release/index.html#remove/F04) · [第 4 页上，基部 2](../../originals/manuals/02_内构.pdf#page=4) | 将 15 翻到底面朝向自己，按图让较窄的一端朝下。把四根 17 的小球头分别按入底面四角指定孔位。 | 四杆向外呈 X 形张开，中央大球窝留空。上下两排各两根。 |
| <a id="F05"></a>[F05](../../../../release/index.html#install/F05) · [拆](../../../../release/index.html#remove/F05) · [第 4 页中下，基部 2](../../originals/manuals/02_内构.pdf#page=4) | 两只 21 的活动脚各接一只 01 盘心，带盘组套到图上方两根 17。图下方两杆分别套图左 **20**、图右 **19**。 | 若底脚尚未预装，先对正扁轴套入 21 再转回锁住。翻正后双盘在后，前缸 19 在机左、20 在机右，两端销相向。 |
| <a id="F06"></a>[F06](../../../../release/index.html#install/F06) · [拆](../../../../release/index.html#remove/F06) · [第 5 页，基部 3](../../originals/manuals/02_内构.pdf#page=5) | 翻正 F05 总成。先把两支前缸向外摆开，让 15 的中央球窝垂直扣住蓝灰球头，再向内摆回前缸，使 19、20 的下端销分别进入左右摆臂最前端的孔。 | 06 朝前，双盘在后。检查前支点和后盘是否同时着地。回拆先退两只前缸下销，再扶球座，取下颈座总成。 |

**装错时先查杆和缸的配对。** 下面给出独立姿态在[装配脚本](../../../../scripts/placements.py)中的实例归属。表中 `L/R` 表示同侧各一套。

| 位置 | 杆与缸 | 两端连接 |
| --- | --- | --- |
| 中间两侧 | `16_L/R` 配 `18_L/R` | 上接 `03_Neck`，下接 `03_C`（L）或 `03_B`（R）的中段 |
| 前方 | `17_Front_L` 配 19，`17_Front_R` 配 20 | 上接 15，下接 `03_C`（19）或 `03_B`（20）的前端 |
| 后方 | `17_Rear_L/R` 配 `21_L/R` | 上接 15，底部经 `21_Foot_L/R` 接 `01_L/R` |

## 头部与颈座对接

| 复核号与图示 | 操作 | 就位后核对 |
| --- | --- | --- |
| <a id="F07"></a>[F07](../../../../release/index.html#install/F07) · [拆](../../../../release/index.html#remove/F07) · [第 6 页上，头部 1](../../originals/manuals/02_内构.pdf#page=6) | 09 双开口朝前，将 10 的根部插到机右、11 插到机左。 | 正视时 10 在图左、11 在图右。两翼向外上扬，整组留给下一步夹装。 |
| <a id="F08"></a>[F08](../../../../release/index.html#install/F08) · [拆](../../../../release/index.html#remove/F08) · [第 6 页下](../../originals/manuals/02_内构.pdf#page=6)至[第 7 页上，头部 2](../../originals/manuals/02_内构.pdf#page=7) | **两只炮座薄框都留在各自半架上。** 若已拆下，先沿炮孔轴线从外侧装回。以机右 07 为支承，侧向装 14 面部内构和 13 顶部单元，再从额前接入 F07 步的内天线。合拢机左 08，让横销穿入天线根部。 | 核对 14 两侧定位耳、13 底脚和天线根部。金色面栅朝前，下巴朝下，红管与镜头在前。原图要求三件夹在两架之间，演示选定了先后。合体 [M29](Combined.md#M29) 先上左架。 |
| <a id="F09"></a>[F09](../../../../release/index.html#install/F09) · [拆](../../../../release/index.html#remove/F09) · [第 7 页下，头部 3](../../originals/manuals/02_内构.pdf#page=7) | 从正前方将 12 的两端推入左右头架的前缘座孔。 | 弧边贴合眼窗下沿，眼窗开口保持完整。 |
| <a id="F10"></a>[F10](../../../../release/index.html#install/F10) · [拆](../../../../release/index.html#remove/F10) · [第 8 页左上，头部 3](../../originals/manuals/02_内构.pdf#page=8) | 从后方先装 04 到机左 08，再装 05 到机右 07，分别对正上下两处定位点。 | 上下倒置时缺口对不上。核对折角，中央开口留给 02。 |
| <a id="F11"></a>[F11](../../../../release/index.html#install/F11) · [拆](../../../../release/index.html#remove/F11) · [第 8 页右上，头部 3](../../originals/manuals/02_内构.pdf#page=8) | 从后方将 02 装入两后框上方的中央开口。 | 分片纹路朝外，检查上下边与两侧面板衔接。合体时取下并留存 02。 |
| <a id="F12"></a>[F12](../../../../release/index.html#install/F12) · [拆](../../../../release/index.html#remove/F12) · [第 9 页，安装头部](../../originals/manuals/02_内构.pdf#page=9) | 先回正颈座。托住整个头部，让头底两槽对准 15 上的双销，沿槽压到底，使左右两侧同时锁住。 | 确认头架锁在 15 上，15 与蓝灰球头的球接仍在位。若试过俯仰，先回正再释放双销、整头上提。 |

## 复核与旧版记录

独立内构保留两只炮座薄框。合体时才按 [M30](Combined.md#M30) 逐侧取框、装炮和复框。另见[内构装配复核](../logic/Frame.md)、[颈座与双用盘试验](../logic/FrameParts.md)及[头部逐件复核](../logic/HeadParts.md)。

最新件数、动作数及区间检查见[验收记录](../logic/Validation.md)。各册的步骤依据、换装顺序和验证范围见[装配逻辑总览](../../archive/docs/AssemblyLogic.md)。

[动作表](Actions.csv) · [步骤分组](Groups.csv) · [指定配合](Interfaces.csv) · [运动区间](Travel.csv) · [全部抽样](Paths.csv) · [机构与限制](../../archive/docs/Mechanisms.md)

<details>
<summary>修订前基线 · v0.3.0 几何复核及更早的设计排查</summary>

以下统计和试装结论分别对应 v0.3.0 几何复核及更早的初次设计排查。

### v0.3.0 几何复核

35 件共用 27 份几何。595 对已装件、12 步分组和 45 处指定配合通过。共 56 段行程，6,072 个抽样位置。06 底面用圆柱和削边柱配对定位。侧缸的上下销同时入位，16 的开槽上销扣入蓝灰转座。中座先与双臂拉开，起立后在同一组轴上对回。主球及四支球头杆均检查了分瓣杯口的进出。F08 用侧向横销限制天线，F12 由颈座双销锁头。

初次设计排查使用 P0 前的[提交 `c1ef9db`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/commit/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1)。下文的工程、源码行号、检测表和路径样本均链接到该提交。离线核对时可在仓库中用 `git show c1ef9db:scripts/frame.py` 查看同一份源码。

<a id="对照当前模型的修正项"></a>

### 初次设计排查的修正项

[内构工程](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/checkpoints/Frame.blend)的 SHA-256 与[该版审计报告](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/references/print/index.html)记录的工程哈希一致，前 12 位为 `26f8dd84b8e7`。30 件均无原始开放边，静止姿态下有 **42 对体积重叠**，另有 3 对仅需表面复核（07/08、07/09、08/09）。编号和展示姿态可用于查件，以下接口仍不满足刚体试装要求。

| 对应步骤 | 模型证据 | 修正及复测 |
| --- | --- | --- |
| F01 · 摆臂 | [`actuator_carrier` 的摆臂圆毂](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/scripts/frame.py#L909)和[`cradle` 的中座横轴](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/scripts/frame.py#L944)均由实心圆柱构成。`03_A` 与 `03_B`、`03_C` 各重叠约 **0.13834 BU³**，约占各自较小件体积的 19.8%。 | 先做共轴孔、轴肩与上方小销的配合。按第 2 页验证两臂能侧向退出、中座能立起、两臂能同时对准上下定位点装回。再复核合体位置。 |
| F03–F05 · 伸缩杆 | [`piston` 的杆缸截面](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/scripts/frame.py#L810)中，杆半径 0.069 BU，缸口内唇半径仅 0.066 BU，且[`cyl` 实心圆柱](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/scripts/geometry.py#L114)形成的饰环横穿通道。六组杆缸均有重叠。17 的直杆段按两端距离生成，前约 1.324 BU、后约 1.131 BU，四根同号件的几何并不一致。 | 将四根 17 统一为可复用实体，靠插入深度调节露出长度。贯通缸口和饰环，标定径向间隙，复测各杆能插至目标深度、球头能摆到所需角度。 |
| F06 · 基座对接 | `03_A` 与 15 重叠 **0.01495 BU³**。`03_B` 与 20、`03_C` 与 19 各约 **0.00483 BU³**。三处约束在同一次对接时闭合。 | 为中央球头建立实际球窝和入口，为摆臂前端留销孔。先扣中央球窝，再摆动前缸逐侧入孔，确认不需拉长零件，且后盘能落地。 |
| F12 · 头颈锁定 | [`side_case` 的头架内衬](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/scripts/frame.py#L279)和[`neck_socket` 的颈座横轴](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/scripts/frame.py#L719)存在实心交叠。07、08 与 15 各约 **0.00485 BU³**，14 与 15 另有 **0.000087 BU³**。[整头下移抽样](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/references/assembly/Paths.csv)中，在终态上方 0.30 BU 时两侧已相交。仅凭相交不能证明锁止。 | 按第 9 页补足两侧导槽、入口和止挡，实测锁扣形状。整头沿导槽从接近到就位检查避让，确认两边均锁住，并复核面部与颈座的间距。若依赖弹性卡扣，还需验证材料变形及保持力。 |

数值取自 [Pairs.csv](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/references/print/Pairs.csv) 和 [Parts.csv](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/references/print/Parts.csv)。[原检查](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/references/print/README.md)只统计有效闭壳交集大于 10⁻⁶ BU³ 的件对，可能漏计排除的网格岛。体积不能直接换算成扩孔量。以上长度是脚本参数或据此算出的模型值，实际尺寸、卡扣截面和[制造间隙](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/blob/c1ef9db983d71e6ffc3bfff6ae94f1c4d24e3aa1/references/Dimensions.md)仍待测量。表内复测动作供修正后验收使用。

</details>
