# v0.3.9 逐件改模与验收

[逐件评估](../../research/REVIEW-v0.3.8-20261227.md) · [建模前复核](Review.md) · [意见和回执索引](Receipts.csv) · [母件差异与哈希](Scope.csv) · [各形态的动作与净距](Usage.csv) · [检查记录](Checks.md) · [四套预览](../../../../previews/v0.3.9/) · [装配导览](Showcase.md) · [离线装配演示](../../../../release/index.html)

**31 条有效意见均有回执。** 本轮按原册顺序和实物判断处理，19 条已验收，7 条部分完成，2 条受阻，3 条有反证未采纳。原先的 4 条评估更正不计入施工数量。每条只取序号最高的回执，原意见的 `proposed` 字段不变。

## 改动范围

基线为 v0.3.8（`a7a850e`，库 `6b34db9d6ffa`）。v0.3.9（库 `7152d61c0efe`）保留 73 份原网格，更新 40 份，增加独立驾驶员 `Cockpit_02_H`。同一原册 02 号下的座椅、驾驶员共用原座姿基准。共 85 个原册编号、114 份母件、126 个稳定 ID，涉及网格变化或新增的实例共 42 个。

| 装配 | 对象 | 在位 | 在位母件种数 | 改形或新增实例 | 关注位置 |
| --- | ---: | ---: | ---: | ---: | --- |
| [外甲](../../../../checkpoints/Armor.blend) | 47 | 47 | 45 | 17 | 侧甲方齿、半顶架端窗、颊板与下巴叉口、支架下座 |
| [内构](../../../../checkpoints/Frame.blend) | 37 | 37 | 29 | 14 | 罩壳、炮座弧框、后脑双框、中央九格盖、颈座及前缸 |
| [驾驶舱](../../../../checkpoints/Cockpit.blend) | 42 | 41 | 39 | 11 | 取人、四口弯管、底座贯孔、护栏鼓端，留用瞄准镜单列 |
| [合体](../../../../checkpoints/Combined.blend) | 114 | 114 | 103 | 40 | 滑动座舱、延伸段与连杆、传感器及头部让位 |

四套是同一套散件的不同组合，表中各行不可相加备料。[使用表](Usage.csv)覆盖 51 个改动或相关保留 ID 的 100 处在位记录。复核位姿时从对象原点扣除经旋转的母件基准。原有实例仅驾驶舱 11、12 的独立摆位转过 180°，底座上每对定位孔的位置保持不变。合体护栏、两侧格架和 07、08 纵梁的位姿保留。25、26 左右关系、控制台底孔、舱盖曲率、底座未证实的大凹腔及其他证据缺口均未据此改造。

**后窗通道**　按本轮用户授权，在 `Armor_01_Frame` 移去旧轴座的两根支杆和悬空轴座组件。原后盖的中央翻转轴、扁轴端和后架其他结构保留。[双向抽样与轴截面](Rear.json)记录两侧 10 条旧支杆、轴座通道探线和 4 个现用轴截面。[后视和局部图](rear-windows.png)可对照内构 04、05 的闭合上角和外耳。合体 p31–32 拆取的双窗弧框属于两侧炮座，p33 后装的竖框是另一对零件。

## 装配与成品动作

