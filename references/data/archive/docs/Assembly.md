# RX-78-2 分件装配与设计检查

> 本页保留 v0.3.0 的设计和当时统计。v0.3.6 请看[全库总验收](../../engineering/appearance/Aircraft.md#全库最终验收)、[当前零件表](../../engineering/appearance/Pass.csv)及[四态数据](../../engineering/appearance/Checks.csv)。正文链接的验收表随分支更新。

**v0.3.0**　四册共 78 步。推荐先打开 [安装说明](../../../../release/index.html#install/M01) 选装配和步骤，再对照分册中的原图页码。要按编号查找，可在交互模型中选中零件后点 **装拆**，在安装说明中点 **清点零件**，或在[双向动作表](../../engineering/assembly/Actions.csv)中搜完整的零件 ID。

[机构、拆卸和验证](Mechanisms.md) · [入口与配合面](../../engineering/print/Fits.md) · [四册原图和 PDF](../../originals/manuals/README.md) · [123 件编号图](Parts_Index.png) · [共享母件](Solids.md) · [逐步零件清单](../../engineering/assembly/Steps.csv)

实物装好后能怎样活动，可对照[实拍图册（见文字索引）](VideoMechanisms.md)和[逐组说明](VideoMechanisms.md)。其中[颈部侧倾与转头](VideoMechanisms.md#K04)、[传感器升起](VideoMechanisms.md#K07)、[透明舱盖后翻](VideoMechanisms.md#K13)及[开胸与滑舱](VideoMechanisms.md#K15)分别列出画面依据、工程现状与待测项。新增姿态不计入本页已通过的检查。

按零件或步骤进入[实拍查询](../../observations/video/index.html)。归位时可对照[侧甲与后盖](VideoMechanisms.md#K18)、[顶盖错台](VideoMechanisms.md#K19)和[头颈接合](VideoMechanisms.md#K21)。全展开从[胸门 K23](VideoMechanisms.md#K23)读起，重点看[背部下片与弧罩](VideoMechanisms.md#K25)、[天线前移](VideoMechanisms.md#K30)和[两颊与下巴](VideoMechanisms.md#K33)。原分册保留说明书装配顺序。

如果拿到的是松散的试件，先看[从散件装到开包状态](Mechanisms.md#从散件装到开包状态)。A01、A02、F01、C01、M01、M07、M24、M25 共八个入口各自提供「散件预装」。[预装表](../../engineering/assembly/Preparation.csv)中的 reference 表示所借用的原动作，anchor 表示接下来的原步骤。

如果同一套实物已经装好，打开[三套 → 合体](../../../../release/index.html#merge)或[合体 → 三套](../../../../release/index.html#split)。先看[组件交接说明](Mechanisms.md#一套零件换装)，再按换装页的序号操作。确认装入位置时可查[各组所用原册动作](../../engineering/assembly/Changeover.csv)。

## 按要装的形态选一册

**做合体可直接从第四册开始。** 已组好的独立形态要先拆回可换装的子件。网页有从各完成形态开始的拆卸顺序。步骤号由项目按图中顺序编排。A、F、C 加零件号分别代表 `Armor_`、`Frame_`、`Cockpit_`。

| 分册 | 主要操作 | 装入 / 对象 | 安装动作 | 拆卸动作 |
| --- | --- | ---: | ---: | ---: |
| [外甲 A01–A17](../../engineering/assembly/Armor.md) | 夹入面柱，安装颊板和头炮，闭合头甲，组领甲并装到支柱 | 47 / 47 | 68 | 60 |
| [内构 F01–F12](../../engineering/assembly/Frame.md) | 立起中座，安装球头、缸套和支撑盘，夹入头架，锁入颈座 | 35 / 35 | 45 | 39 |
| [驾驶舱 C01–C13](../../engineering/assembly/Cockpit.md) | 装控制台和机鼻双钩，接机身及进气模块，装轮架，开门落座 | 40 / 41 | 59 | 53 |
| [合体 M01–M36](../../engineering/assembly/Combined.md) | 躯干、滑舱和胸甲，六缸、领甲和肩盘，重组头部，头颈锁合 | 111 / 111 | 185 | 173 |

驾驶舱的瞄准镜 `Cockpit_02_F` 在 C01 收起，到 M07 装回。预装舱盖 `Cockpit_02_E` 到 M08 移出。合体由 46 件外甲、34 件内构、31 件驾驶舱组成。M23 完成 73 件躯干，M35 完成 38 件头部，M36 对接。两支侧臂和整组头甲使用与外甲模式相同的网格。

## 装配与运动复核

四个工程共 234 个对象，包含 1 个隐藏备件。123 个实物实例共用 111 份母件。8,561 对装入件未检出体积重叠或表面相交。C04、M10、M20、M22 分别准备两个组件，其他步骤目标为一组。M20 只将前后梁装到右侧，另一侧先留在台面上，M21 再合拢。直接配合检查覆盖 86 类、共 289 处指定件对，另保留早期发现分离的 9 处专门复核。

| 模式 | 步骤 | 指定件对 | 独立运动范围 | 抽样位置 | 复核要点 |
| --- | ---: | ---: | ---: | ---: | --- |
| Armor | 17 | 54 | 73 | 8,122 | 后架扁轴、开槽销、侧臂、颊板、红柱、肩销与横梁 |
| Frame | 12 | 45 | 56 | 6,072 | 折叠中座、四支球头杆、主球窝、缸套、底脚、天线横销 |
| Cockpit | 13 | 50 | 68 | 8,681 | 舱盖、机鼻钩、双扉、进气护片、轮架倾转、轮轴 |
| Combined | 36 | 140 | 213 | 25,386 | 斜架、胸门、导轨、活动缸、肩盘、头甲和颈座 |
| 合计 | 78 | 289 | 410 | 48,261 | 每段核对移动件、固定件、方向与行程 |

网页安装动作与独立运动检查的计数不同。一个动作可以同时驱动多件，也可以只采用某段行程的一部分。开槽销还会单独测试让位和回弹。拆卸顺序跳过 32 个回到原位的演示动作。**换位** 表示拿起已脱开的子件或换工作位置，换手过程没有连续模拟。

[组件分组](../../engineering/assembly/Groups.csv) · [直接配合](../../engineering/assembly/Interfaces.csv) · [按步骤查干涉](../../engineering/assembly/PairsByStep.csv) · [分离复核](../../engineering/assembly/Gaps.csv) · [抽样](../../engineering/assembly/Paths.csv) · [区间](../../engineering/assembly/Travel.csv) · [换位](../../engineering/assembly/Transfers.csv) · [回放](../../engineering/assembly/GuideCheck.csv)

说明书只展示外观、装配关系和操作方向。轴心、锁止结构和行程由模型推定。物理保持力、操作空间、打印误差和反复拆卸仍需实物验证。

<details>
<summary>修复前的设计排查记录 · 仅供回溯旧工程</summary>

以下为旧检查点的原始测量和修正依据。哈希前缀依次为 `1717f31b4ffd`、`26f8dd84b8e7`、`89f787444ad4`、`7402110d17a7`。表格文件已更新为当前结果，历史文字中的数字对应旧件。

## 修正先后

按对后续装配的影响排序。表中 A、F、C 分别代表 `Armor_`、`Frame_`、`Cockpit_`。如 [M04](../../engineering/assembly/Combined.md#M04) 是装配步骤，A24 是 `Armor_24`。步骤号由本项目编排。

| 优先处理的部位 | 依据和判断 | 修后应能完成的动作 |
| --- | --- | --- |
| **1 · 躯干和领甲承托** | [M01–M04](../../engineering/assembly/Combined.md#M01) 的球座无法独立取下，支臂下端穿入支柱，上端与机首斜架沿 Z 至少隔 **0.17473 BU**。[A16](../../engineering/assembly/Armor.md#A16) 的肩销与领甲内套沿 Y 至少隔 **0.6749 BU**。其他部位相交让整组通过了连通检查。 | 拆出活动球座、红支柱及侧缸，重建共轴销孔。按图先让位、再对孔、再复位，确认各承力点有直接支承。 |
| **2 · 两种形态的驾驶舱** | [C13](../../engineering/assembly/Cockpit.md#C13) 的 C17 底板缺可开的双扉，支柱穿进实心板。合体把同件翻到胸前，[M14](../../engineering/assembly/Combined.md#M14) 中它与控制台的交集占较小件 **91.61%**，而 [M08](../../engineering/assembly/Combined.md#M08) 的滑舱已在侧壁内卡住。 | 校正底板方向，做双扉和支柱插孔。合体先调滑轨及锁扣，再调胸门铰轴与内腔。两种姿态共用同一块底板。 |
| **3 · 头骨架、面部和炮座** | [A01](../../engineering/assembly/Armor.md#A01) 需要拆成两半的骨架目前是一个对象。[M24–M26](../../engineering/assembly/Combined.md#M24) 的传感器穿入骨架，颚架几乎整个落在面部内构里。[M30](../../engineering/assembly/Combined.md#M30) 两炮与相应内框至少隔 **0.06772 BU**，到装炮罩时才出现重叠。 | 实现两半夹装、传感器落座、颊板翻转与异形炮座。先验证内构能独立固定炮管，再加外甲。 |
| **4 · 活塞、肩盘和头颈** | [F03–F06](../../engineering/assembly/Frame.md#F03) 与 [M16–M23](../../engineering/assembly/Combined.md#M16) 存在不同杆缸配对，两形态各六组都相交。肩销短端半径比盘孔大 0.020 BU，长端也穿入纵梁。两种头颈接合都有实体交叠。 | 同号杆统一几何，通过插入深度调姿。贯通缸孔、轮轴孔与肩盘孔，单测行程，再装成总成验证限位、锁定和拔出。 |
| **5 · 外天线与薄件** | [M35](../../engineering/assembly/Combined.md#M35) 两组外翼和内芯各重叠约 **84.5%**。反光箔、仪表贴和浮字另有埋入或开放接缝。 | 外翼开槽并核对定位键。将贴花与结构实体分开处理，检查薄壁和接缝后再评估打印。 |

**合体的 231 对重叠集中在子组件内部。** M01–M23 组装的 64 件躯干内部有 142 对，M24–M35 组装的 34 件头部内部有 86 对，M36 两者相接新增 3 对。按来源分，103 对跨套，外甲与内构 49 对，外甲与驾驶舱 20 对，内构与驾驶舱 34 对。这两个分法统计的是同一批件对。

**同号件还需核对是否真能换装。** [逐件测量](../../engineering/print/Parts.csv)中有 22 个合体实例的凸包体积相对独立版变化超过 0.1%，包括 F03_A 约 +90.2%、F09 约 +170.1%、A01_D 约 −54.1%。平移旋转不会改变体积。可能原因有多个活动子件并成同一对象、按目标姿态改写形状、增减了支撑结构。先拆分能相对运动的部分，再比较相同母件。体积相近也不能证明两个网格一致。

## 装入路径抽查

[路径表](../../engineering/assembly/Paths.csv)共 **11 段、135 条采样记录**。每次只比较本段移动件与指定固定件，组内原有的重叠在[静态表](../../engineering/assembly/PairsByStep.csv)另查。下表的方向、转轴、位移和角度是根据模型及图中动作设置的试算条件。说明书没有给出这些数值。向下装入时，从上方偏移量逐渐减到 0。

| 步骤 | 试算条件 | 结果 |
| --- | --- | --- |
| [A17](../../engineering/assembly/Armor.md#A17) / [F12](../../engineering/assembly/Frame.md#F12) / [M36](../../engineering/assembly/Combined.md#M36) | 保留各自头部姿态，整头在成套底部上方沿世界 Z 从 +1.50 BU 下移，各 14 点。 | 外甲距终态 0.25 BU 未命中，0.20 BU 时后盖与颈柱相交。内构和合体均在 0.40 BU 未命中，0.30 BU 时两侧头架与 F15 相交。到位后两者又都碰到 F14。 |
| [C12](../../engineering/assembly/Cockpit.md#C12) / [C13](../../engineering/assembly/Cockpit.md#C13) | 以穿过 (0, 0.48, 0.825) 的 X 轴为估计转轴。使轮轴至支柱顶块连线竖直，约 +28.75°，竖插 6 点，后倾回终态 7 点。随后将整机身从上方落到轮架，14 点。 | 竖插到距底 0.02 BU 时已撞底盘，后倾 7 点均有重叠。机身下降距终态 0.20 BU 时 C17 碰 C23。当前网格没有可开的双扉，后者反映现有实心板的阻挡。 |
| [M08](../../engineering/assembly/Combined.md#M08) | C02_A/B/F 和 C09 一起沿 −Y 拉出 0–0.60 BU，固定两壁和 C14，9 点。 | 9 点均碰两片侧壁，单侧交集由约 0.00364 增至 0.01722 BU³。还需实测滑轨是否带斜度。 |
| [M14](../../engineering/assembly/Combined.md#M14) | 按 C17 顶销推定 X 轴过 (0, −2.814, 4.377)，从 −90° 到 0° 每 5° 一点。固定 M12 及 A28、A34，省略尚未合拢的两侧盖和护栏。 | 19 点均碰 A28。打开时还碰 A34，闭合时与 8 件重叠，最大一对是 C17 与 C02_B。 |
| [M23](../../engineering/assembly/Combined.md#M23) | 已预装的每侧肩销和圆盘一起从外向内插入 M21，沿 X 左右镜像，各 12 点。 | 左右均在外移 0.30 BU 未命中，0.20 BU 时长端与纵梁相交，终态仍相交。短端入盘另见 [M22](../../engineering/assembly/Combined.md#M22) 和[原肩盘抽样](../../engineering/print/Motion.csv)。 |
| [M35](../../engineering/assembly/Combined.md#M35) | 将 M34 的 5 件整体从头部局部 −Y 方向向 M33 推入，保持 9.5° 俯角，14 点。 | 距终态 0.60 BU 未命中，0.50 BU 时已有 3 对，终态 16 对。A13 与 F09 在余 0.10 BU 时交集比终态还大。 |

**结果边界。** 同一段相邻样点之间仍可能发生碰撞。不同段可能共用一个端点。表中的首个命中样点不能当作精确碰撞位置。未验证全部装配动作的连续路径、柔性卡扣的弹性让位、摩擦保持力或实物公差。独立舱盖另有[原抽样](../../engineering/print/Motion.csv)，C02_E 与 C02_D 在 19 个开合姿态均重叠。

</details>

## 如何查件和更新

1. 先从分册打开对应步骤的 PDF。图上清楚画出的顺序和方向优先。字母后缀、接口尺寸和隐藏结构是项目标注或推定。外甲第 13 页前横梁标号重复，本文依[清单与外形](../../engineering/assembly/Armor.md#A16)采用 31，后梁用 27。
2. 在 [Steps.csv](../../engineering/assembly/Steps.csv) 按 `parts` 搜完整 `part_id`。每个装配的已装实例仅登记一次。`join` 引用本步合入的前序组件，以空格分隔。空白表示新开一组。只有合并动作的步骤可不增加新件，例如 M36 将 M23 与 M35 对接。暂拆、翻转、换向和回装以文字为准。
3. 在 [PairsByStep.csv](../../engineering/assembly/PairsByStep.csv) 按 `mode`、`step` 或 `a/b` 筛选。`step_a/b` 是两件的登记步骤，`step` 是它们第一次归入同一组件的步骤。数据取最终姿态回溯，不能据此判断装到一半时哪一刻第一次接触。例子是 C17 在 M13 登记，C02_B 在 M07 登记，两者第一次同属一个组件是在 M14。
4. 在 [Paths.csv](../../engineering/assembly/Paths.csv) 看 `offset` 和 `unit`，`hit_count` 为当前样点超过阈值的跨组件对数，`max_pair_BU3` 是最大单对体积。末列按“移动件/固定件 交集体积”列出全部命中。[Gaps.csv](../../engineering/assembly/Gaps.csv) 另查 9 组原先疑似漏接的部件。`gap_BU` 是实体间最小净距，`near` 判断是否在 0.002 BU 内。将 `axis` 归一化后投影所有原始顶点，第二件的最小投影减第一件的最大投影若为正，即可证明分离。该差值只是距离下界，结果为零不能证明接触。
5. 修改零件后同时复测独立版和合体版。记录步骤、两件 ID、原图页、修改前后交集或净距、装入和拆出结果、工程哈希及剩余疑点。对象拆分时同步维护清单、步骤表和脚本中的路径分组。

### 数值口径与复算

分步干涉表沿用[打印检查](../../engineering/print/README.md)的闭壳布尔方法。只统计可用闭壳交集大于 10⁻⁶ BU³ 的件对，`pct_smaller` 以较小件参与计算的体积为分母。`surface_review` 只代表表面检测命中，可能只是接触。开口、疑似自交等异常网格岛从体积计算中排除，可能漏检。装饰件的重叠、压配和不可接受的硬干涉仍须逐对区分。交集体积不能直接换算成扩孔量。

按[尺寸基准](Dimensions.md)，名义 200 mm 时 1 BU 约 20.62924 mm。文中长度和体积均来自当前模型，不能当作实测尺寸。[工艺配置](../../../../configs/manufacturing.json)中的 `null` 表示待标定。打印前还需验证壁厚、轴孔补偿和装拆后的保持力。每件的网格检查见[逐件报告](../../engineering/print/Parts.csv)。

重建后按[打印检查的重跑说明](../../engineering/print/README.md#重跑)顺次生成报告。[装配复核](../../../../scripts/assembly_review.py)覆盖步骤分组、近邻和抽样，[运动检查](../../../../scripts/motion_check.py)写入 `Travel.csv`。接着做止挡、支撑、成组试拔、换位、回放与接口剖面检查。最后用 `scripts/prepare_kit.py` 同步生成散件预装和进出空间记录。调整任一步骤、姿态或安装提示后，刷新相应报告和网页。分册文字与实物试验记录单独维护。