- [C01 预装驾驶员与瞄准镜](Pilot.svg)先把瞄准镜留在前方，完成前七个动作后再从前方送回。提前送回的对照试验中，驾驶员直降约 0.29343 BU 时操纵杆下端已触及净距限值。见[预装与反例测量](Pilot.json)。
- [C13 取驾驶员](../../../../release/index.html#play/pilot)须先开盖，瞄准镜留出。座椅留在舱内，身体前倾 29°，脱开靠背方舌后提起 1.98 BU。M07 可在工作台复现。装完整机后从头部上方取人未测。
- [F11 试提传感器](../../../../release/index.html#play/sensor)和 [M24 试提传感器](../../../../release/index.html#play/optics)分别使用 0.30、0.18 BU。全装几何另测 36、113 个邻件。越限首碰约 0.302136、0.190821 BU，分别碰到 Frame_08 和 Armor_02_A。顶盖合上后是否可徒手触及未测。详见[升降与翻盖](Roof.json)。
- 在原册装架阶段，顶盖可翻 90°，侧甲可摆 68°。颊板有单独的 90° 检查，外甲和合体的预装工位每侧分别验证 2,047 和 4,095 个区间。中央下巴可单动。实拍中的整张脸依次展开、复位仍有阻挡，未把预装角度标为成品自由行程。
- [外甲的另一种打开顺序](ArmorPaths.json)先把前额 12–16 沿头架前方退出 1.50 BU，保留在退出端。后盖下翻 90°，左右侧甲各摆 68°，两颊各摆 70°，最后下巴下翻 90°。反序复位通过。[合体按同样条件复测](CombinedPaths.json)时跳过双颊，侧甲和下巴可动。这是数字试验，实拍没有证实要先取下整组前额。
- [M36 滑动座舱](../../../../release/index.html#install/M36)按先开门、再拉出 0.60 BU、推回后关门的顺序核查。开门后整舱前移，驾驶员随座移动。半开门强拉及重复磨耗未测。

### 装完整机后，哪些地方先受到限制

下列为合体闭合位出发的独立配对试验。按工程方向绕指定轴旋转，采样定位后用二分法夹定净距降至 10⁻⁶ BU 的角度。表中取夹定上界的近似值。单独移除前一道阻挡只为观察下一处干涉，并不构成一条可执行的连续拆装路线。

| 单动条件 | 最早受限处 | v0.3.8 | v0.3.9 |
| --- | --- | ---: | ---: |
| 翻顶盖 | 02_B 对 Armor_04 | 0.132902° | 0.132902° |
| 左侧甲外摆 | 01_L 对 Armor_13 | 0.027948° | 0.027948° |
| 右侧甲外摆 | 01_R 对 Armor_13 | 0.027950° | 0.027950° |
| 闭侧甲，左颊外摆 | 20 对 Armor_01_L | 0.041996° | 0.041993° |
| 闭侧甲，右颊外摆 | 19 对 Armor_01_R | 0.041996° | 0.041996° |
| 假定侧甲让开，左颊外摆 | 20 对 Frame_08 | 0.154222° | 0.154451° |
| 假定侧甲让开，右颊外摆 | 19 对 Frame_07 | 0.154548° | 0.154601° |

[查看合体首碰剖面](Stops.svg)。左侧甲外摆至 0.30° 时与额架重叠 0.0256 mm³，摆到 1° 时这对零件又分开了。仅检查起点和终点会漏掉中途干涉。

[两版 24 条配对记录](FirstHits.csv)给出初始间隙、连续检查范围、上下界及阈值。[成品单动记录](Roof.json)另用 10⁻⁹ BU 接触阈值，顶盖约在 0.13308° 触及炮罩。两种数值口径不混用。原册页码、视频帧号、工位和试验条件见[机构复测表](../../observations/video/Retest.csv)内的 v0.3.9 记录。BU 沿用工程模型单位，原尺寸按合体高 200 mm 换算，1 BU 约合 20.6292434 mm。

## 仍受阻或只完成一部分

| 意见对象 | 已核实的边界 | 若要继续，需要的直接证据 |
| --- | --- | --- |
| Cockpit_06 | 绕外法线改向后与 Cockpit_08 脱开，且侵入 Frame_15。绕实际孔轴试装也未闭合 | 能同时看见上销、纵梁与颈座的端视和装入过程 |
| Armor_26、18 | 叉口和销同步抬至 Z=0.990 BU 会碰内脸 14，并失去颚架后槽和下销定位。仅更改孔列 | 同一规格合体在开、闭两态的侧视，能辨认 21 后槽、14 下销和横轴 |
| Cockpit_15 | 更改四格折叶，保留 20 滑道和现有进气面朝向 | 独立 15 的正侧视、正对格栅视图，包含连接处 |
| Armor_01 | 左右各做五道开口方齿，未在法兰钻双长圆孔 | 拆下侧甲拍清内面，辨别孔壁和后方空隙 |
| Armor_11 | 单铰节与短销同轴，保留落入灰叉两耳的实心销 | 尾销离开灰叉的端视和散件清点 |
| Armor_19、20 | 弧足及肩部已改，板身高度比约 1.12。全装时即使侧甲已开仍受内构限制 | 含两侧铰链及内脸移动顺序的连续正侧画面 |
| Armor_24、25 | 三窗及分置轴耳已改。下销在外甲由 05 承托，换装后由 Cockpit_22 承托，未在 23 强开孔 | 卸下托板的底视、背视及 07 插入近景 |
| Frame_09 | 上脸四方孔，宽高比约 1.15。保留两侧止挡后总宽高比约 2.06 | 双侧轴座和翼根止挡的正交图 |
| Frame_13 | 侧耳、缸和承托已改，整件沿导轨升降。保留双管和中轴光路 | 垂直镜面的正视及基准尺度，验证前镜是否独立偏心 |

**三项未采纳**　[07、08 纵梁的实网格截线](Witness.json)显示两态原位可配合。合体臂端最低 Z=3.25259 BU，承接的壁销位于 Z=3.849 BU，转动提案会错开壁销和肩轴。另两项涉及炮座框与后窗框的分件归属，以及内构 21 的杆端与脚端。原册拆取次序和装配剖面分别支持保留两对独立框、以有孔的缸口套住银杆并让脚盘绕扁轴摆动。

## 逐条意见与最新回执

原意见链接保留完整编号和第一手资料索引。回执列链接到本轮最后一次复核，旧回执仍可按 ID 查到。对照图按同一视角与尺度成对渲染。被否决的位姿或轴心提案另附试位图。

| 顺序 | 优先级 | 原意见 | 最新回执 | 核实结论 | 对照 |
| ---: | --- | --- | --- | --- | --- |
| 1 | P0 | [Cockpit_06 · 01](../../research/reports/Cockpit_06/REC-Cockpit_06-20261227-01.md) | [受阻 R002](../../research/reports/Cockpit_06/REC-Cockpit_06-20261227-01-R002.md) | 平顶颈座装回后复测原建议，两种转向都脱离 08，均穿入 15。两态保留原位。 | [图](posts.png) |
| 2 | P0 | [Cockpit_11 · 01](../../research/reports/Cockpit_11/REC-Cockpit_11-20261227-01.md) | [已验收 R001](../../research/reports/Cockpit_11/REC-Cockpit_11-20261227-01-R001.md) | 独立展示的两件护栏调头，合体挂位保持。 | [图](rails.png) |
| 3 | P0 | [Cockpit_11 · 02](../../research/reports/Cockpit_11/REC-Cockpit_11-20261227-02.md) | [已验收 R001](../../research/reports/Cockpit_11/REC-Cockpit_11-20261227-02-R001.md) | 护栏改为平顶两级鼓，横杆从鼓侧接入。 | [图](rails.png) |
| 4 | P0 | [Cockpit_01 · 02](../../research/reports/Cockpit_01/REC-Cockpit_01-20261227-02.md) | [已验收 R001](../../research/reports/Cockpit_01/REC-Cockpit_01-20261227-02-R001.md) | 底座沿原孔组贯通 14 个圆孔和一道长槽，保留台阶及放置面。 | [图](rails.png) |
| 5 | P0 | [Cockpit_15 · 01](../../research/reports/Cockpit_15/REC-Cockpit_15-20261227-01.md) | [部分完成 R001](../../research/reports/Cockpit_15/REC-Cockpit_15-20261227-01-R001.md) | 按原册做出四格深折叶，保留侧面导轨，未旋转进气面。 | [图](C15.png) |
| 6 | P0 | [Armor_01 · 01](../../research/reports/Armor_01/REC-Armor_01-20261227-01.md) | [部分完成 R002](../../research/reports/Armor_01/REC-Armor_01-20261227-01-R002.md) | 两侧方口已贯通。侧甲绕原轴单开时两版均先碰 13。未增开无直接依据的内法兰双孔。 | [图](A01-A02.png) |
| 7 | P0 | [Armor_02 · 01](../../research/reports/Armor_02/REC-Armor_02-20261227-01.md) | [已验收 R003](../../research/reports/Armor_02/REC-Armor_02-20261227-01-R003.md) | 核对最终母件库和顶架。双窗及两侧止肩不变，合体传感器的试升与顶盖开合分别验收。 | [图](A01-A02.png) |
| 8 | P0 | [Armor_11 · 01](../../research/reports/Armor_11/REC-Armor_11-20261227-01.md) | [部分完成 R001](../../research/reports/Armor_11/REC-Armor_11-20261227-01-R001.md) | 缩短销端并补单铰节，保留与两侧灰钩配合的一体红销。 | [图](A11-A21.png) |
| 9 | P0 | [Armor_21 · 01](../../research/reports/Armor_21/REC-Armor_21-20261227-01.md) | [已验收 R001](../../research/reports/Armor_21/REC-Armor_21-20261227-01-R001.md) | 颚架补朝上凸台和双外翻钩，保持竖轴中心与颊板轴套。 | [图](A11-A21.png) |
| 10 | P1 | [Armor_26 · 01](../../research/reports/Armor_26/REC-Armor_26-20261227-01.md) | [受阻 R002](../../research/reports/Armor_26/REC-Armor_26-20261227-01-R002.md) | 新矩形孔与颚架装回后复查，原轴对内脸余隙约 0.000633 BU。缩短方案仍同时干涉销和红叉。 | [图](A26-probe.png) |
| 11 | P1 | [Armor_26 · 02](../../research/reports/Armor_26/REC-Armor_26-20261227-02.md) | [已验收 R001](../../research/reports/Armor_26/REC-Armor_26-20261227-02-R001.md) | 面柱正面收为五处矩形开口，保留背部扣肩及两处固定销位置。 | [图](A19-A26.png) |
| 12 | P1 | [Armor_19 · 01](../../research/reports/Armor_19/REC-Armor_19-20261227-01.md) | [部分完成 R003](../../research/reports/Armor_19/REC-Armor_19-20261227-01-R003.md) | 保留已改弧肩和底脚。退出前额后，独立外甲两颊可各摆 70° 并复位，合体仍碰 07/08。 | [图](A19-A26.png) |
| 13 | P1 | [Armor_24 · 01](../../research/reports/Armor_24/REC-Armor_24-20261227-01.md) | [部分完成 R001](../../research/reports/Armor_24/REC-Armor_24-20261227-01-R001.md) | 左右支臂改三窗和分置轴耳，下销由 05 承接，保留合体转接 22 的轴距。 | [图](A24.png) |
| 14 | P1 | [Cockpit_27 · 01](../../research/reports/Cockpit_27/REC-Cockpit_27-20261227-01.md) | [已验收 R001](../../research/reports/Cockpit_27/REC-Cockpit_27-20261227-01-R001.md) | 延伸段重建为两级斜肋、横翼和矩形通窗，保留格架原侧别及两形态的实测配合。 | [图](C27-C29.png) |
| 15 | P1 | [Cockpit_29 · 01](../../research/reports/Cockpit_29/REC-Cockpit_29-20261227-01.md) | [已验收 R002](../../research/reports/Cockpit_29/REC-Cockpit_29-20261227-01-R002.md) | 调整双圆头的下盘，保留双杆、偏心销和矩形卡块，恢复合体脚盘侧挡。 | [图](C27-C29.png) |
| 16 | P1 | [Cockpit_14 · 01](../../research/reports/Cockpit_14/REC-Cockpit_14-20261227-01.md) | [已验收 R002](../../research/reports/Cockpit_14/REC-Cockpit_14-20261227-01-R002.md) | 矩形耳下补两侧承托肩。独立态由 07/08 承托，合体由 02_C/D 承托，四个管口、导向和滑座行程保留。 | [图](C14-seat.png) |
| 17 | P1 | [Cockpit_02 · 01](../../research/reports/Cockpit_02/REC-Cockpit_02-20261227-01.md) | [已验收 R002](../../research/reports/Cockpit_02/REC-Cockpit_02-20261227-01-R002.md) | 驾驶员独立成件。散件预装时，先将瞄准镜留在前方，驾驶员坐正并装回控制台后再送回。 | [图](C02.png) |
| 18 | P1 | [Frame_07 · 01](../../research/reports/Frame_07/REC-Frame_07-20261227-01.md) | [已验收 R001](../../research/reports/Frame_07/REC-Frame_07-20261227-01-R001.md) | 07/08 改连续前罩和带缘泪滴窗，消除外凸圆鼓。保留两套头架内腔配合与炮管轴。 | [图](temples.png) |
| 19 | P1 | [Frame_07 · 02](../../research/reports/Frame_07/REC-Frame_07-20261227-02.md) | [未采纳 R001](../../research/reports/Frame_07/REC-Frame_07-20261227-02-R001.md) | 合体 p31–33 显示炮座框、后窗框分别拆装。否决把 Rim 改成第二对竖框，按原图改双窗框。 | [图](temples.png) |
| 20 | P1 | [Frame_02 · 01](../../research/reports/Frame_02/REC-Frame_02-20261227-01.md) | [已验收 R002](../../research/reports/Frame_02/REC-Frame_02-20261227-01-R002.md) | 补测低头端防脱，加深中央盖双榫，局部导向退出正常。 | [图](occipital.png) |
| 21 | P1 | [Frame_15 · 01](../../research/reports/Frame_15/REC-Frame_15-20261227-01.md) | [已验收 R001](../../research/reports/Frame_15/REC-Frame_15-20261227-01-R001.md) | 移除座顶球塔和高叉，改为低浮雕座板与侧扣，底面五球窝及两态俯仰通过复验。 | [图](saddle.png) |
| 22 | P2 | [Frame_04 · 01](../../research/reports/Frame_04/REC-Frame_04-20261227-01.md) | [已验收 R002](../../research/reports/Frame_04/REC-Frame_04-20261227-01-R002.md) | 后窗闭环、双耳朝外。旧轴座清理后两侧十条探线均留空，现用中央横轴和两端扁轴截面保持。 | [图](rear-windows.png) |
| 23 | P2 | [Frame_09 · 01](../../research/reports/Frame_09/REC-Frame_09-20261227-01.md) | [部分完成 R001](../../research/reports/Frame_09/REC-Frame_09-20261227-01-R001.md) | 四个方孔、收窄上脸和加高斜顶已落地。保留原侧轴与止挡，含轴总宽高比约 2.06。 | [图](hinge.png) |
| 24 | P2 | [Frame_10 · 01](../../research/reports/Frame_10/REC-Frame_10-20261227-01.md) | [已验收 R001](../../research/reports/Frame_10/REC-Frame_10-20261227-01-R001.md) | 10/11 去除环套，改成单侧八齿扁刃、带纵槽的矩形套块及阶梯底托双销。 | [图](aerial.png) |
| 25 | P2 | [Frame_11 · 01](../../research/reports/Frame_11/REC-Frame_11-20261227-01.md) | [已验收 R001](../../research/reports/Frame_11/REC-Frame_11-20261227-01-R001.md) | 两片内翼同步加宽扁根并设低展角，机体右 22°、左 19°。两种装配的插入和复位通过。 | [图](aerial.png) |
| 26 | P2 | [Frame_13 · 01](../../research/reports/Frame_13/REC-Frame_13-20261227-01.md) | [部分完成 R001](../../research/reports/Frame_13/REC-Frame_13-20261227-01-R001.md) | 补阶梯护罩、斜红筒、侧耳、管束和带槽底托，实测整件升降。双线和后镜有原图支持，光轴偏移未证实。 | [图](optical.png) |
| 27 | P2 | [Frame_19 · 01](../../research/reports/Frame_19/REC-Frame_19-20261227-01.md) | [已验收 R001](../../research/reports/Frame_19/REC-Frame_19-20261227-01-R001.md) | 19/20 的末端改镜像偏置舌片，保留原孔座和销轴，俯仰全程两侧均有搭接。 | [图](lugs.png) |
| 28 | P2 | [Frame_21 · 01](../../research/reports/Frame_21/REC-Frame_21-20261227-01.md) | [未采纳 R001](../../research/reports/Frame_21/REC-Frame_21-20261227-01-R001.md) | 保留 21 的接杆孔、脚端枢轴及独立脚。已按原册两组在清点与双语装拆提示中注明四实例。 | [图](boot.png) |
| 29 | P3 | [Armor_07 · 01](../../research/reports/Armor_07/REC-Armor_07-20261227-01.md) | [已验收 R001](../../research/reports/Armor_07/REC-Armor_07-20261227-01-R001.md) | 肩销两端增加窄轴肩和环槽，长短端与分叉簧爪不变，压入、拔出及轮盘转动通过。 | [图](shoulder.png) |
| 30 | P3 | [Armor_09 · 01](../../research/reports/Armor_09/REC-Armor_09-20261227-01.md) | [已验收 R001](../../research/reports/Armor_09/REC-Armor_09-20261227-01-R001.md) | 保留外露口沿、双环和孔位，09/10 同步改成短筒和方弯臂，座孔内保留止转舌。 | [图](barrel.png) |
| 31 | 核实 | [Cockpit_07 · 01](../../research/reports/Cockpit_07/REC-Cockpit_07-20261227-01.md) | [未采纳 R002](../../research/reports/Cockpit_07/REC-Cockpit_07-20261227-01-R002.md) | 换回新座舱和肩销后，两条纵梁孔仍与侧壁销同轴。维持 M09 姿态，无须改孔或移梁。 | [图](posts.png) |

## 在本机复查

1. 从项目根目录打开 `cache/review_v039/Review.html`。选一条意见可看第一手图、同机位前后对照、全部回执和各形态的动作。资料原图只在本机读取，正式离线页不嵌入实拍。没有本地裁剪时仍可用已入库的前后图和证据编号。
2. 打开同目录的 `Compare.html`，按编号比较两份库中的实体。视角联动，新版驾驶员、空座椅分别与上版含人的座椅母件对照。
3. 同一目录的 `Instances.html` 可查看全部 126 个实例的说明书页、实拍和最近间隙。展开意见页中的“装配与静态净距”，点编号可直达对应实例。驾驶员的 29 帧本件标注来自已复核的实例区域，原有视频卡片保留。仅能看清舱内相对位置的两张选图按场景使用，不能据此判断背凹。
4. 在 `references/script/ref.py` 里可按原册编号取回完整历史。例如 `python -B references/script/ref.py research Armor_26 --history --read`。工程检查和数据复算见[检查记录](Checks.md)。

若要重建对照页，给 `--baseline` 指定一份单独的 v0.3.8 工作副本。保留旧库、四套检查点、清单和对应的验证缓存。以下以本次已核对的本地副本为例，`$blender` 的设置见[工程重建说明](../../../../README.md#使用-powershell-重建)。

```powershell
$old = 'cache/review_v039/old'
python -B scripts/revision_usage.py --baseline $old
& $blender -b --factory-startup --python-exit-code 1 -P scripts/compare_masters.py -- --baseline $old --output cache/review_v039/Compare.html
python -B scripts/logic_browser.py --output cache/review_v039/Instances.html --viewer release/index.html
python -B scripts/revision_report.py --write
python -B scripts/revision_report.py
```

`revision_report.py --write` 从已登记记录生成索引及本地阅读页。阅读页的中英文切换适用于导航和动作提示，保留评估与回执中文原文。既有回执不作回写。
