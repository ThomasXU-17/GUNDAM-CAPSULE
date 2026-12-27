# RX-78-2 胸像装配与联动实拍对照

> **GitHub 公开版**　[221 条实拍记录](../../observations/video/Timecodes.md)包含作者、原视频链接、时间码和零基帧号。第三方实拍图片及截图图册仅在本地保存。可直接查询标注、步骤和研究记录。导出含实拍的原图包或重新逐图核验前，需要在清单指定位置备齐哈希一致的图片。

[离线查图](../../observations/video/index.html) · [查询说明与 JSON](../../observations/video/Query.md) · [装配总表](Assembly.md) · [双向动作表](../../engineering/assembly/Actions.csv) · [颈部俯仰](NeckPitch.md) · [图册 PDF（见文字索引）](VideoMechanisms.md) · [附录 C 分项进展与缺口](../../observations/video/AppendixC.md) · [216 张截图索引](../../observations/video/Frames.csv) · [复测记录表](../../observations/video/Retest.csv)

本册把说明书的装配动作和实物装好后的玩法分开。优先补传感器升降、驾驶员分件和颈部侧倾／转头。胸门与滑舱保留两次独立操作，透明盖换装单列。

三套成品要先拆回可换装的子件。M01–M06 以机首夹持颈球座，M07–M14 将机腹底板改作胸门，M15–M23 重配六缸并将两只支撑盘移到肩部。M24–M35 另组头部，M36 头颈锁合后再试成品动作。 [查看三套换装](Mechanisms.md#一套零件换装) · [对照合体分册](../../engineering/assembly/Combined.md#M01)

## 从实物问题定位到模型

**新增两条来源**　[小红书 V3](https://xhslink.com/o/3o070c41sbW) 的重点是合盖、保持和换装。[哔哩哔哩 V4](https://b23.tv/QiZ4TpH) 的重点是全开过程。K17–K22 收录 V3 的 36 帧，K23–K36 收录 V4 的 84 帧。K01–K16 和原图册页码保持不变。

| 建模时要查什么 | 实物证据 | 先比较哪些部位 |
| --- | --- | --- |
| 顶盖为何压不平 | [K19 特写](../../observations/video/index.html#card=K19) · [K31 开盖](../../observations/video/index.html#card=K31) | F13 后端是否落槽、前窗是否已让位、顶盖轴是否等深。另查 [T03](MaskSpine.md#T03) |
| 侧甲合拢后仍弹开 | [K10](#K10) · [K18 关盖](#K18) · [K27](#K27) · [K28](#K28) | 先收侧甲再合后盖，分别记录手压和松手的缝。另查 [T04](MaskSpine.md#T04) |
| 颈部松动在哪里 | [K20 杆端](#K20) · [K21 整头](#K21) | 以 F15 是否留在身架上区分头架离座、主球脱开和 F17 单杆脱出 |
| 背面需要拆几个活动件 | [K06](#K06) · [K25](#K25) · [K26](#K26) | 下方长片先动，上方弧罩另动。带纹圆筒作参照。外壳归属待核 |
| 胸门能否自动拉舱 | [K15](#K15) · [K23](#K23) · [K24](#K24) | 门先开，手换位后才拉舱。分开控制门角与滑座。另见 [K22 换盖](#K22) |
| 全开后怎样验形 | [K35](#K35) · [K36](#K36) | 先使眼窗与格栅居中，再核侧面前伸、后盖与领框净距及底座支撑 |

**查图方法**　先按完整实例号和“主体”查动作，再切到“参照”找邻件扫过的位置，最后用整组关联查配合件。例见 [A02_B 顶盖](../../observations/video/index.html#part=A02_B&role=focus)、[M24 装配](../../observations/video/index.html#step=M24)、[V4 后背弧罩](../../observations/video/index.html#card=K26)。画面有遮挡时，标注会列候选件，详见[逐帧字段](../../observations/video/Details.csv)。查询结果中的同组前后图可能跨越剪辑点。

## 全开顺序与复位

| V4 时间 | 画面顺序 | 建模时保留的区别 |
| --- | --- | --- |
| 00:00–00:06 | [掀胸门](#K23) → [拉滑舱](#K24) | 同一操作段分成两个输入。C17 的两片小扉未单独展开 |
| 00:06–00:10 | [背部下片](#K25) → [上弧罩](#K26) | 只拍清一侧。中央散热片、内筒与红柱单独作参照 |
| 00:10–00:14 | [后脑盖](#K27) → [侧甲](#K28) | V3 复位顺序相反，见 K18。活动臂末端是否二次转动待核 |
| 00:14–00:22 | [额部起手](#K29) → [外翼前移](#K30) | 口播说明操作把握不足，保留部分拔出与可动连接两种解释 |
| 00:22–00:28 | [顶盖和前窗](#K31) → [炮罩](#K32) | V1 先开顶盖再动额组，V4 的先后不同。不能据此设置强制互锁 |
| 00:28–00:33 | [颊板外摆](#K33) → [中央下翻](#K34) | 两侧大甲已让位，眼窗和面部内构留在原处 |
| 00:33–00:51 | [头部特写](#K35) → [整机转台](#K36) | 转台只用于对轮廓和层次，不能据此推算头颈偏航角 |

**建议的复位试验**　先回正头颈，把滑舱推到底后关门。头部先避开相邻件，再分段合上颊板、抬下巴、复位炮罩及额组。确保传感器回到低位后合顶盖。侧甲先收好，后盖最后闭合。背部试先收弧罩，再收长片。V4 没有展示完整回程，除 V3 拍到的局部归位和说明书已有步骤外，其余均待测。

## 先看哪些动作

| 顺序 | 图组 | 建模建议 |
| --- | --- | --- |
| 先核对分件 | K07–08、K14 | 先复现 F13 的低位与升起位，核查驾驶员能否从座椅独立取出。这两处会改变分件边界或连接方式。 |
| 再补运动 | K01–04、K13、K15 | 以俯仰和开胸为基线，先复测现有装配，再逐轴试侧倾、偏航和舱盖越过竖直后的路径。 |
| 最后确认支点 | K05–06、K09–12、K16 | 补拍翻片、炮罩和支架根部。分别记录接触、松脱和回弹。透明盖换装另建副本，保留标准合体。 |

**资料范围**　对照 v0.3.0 的 78 步装配表、123 个实例和本地新增的颈部俯仰方案。V1、V2 主要依据画面与字幕，V3、V4 还核对了关键时段口播。各组“现有工程”保留编写时的步骤、零件与装配角。装配基线可用 `git show v0.3.0:references/assembly/Actions.csv` 复查。文稿提交只定位原文，数字试验另附所测版本。截图间可能换机位或剪切，画面上的角度不能直接当作关节行程。[v0.3.2 面柱专项](MaskSpine.md) 已在数字模型上复核 T03、T04 的部分动作。各段结果和未测范围见[复测表](../../observations/video/Retest.csv)，尚无实物验证。

## 影像来源与读法

| 来源 | 作者与原笔记 | 时长 | 画幅 |
| --- | --- | --- | --- |
| V1 | [IUA蕉蕉 · 根本没有这样的扭蛋！万代3合1元祖胸像扭蛋](https://xhslink.com/o/A7R7KaOh9nW) | 03:54.000 | 720 × 1280 |
| V2 | [爱丽的爸爸 · 三位一体！解体匠蛋？最强元祖高达胸像参上！](https://xhslink.com/o/tGRWanatmy) | 08:04.833 | 1280 × 720 |
| V3 | [SaL1vA · 实物素质如何？元祖胸像扭蛋简评&注意事项](https://xhslink.com/o/3o070c41sbW) | 03:10.200 | 1280 × 720 |
| V4 | [异元喵模玩社 · 元祖高达 胸像的 全舱门展开 模式](https://www.bilibili.com/video/BV1nEpv64EUi/) | 00:51.133 | 852 × 480 |

V1、V2、V4 每秒 30 帧，V3 每秒 60 帧。首帧为 0，按画面时长计时。文件名末五位是源帧号。截图保留原画幅与署名。 V4 取自公开的 480p 版本。手指覆盖、运动模糊和剪辑过渡都可能隐藏转轴，特写中未能确认的零件仅列作候选。

步骤号在分册栏，A／F／C／M 分别对应外甲、内构、驾驶舱、合体。零件栏 A、F、C 对应 Armor_、Frame_、Cockpit_，L／R 按机体方向。模型向前为 −Y，向上为 +Z。图组所列为定位件和相邻检查件，未必都在该帧中可见或移动。点击截图可看原尺寸。

## 图组目录

| 图组 | 状态 | 主题 | 对应步骤 | 图册页 |
| --- | --- | --- | --- | --- |
| [K01](#K01) | 合体装配 | 颈座扣入主球，再接四缸下销 | [M16–M19](../../engineering/assembly/Combined.md#M16)　[M20–M23](../../engineering/assembly/Combined.md#M20) | 2 |
| [K02](#K02) | 内构与合体 | 两种形态的后缸支点不同 | [F03–F06](../../engineering/assembly/Frame.md#F03)　[F12](../../engineering/assembly/Frame.md#F12)　[M16–M19](../../engineering/assembly/Combined.md#M16) | 3 |
| [K03](#K03) | 内构与合体 | 俯仰时，跟踪下巴和前后杆 | [F06](../../engineering/assembly/Frame.md#F06)　[F12](../../engineering/assembly/Frame.md#F12)　[M18–M19](../../engineering/assembly/Combined.md#M18)　[M36](../../engineering/assembly/Combined.md#M36) | 4 |
| [K04](#K04) | 合体成品 | 侧倾和转头要分开验证 | [M15](../../engineering/assembly/Combined.md#M15)　[M18–M19](../../engineering/assembly/Combined.md#M18)　[M36](../../engineering/assembly/Combined.md#M36) | 5 |
| [K05](#K05) | 外甲与合体 | 半成品能摆动，合体后再查约束 | [A10–A12](../../engineering/assembly/Armor.md#A10)　[M01–M06](../../engineering/assembly/Combined.md#M01)　[M09](../../engineering/assembly/Combined.md#M09) | 6 |
| [K06](#K06) | 内构与合体 | 肩盘后方还有小翻片 | [F01](../../engineering/assembly/Frame.md#F01)　[F03](../../engineering/assembly/Frame.md#F03)　[M01](../../engineering/assembly/Combined.md#M01)　[M20–M23](../../engineering/assembly/Combined.md#M20) | 7 |
| [K07](#K07) | 内构与合体 | 传感器装入后还能升起 | [F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35) | 8 |
| [K08](#K08) | 合体成品 | 分开处理顶盖、前额盖和传感器 | [A01](../../engineering/assembly/Armor.md#A01)　[F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35) | 9 |
| [K09](#K09) | 外甲与合体 | 外天线与炮罩各有操作位置 | [A07–A09](../../engineering/assembly/Armor.md#A07)　[M28–M30](../../engineering/assembly/Combined.md#M28)　[M33–M35](../../engineering/assembly/Combined.md#M33) | 10 |
| [K10](#K10) | 外甲与合体 | 后盖下翻，侧甲向外让位 | [A02](../../engineering/assembly/Armor.md#A02)　[A06](../../engineering/assembly/Armor.md#A06)　[M31–M32](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36) | 11 |
| [K11](#K11) | 外甲与合体 | 颊板外摆，下巴翻离面部 | [A03–A04](../../engineering/assembly/Armor.md#A03)　[M25–M27](../../engineering/assembly/Combined.md#M25)　[M36](../../engineering/assembly/Combined.md#M36) | 12 |
| [K12](#K12) | 独立驾驶舱 | 独立机体能相对底座低头 | [C06](../../engineering/assembly/Cockpit.md#C06)　[C10–C13](../../engineering/assembly/Cockpit.md#C10) | 13 |
| [K13](#K13) | 独立驾驶舱 | 透明舱盖越过竖直位置 | [C01](../../engineering/assembly/Cockpit.md#C01)　[C02](../../engineering/assembly/Cockpit.md#C02)　[C13](../../engineering/assembly/Cockpit.md#C13)　[M07–M08](../../engineering/assembly/Combined.md#M07) | 14 |
| [K14](#K14) | 独立与换装 | 座椅留在舱内，驾驶员可取出 | [C01–C02](../../engineering/assembly/Cockpit.md#C01)　[M07–M08](../../engineering/assembly/Combined.md#M07) | 15 |
| [K15](#K15) | 标准合体 | 先掀胸门，再沿导轨抽出座舱 | [M07–M11](../../engineering/assembly/Combined.md#M07)　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36) | 16 |
| [K16](#K16) | 非标准示例 | 透明盖与轮架属于可选换装 | [C11–C13](../../engineering/assembly/Cockpit.md#C11)　[M08](../../engineering/assembly/Combined.md#M08)　[M13](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36) | 17 |
| [K17](#K17) | 合体选装 | 保留半边外甲的展示姿态 | [M24](../../engineering/assembly/Combined.md#M24)　[M26–M27](../../engineering/assembly/Combined.md#M26)　[M32–M36](../../engineering/assembly/Combined.md#M32) | 18 |
| [K18](#K18) | 合体复位 | 归位时先收侧甲，再关后盖 | [M25](../../engineering/assembly/Combined.md#M25)　[M31–M32](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36) | 19 |
| [K19](#K19) | 合体复位 | 顶盖错台先查传感器后端 | [F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35) | 20 |
| [K20](#K20) | 合体去头 | 颈杆脱出先定位失效端 | [F04–F06](../../engineering/assembly/Frame.md#F04)　[M17–M19](../../engineering/assembly/Combined.md#M17)　[M36](../../engineering/assembly/Combined.md#M36) | 21 |
| [K21](#K21) | 头身对接 | 整头脱落与颈杆脱球分开查 | [F12](../../engineering/assembly/Frame.md#F12)　[M18](../../engineering/assembly/Combined.md#M18)　[M29](../../engineering/assembly/Combined.md#M29)　[M35–M36](../../engineering/assembly/Combined.md#M35) | 22 |
| [K22](#K22) | 合体选装 | 换透明盖时核对瞄准镜去向 | [C01](../../engineering/assembly/Cockpit.md#C01)　[M07–M08](../../engineering/assembly/Combined.md#M07)　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36) | 23 |
| [K23](#K23) | 标准合体 | 从胸门下沿起手，绕上沿掀开 | [M13–M14](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36) | 24 |
| [K24](#K24) | 标准合体 | 手换到座部，滑舱沿中线前移 | [M07–M11](../../engineering/assembly/Combined.md#M07)　[M36](../../engineering/assembly/Combined.md#M36) | 25 |
| [K25](#K25) | 合体成品 | 背部先拨下方长片 | [F01](../../engineering/assembly/Frame.md#F01)　[M01](../../engineering/assembly/Combined.md#M01)　[M03](../../engineering/assembly/Combined.md#M03)　[M20–M23](../../engineering/assembly/Combined.md#M20) | 26 |
| [K26](#K26) | 合体成品 | 背部再翻弧罩，露出带纹圆筒 | [F01](../../engineering/assembly/Frame.md#F01)　[M01](../../engineering/assembly/Combined.md#M01)　[M03](../../engineering/assembly/Combined.md#M03)　[M20–M23](../../engineering/assembly/Combined.md#M20) | 27 |
| [K27](#K27) | 合体成品 | 后脑白盖下翻，内部双框留位 | [A02](../../engineering/assembly/Armor.md#A02)　[M25](../../engineering/assembly/Combined.md#M25)　[M31–M32](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36) | 28 |
| [K28](#K28) | 合体成品 | 侧甲前缘先离开，耳部逐步露出 | [A06](../../engineering/assembly/Armor.md#A06)　[M25](../../engineering/assembly/Combined.md#M25)　[M31–M33](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36) | 29 |
| [K29](#K29) | 合体成品 | 额部起手时，先看眉檐下方的缝 | [A08–A09](../../engineering/assembly/Armor.md#A08)　[M27–M29](../../engineering/assembly/Combined.md#M27)　[M34–M35](../../engineering/assembly/Combined.md#M34) | 30 |
| [K30](#K30) | 合体成品 | 外天线前移后露出内层双翼 | [A08–A09](../../engineering/assembly/Armor.md#A08)　[M28–M29](../../engineering/assembly/Combined.md#M28)　[M34–M35](../../engineering/assembly/Combined.md#M34) | 31 |
| [K31](#K31) | 合体成品 | 顶盖后翻后，前窗再向前放低 | [F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35) | 32 |
| [K32](#K32) | 合体成品 | 白炮罩翻起，炮管仍留在头架 | [A05](../../engineering/assembly/Armor.md#A05)　[A07](../../engineering/assembly/Armor.md#A07)　[M30](../../engineering/assembly/Combined.md#M30)　[M33](../../engineering/assembly/Combined.md#M33)　[M35](../../engineering/assembly/Combined.md#M35) | 33 |
| [K33](#K33) | 合体成品 | 侧甲已让开，再展开面颊窄板 | [A03–A04](../../engineering/assembly/Armor.md#A03)　[M26–M27](../../engineering/assembly/Combined.md#M26)　[M32](../../engineering/assembly/Combined.md#M32)　[M36](../../engineering/assembly/Combined.md#M36) | 34 |
| [K34](#K34) | 合体成品 | 白面罩随红下巴翻到颈前 | [A03–A04](../../engineering/assembly/Armor.md#A03)　[M25–M27](../../engineering/assembly/Combined.md#M25)　[M36](../../engineering/assembly/Combined.md#M36) | 35 |
| [K35](#K35) | 合体全开 | 全开近景核对面部前后层次 | [M25–M30](../../engineering/assembly/Combined.md#M25)　[M32–M36](../../engineering/assembly/Combined.md#M32) | 36 |
| [K36](#K36) | 合体全开 | 全开转台检查门、头甲与底座 | [M08](../../engineering/assembly/Combined.md#M08)　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M19](../../engineering/assembly/Combined.md#M19)　[M21–M24](../../engineering/assembly/Combined.md#M21)　[M32–M36](../../engineering/assembly/Combined.md#M32) | 37 |

[颈部取点与支点表](#neck) · [建模复测顺序](#checks)

<a id="K01"></a>

## K01　颈座扣入主球，再接四缸下销

[按组查图与复测](../../observations/video/index.html#card=K01) · [图册第 2 页（见文字索引）](VideoMechanisms.md)

**合体装配**　[M16–M19](../../engineering/assembly/Combined.md#M16)　[M20–M23](../../engineering/assembly/Combined.md#M20)<br>
**定位件**　`F03_Neck` `F15` `F17_Front_L/R` `F17_Rear_L/R` `F18_L/R` `F19` `F20` `F16_L/R` `F21_L/R` `F01_L/R`

**实拍**　以蓝灰色球头为参照。灰色颈座带着悬空的银杆从上方落下，随后镜头切到侧面，手把红缸套到斜向后下的银杆上。下排另见底部支撑、黄色领框和肩盘。本段有跳剪，不能靠镜头先后排定六只缸的安装顺序。

| [V1 02:58.933](../../observations/video/Timecodes.md#v1_05368) | [V1 02:59.167](../../observations/video/Timecodes.md#v1_05375) | [V1 02:59.367](../../observations/video/Timecodes.md#v1_05381) | [V1 02:59.700](../../observations/video/Timecodes.md#v1_05391) |
| --- | --- | --- | --- |
| [V1 02:58.933 球座外露](../../observations/video/Timecodes.md#v1_05368) | [V1 02:59.167 杆随颈座下落](../../observations/video/Timecodes.md#v1_05375) | [V1 02:59.367 主球窝向下压](../../observations/video/Timecodes.md#v1_05381) | [V1 02:59.700 侧面套入后缸](../../observations/video/Timecodes.md#v1_05391) |
| 球座外露 | 杆随颈座下落 | 主球窝向下压 | 侧面套入后缸 |

| [V1 03:00.100](../../observations/video/Timecodes.md#v1_05403) | [V1 03:00.700](../../observations/video/Timecodes.md#v1_05421) | [V1 03:00.900](../../observations/video/Timecodes.md#v1_05427) |
| --- | --- | --- |
| [V1 03:00.100 从下方接支撑](../../observations/video/Timecodes.md#v1_05403) | [V1 03:00.700 黄领框靠近](../../observations/video/Timecodes.md#v1_05421) | [V1 03:00.900 圆盘移到肩侧](../../observations/video/Timecodes.md#v1_05427) |
| 从下方接支撑 | 黄领框靠近 | 圆盘移到肩侧 |

**现有工程**　历史工程记录（v0.3.0 合体装配表）。按 M16 先把两套 F16／F21 接到下部。M17 把四个 F17 球头压入 F15，M18 将中央窝扣在 F03_Neck。M19 分侧处理后缸和前缸，先沿杆套入，再把端销摆入孔。M20–M23 收领框、接肩盘。

**建模与复测**　保留颈座下方的摆杆空间。逐侧复演 M19，记录前缸经过侧盖下沿时的最小间隙。验证侧盖能暂抬、下销可对孔、回盖后杆身不受侧压。不要把肩盘当成颈杆支点。

<a id="K02"></a>

## K02　两种形态的后缸支点不同

[按组查图与复测](../../observations/video/index.html#card=K02) · [图册第 3 页（见文字索引）](VideoMechanisms.md)

**内构与合体**　[F03–F06](../../engineering/assembly/Frame.md#F03)　[F12](../../engineering/assembly/Frame.md#F12)　[M16–M19](../../engineering/assembly/Combined.md#M16)<br>
**定位件**　`F03_B` `F03_C` `F15` `F16_L/R` `F17_Front_L/R` `F17_Rear_L/R` `F18_L/R` `F19` `F20` `F21_L/R` `F21_Foot_L/R` `F01_L/R` `C07` `C08` `A08_L/R` `C01`

**实拍**　独立内构的圆盘能被手单独带动。看盘面相对红缸的夹角和银杆外露段。第二段中手反复调整杆与缸的相对位置，字幕还提到脱出。画面能提示检查搭接长度，无法确定是球头、套筒还是端销先松脱。

| [V1 01:11.367](../../observations/video/Timecodes.md#v1_02141) | [V1 01:11.633](../../observations/video/Timecodes.md#v1_02149) | [V1 01:13.267](../../observations/video/Timecodes.md#v1_02198) |
| --- | --- | --- |
| [V1 01:11.367 捏住支撑盘](../../observations/video/Timecodes.md#v1_02141) | [V1 01:11.633 带动后缸外摆](../../observations/video/Timecodes.md#v1_02149) | [V1 01:13.267 观察银杆外露段](../../observations/video/Timecodes.md#v1_02198) |
| 捏住支撑盘 | 带动后缸外摆 | 观察银杆外露段 |

| [V2 04:42.467](../../observations/video/Timecodes.md#v2_08474) | [V2 04:44.600](../../observations/video/Timecodes.md#v2_08538) |
| --- | --- |
| [V2 04:42.467 观察银杆露出段](../../observations/video/Timecodes.md#v2_08474) | [V2 04:44.600 握住缸身调整位置](../../observations/video/Timecodes.md#v2_08538) |
| 观察银杆露出段 | 握住缸身调整位置 |

**现有工程**　历史工程记录（v0.3.0 内构与合体装配表）。按机体左、右顺序，内构前杆接 F19／F20，落在 F03_C／B，后杆经 F21 接 F21_Foot 和圆盘。合体前杆仍用 F19／F20，改落 C08／C07，后杆换 F18，落在 F03_C／B。另两根 F16 由配 F18 改配 F21，接 A08 和 C01。

**建模与复测**　每种形态单独存四组上球心、下销轴线及有效套深。独立内构先摆动一侧支撑盘，再让头架俯仰。合体 F01 已改作肩盘。逐支检查最短重叠量、压到底的余量和端销是否出孔。画面没有证明六缸由同一输入驱动。

<a id="K03"></a>

## K03　俯仰时，跟踪下巴和前后杆

[按组查图与复测](../../observations/video/index.html#card=K03) · [图册第 4 页（见文字索引）](VideoMechanisms.md)

**内构与合体**　[F06](../../engineering/assembly/Frame.md#F06)　[F12](../../engineering/assembly/Frame.md#F12)　[M18–M19](../../engineering/assembly/Combined.md#M18)　[M36](../../engineering/assembly/Combined.md#M36)<br>
**定位件**　`F03_Neck` `F15` `F17_Front_L/R` `F17_Rear_L/R` `F19` `F20` `F18_L/R` `F21_L/R` `F06` `C05` `C06`

**实拍**　上排内构可见银杆进出红缸。下排以黄色领框和蓝色前缘为参照，红下巴与领口的距离先增后减，头部随之抬起、压低。相机与手都在动，不能从投影长度直接反推缸的毫米行程。

| [V1 01:15.533](../../observations/video/Timecodes.md#v1_02266) | [V1 01:15.967](../../observations/video/Timecodes.md#v1_02279) | [V1 01:16.633](../../observations/video/Timecodes.md#v1_02299) |
| --- | --- | --- |
| [V1 01:15.533 内构侧视](../../observations/video/Timecodes.md#v1_02266) | [V1 01:15.967 下巴稍向上抬](../../observations/video/Timecodes.md#v1_02279) | [V1 01:16.633 下巴重新压低](../../observations/video/Timecodes.md#v1_02299) |
| 内构侧视 | 下巴稍向上抬 | 下巴重新压低 |

| [V1 03:15.500](../../observations/video/Timecodes.md#v1_05865) | [V1 03:15.900](../../observations/video/Timecodes.md#v1_05877) | [V1 03:16.500](../../observations/video/Timecodes.md#v1_05895) |
| --- | --- | --- |
| [V1 03:15.500 下巴近领口](../../observations/video/Timecodes.md#v1_05865) | [V1 03:15.900 下巴离开领口](../../observations/video/Timecodes.md#v1_05877) | [V1 03:16.500 重新低头](../../observations/video/Timecodes.md#v1_05895) |
| 下巴近领口 | 下巴离开领口 | 重新低头 |

**现有工程**　历史工程记录（[v0.3.1 颈部俯仰专项](NeckPitch.md)，T01 单轴数字试验）。本地俯仰方案以 F03_Neck 主球心为中心，F15 带头架绕 X 轴转动。抬头时前杆伸、后杆缩，低头时相反。合体按工程的 −6°／+6° 输入，前杆分别为 +1.14／−1.13 mm，后杆为 −0.74／+0.80 mm。数值均相对中位。

**建模与复测**　分别在 Frame、Combined 做中位 → 抬头 → 中位 → 低头 → 中位。核对每根杆与筒同轴、下销未抽离。合体另查颈甲 C05／C06 是否刮筒身。先复现现有俯仰曲线，再加入下一页的自由度。

<a id="K04"></a>

## K04　侧倾和转头要分开验证

[按组查图与复测](../../observations/video/index.html#card=K04) · [图册第 5 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[M15](../../engineering/assembly/Combined.md#M15)　[M18–M19](../../engineering/assembly/Combined.md#M18)　[M36](../../engineering/assembly/Combined.md#M36)<br>
**定位件**　`F03_Neck` `F15` `F17_Front_L/R` `F17_Rear_L/R` `F18_L/R` `F19` `F20` `F06` `C05` `C06` `A18` `A01_D` `A31`

**实拍**　上排比较两炮口连线和黄色前梁，头部左右斜度反转。下排比较红下巴与颈前金色双杆的中线，左右颊板的可见宽度随之交换。两次手动操作支持侧倾和转头，未显示各轴是否独立或共用同一个球心。

| [V1 03:16.700](../../observations/video/Timecodes.md#v1_05901) | [V1 03:17.467](../../observations/video/Timecodes.md#v1_05924) | [V1 03:17.900](../../observations/video/Timecodes.md#v1_05937) |
| --- | --- | --- |
| [V1 03:16.700 炮口连线斜向一边](../../observations/video/Timecodes.md#v1_05901) | [V1 03:17.467 斜向另一边](../../observations/video/Timecodes.md#v1_05924) | [V1 03:17.900 仍可见侧倾](../../observations/video/Timecodes.md#v1_05937) |
| 炮口连线斜向一边 | 斜向另一边 | 仍可见侧倾 |

| [V1 03:18.133](../../observations/video/Timecodes.md#v1_05944) | [V1 03:18.833](../../observations/video/Timecodes.md#v1_05965) | [V1 03:19.500](../../observations/video/Timecodes.md#v1_05985) | [V1 03:19.833](../../observations/video/Timecodes.md#v1_05995) |
| --- | --- | --- | --- |
| [V1 03:18.133 下巴偏画面右](../../observations/video/Timecodes.md#v1_05944) | [V1 03:18.833 偏画面左](../../observations/video/Timecodes.md#v1_05965) | [V1 03:19.500 再转向画面右](../../observations/video/Timecodes.md#v1_05985) | [V1 03:19.833 接近中线](../../observations/video/Timecodes.md#v1_05995) |
| 下巴偏画面右 | 偏画面左 | 再转向画面右 | 接近中线 |

**现有工程**　历史工程记录（[v0.3.1 颈部俯仰专项](NeckPitch.md)，侧倾与偏航为拟议试验）。已有俯仰驱动只覆盖绕 X 轴的运动。可先在 F03_Neck 处分别试绕 Y 侧倾、绕 Z 偏航，逐杆求解新长度。若单轴下销无法在孔内保持同轴，应记录残差并检查真实关节，不能靠放宽球窝来消除误差。

**建模与复测**　固定黄色领框。先左右侧倾回中，再左右转头回中，最后叠加小幅俯仰。逐帧查下巴与前梁、后盖与后领、红缸与颈甲、球颈与止挡。任何一处先接触或脱扣都要记录姿态，暂不指定实物极限角。

[查看颈部取点、数值与支点配对](#neck) · [原图像素坐标](../../observations/video/NeckView.csv)

<a id="K05"></a>

## K05　半成品能摆动，合体后再查约束

[按组查图与复测](../../observations/video/index.html#card=K05) · [图册第 6 页（见文字索引）](VideoMechanisms.md)

**外甲与合体**　[A10–A12](../../engineering/assembly/Armor.md#A10)　[M01–M06](../../engineering/assembly/Combined.md#M01)　[M09](../../engineering/assembly/Combined.md#M09)<br>
**定位件**　`A05` `A11` `A11_Ram` `A24` `A25` `A08_L/R` `C22_L/R` `F03_B` `F03_C` `F03_Link_L/R` `C01` `C07` `C08`

**实拍**　上排用下方圆孔和斜架三角孔对照。手改变了未装底座的四边框架夹角，红柱同时改向。中排能看见异形孔与销。下排为独立外甲，作者指出红柱的活塞造型没有伸缩功能。镜头不支持把柱身当作伸缩驱动器。

| [V2 06:34.133](../../observations/video/Timecodes.md#v2_11824) | [V2 06:34.633](../../observations/video/Timecodes.md#v2_11839) |
| --- | --- |
| [V2 06:34.133 缺少底座与胸甲的框架](../../observations/video/Timecodes.md#v2_11824) | [V2 06:34.633 抬起后观察斜架夹角](../../observations/video/Timecodes.md#v2_11839) |
| 缺少底座与胸甲的框架 | 抬起后观察斜架夹角 |

| [V2 06:37.300](../../observations/video/Timecodes.md#v2_11919) | [V2 06:38.500](../../observations/video/Timecodes.md#v2_11955) |
| --- | --- |
| [V2 06:37.300 支臂与端销分开](../../observations/video/Timecodes.md#v2_11919) | [V2 06:38.500 对照异形孔与端销](../../observations/video/Timecodes.md#v2_11955) |
| 支臂与端销分开 | 对照异形孔与端销 |

| [V2 05:45.000](../../observations/video/Timecodes.md#v2_10350) | [V2 05:52.533](../../observations/video/Timecodes.md#v2_10576) |
| --- | --- |
| [V2 05:45.000 独立外甲的红柱](../../observations/video/Timecodes.md#v2_10350) | [V2 05:52.533 单独展示柱身](../../observations/video/Timecodes.md#v2_10576) |
| 独立外甲的红柱 | 单独展示柱身 |

**现有工程**　历史工程记录（v0.3.0 装配步骤，图组文字修订于 7effdb1）。M01 用 C22 夹住球座，接回斜架。M02 转出 A11_Ram。M03 先稍拉开两臂，沿斜轴插入红柱粗榫，再逐侧转回小连杆并收臂套住横销。M04 的 A24／A25 同时对上、下孔，再装 A08。柱体转向与杆身伸缩应分开。

**建模与复测**　先只装到 M04，保留关节摆动，记录四个孔心是否闭合。再加 M06 底座和 M09 纵梁，复测还有哪些活动量。作者在 06:39 附近的字幕中提到修孔，只代表该样品。先查孔型、朝向、偏心和压入余量，不能直接据此扩大孔径。

<a id="K06"></a>

## K06　肩盘后方还有小翻片

[按组查图与复测](../../observations/video/index.html#card=K06) · [图册第 7 页（见文字索引）](VideoMechanisms.md)

**内构与合体**　[F01](../../engineering/assembly/Frame.md#F01)　[F03](../../engineering/assembly/Frame.md#F03)　[M01](../../engineering/assembly/Combined.md#M01)　[M20–M23](../../engineering/assembly/Combined.md#M20)<br>
**定位件**　`F03_B` `F03_C` `F01_L/R` `A07_L/R` `A08_L/R`

**实拍**　看金色圆形细节下方的弧形边。上排内构中，薄片翻离侧板，露出一排金色细节。下排换到合体，从黄领下、肩盘内侧仍能拨出相似的薄片。肩盘与侧板主体没有随薄片整体翻下。

| [V1 01:17.567](../../observations/video/Timecodes.md#v1_02327) | [V1 01:18.533](../../observations/video/Timecodes.md#v1_02356) | [V1 01:19.033](../../observations/video/Timecodes.md#v1_02371) |
| --- | --- | --- |
| [V1 01:17.567 金色圆饰下方](../../observations/video/Timecodes.md#v1_02327) | [V1 01:18.533 拨下弧形片](../../observations/video/Timecodes.md#v1_02356) | [V1 01:19.033 露出一排细节](../../observations/video/Timecodes.md#v1_02371) |
| 金色圆饰下方 | 拨下弧形片 | 露出一排细节 |

| [V1 03:37.000](../../observations/video/Timecodes.md#v1_06510) | [V1 03:37.900](../../observations/video/Timecodes.md#v1_06537) | [V1 03:38.333](../../observations/video/Timecodes.md#v1_06550) |
| --- | --- | --- |
| [V1 03:37.000 肩盘旁找同一区域](../../observations/video/Timecodes.md#v1_06510) | [V1 03:37.900 从下缘拨动](../../observations/video/Timecodes.md#v1_06537) | [V1 03:38.333 合体后的开位](../../observations/video/Timecodes.md#v1_06550) |
| 肩盘旁找同一区域 | 从下缘拨动 | 合体后的开位 |

**现有工程**　历史工程记录（图组文稿 1058daf，薄片归属及活动件对应的工程版本待核）。F03_B／C 可用于定位这一区域。现有清单列出摆臂、连杆和圆盘，没有给薄片单列活动件。其根部被手遮住，现阶段还无法判定它属于哪一件、采用铰链还是弹性连接，也不能由单侧镜头推定两侧相同。

**建模与复测**　先把圆盘、侧板、薄片作为三个观察对象，固定前两者复现末图。检查片端掠过红缸、肩盘背面及领框下缘的位置，再查合上后能否齐平。补拍相反侧和薄片根部后再决定是否拆分母件。

<a id="K07"></a>

## K07　传感器装入后还能升起

[按组查图与复测](../../observations/video/index.html#card=K07) · [图册第 8 页（见文字索引）](VideoMechanisms.md)

**内构与合体**　[F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35)<br>
**定位件**　`F13` `F07` `F08` `A02_A` `A02_A_R` `A02_B` `A02_C` `A14`

**实拍**　先看黑色头架的上缘。捏住带红管的顶置单元往上提，松手后单元仍高于头架。另一视角可见下方窄支撑与主体之间的空隙。两段都出现高位，支撑根部和内部止挡没有完整暴露。

| [V1 01:09.200](../../observations/video/Timecodes.md#v1_02076) | [V1 01:09.667](../../observations/video/Timecodes.md#v1_02090) | [V1 01:10.867](../../observations/video/Timecodes.md#v1_02126) |
| --- | --- | --- |
| [V1 01:09.200 内构收纳位](../../observations/video/Timecodes.md#v1_02076) | [V1 01:09.667 向上提起](../../observations/video/Timecodes.md#v1_02090) | [V1 01:10.867 头顶露出支撑](../../observations/video/Timecodes.md#v1_02126) |
| 内构收纳位 | 向上提起 | 头顶露出支撑 |

| [V2 04:30.300](../../observations/video/Timecodes.md#v2_08109) | [V2 04:34.267](../../observations/video/Timecodes.md#v2_08228) |
| --- | --- |
| [V2 04:30.300 升起后露出细柱](../../observations/video/Timecodes.md#v2_08109) | [V2 04:34.267 手松开后看侧面轮廓](../../observations/video/Timecodes.md#v2_08228) |
| 升起后露出细柱 | 手松开后看侧面轮廓 |

**现有工程**　历史工程记录（v0.3.0 装配表，后续数字试验见 [v0.3.2 面柱专项 T03](MaskSpine.md#T03)）。F08 第 2 动作把 F13 装进内构槽。M24 第 6 动作从侧面插入，再用 A02_A 两半骨架夹住。这两段只给出装配路径。成品还需要在骨架保持闭合时从收纳位到升起位，并且可逆。

**建模与复测**　以头架固定边为基准，标出顶件前后两点。若两点同向等量移动，先试直线导向，若倾角明显变化再试转臂。分别在内构与合体中查细柱剩余啮合和红管扫过的区域，回落后再试关盖。

<a id="K08"></a>

## K08　分开处理顶盖、前额盖和传感器

[按组查图与复测](../../observations/video/index.html#card=K08) · [图册第 9 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A01](../../engineering/assembly/Armor.md#A01)　[F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35)<br>
**定位件**　`A02_A` `A02_A_R` `A02_B` `A02_C` `F13` `A13` `A14` `A15` `A16`

**实拍**　上排先看到后方白顶盖向后翻，前额小白件仍立在前方。中间经过其他头甲操作。下排手向前压下前额件，露出红色管线，再提起黑红顶件。最后可同时看见掀起的顶盖、降低的前额件和升起的传感器。

| [V1 03:23.600](../../observations/video/Timecodes.md#v1_06108) | [V1 03:24.200](../../observations/video/Timecodes.md#v1_06126) | [V1 03:34.333](../../observations/video/Timecodes.md#v1_06430) |
| --- | --- | --- |
| [V1 03:23.600 顶盖刚开启](../../observations/video/Timecodes.md#v1_06108) | [V1 03:24.200 白色顶盖向后开](../../observations/video/Timecodes.md#v1_06126) | [V1 03:34.333 手伸向前额](../../observations/video/Timecodes.md#v1_06430) |
| 顶盖刚开启 | 白色顶盖向后开 | 手伸向前额 |

| [V1 03:35.233](../../observations/video/Timecodes.md#v1_06457) | [V1 03:35.700](../../observations/video/Timecodes.md#v1_06471) | [V1 03:36.633](../../observations/video/Timecodes.md#v1_06499) |
| --- | --- | --- |
| [V1 03:35.233 前额露出红色管线](../../observations/video/Timecodes.md#v1_06457) | [V1 03:35.700 提起顶部组件](../../observations/video/Timecodes.md#v1_06471) | [V1 03:36.633 三层展开状态](../../observations/video/Timecodes.md#v1_06499) |
| 前额露出红色管线 | 提起顶部组件 | 三层展开状态 |

**现有工程**　历史工程记录（v0.3.0 装配表，后续数字试验见 [v0.3.2 面柱专项 T03](MaskSpine.md#T03)）。M24 为打开骨架而先抽出 A02_C、再拆 A02_B。成品展示时可以先掀起 A02_B。前额活动区域暂对应 A02_C，镜头没有拍清它在低位是否仍扣在轴上。不能把整套拆解动作直接反放成成品开盖演示。

**建模与复测**　首轮按顶盖后翻 → 前额让位 → F13 升起试做，再逆序收拢。检查 A02_B 前唇、A02_C 下缘、A14 根部和传感器顶面。尤其查 F13 后端是否落入槽内，若顶盖浮起先复查合体册第 25 页。参见[顶盖、前额和 F13 复测](MaskSpine.md#T03)。

<a id="K09"></a>

## K09　外天线与炮罩各有操作位置

[按组查图与复测](../../observations/video/index.html#card=K09) · [图册第 10 页（见文字索引）](VideoMechanisms.md)

**外甲与合体**　[A07–A09](../../engineering/assembly/Armor.md#A07)　[M28–M30](../../engineering/assembly/Combined.md#M28)　[M33–M35](../../engineering/assembly/Combined.md#M33)<br>
**定位件**　`A12` `A13` `A14` `A15` `A16` `F09` `F10` `F11` `F07` `F08` `A03` `A04` `A09` `A10`

**实拍**　手先捏红色额心附近，白色外翼与黑色内翼露出间隔。随后单独拨起一侧白色炮罩，金属色炮口仍靠近头架，罩孔与炮口错开。第二段可从另一侧看到展开后的层次。没有连续特写能区分铰接、滑出或拔松。

| [V1 03:24.500](../../observations/video/Timecodes.md#v1_06135) | [V1 03:24.967](../../observations/video/Timecodes.md#v1_06149) | [V1 03:25.700](../../observations/video/Timecodes.md#v1_06171) | [V1 03:26.167](../../observations/video/Timecodes.md#v1_06185) |
| --- | --- | --- | --- |
| [V1 03:24.500 捏住额心附近](../../observations/video/Timecodes.md#v1_06135) | [V1 03:24.967 内外天线错开](../../observations/video/Timecodes.md#v1_06149) | [V1 03:25.700 触碰炮口外罩](../../observations/video/Timecodes.md#v1_06171) | [V1 03:26.167 白罩与炮管分离](../../observations/video/Timecodes.md#v1_06185) |
| 捏住额心附近 | 内外天线错开 | 触碰炮口外罩 | 白罩与炮管分离 |

| [V2 07:41.667](../../observations/video/Timecodes.md#v2_13850) | [V2 07:42.933](../../observations/video/Timecodes.md#v2_13888) |
| --- | --- |
| [V2 07:41.667 侧面看天线层次](../../observations/video/Timecodes.md#v2_13850) | [V2 07:42.933 侧上方看炮罩间隙](../../observations/video/Timecodes.md#v2_13888) |
| 侧面看天线层次 | 侧上方看炮罩间隙 |

**现有工程**　历史工程记录（v0.3.0 合体装配表）。M35 将 A12–A16 作为一组装入。白翼 A15／A16 分别覆盖 F10／F11。M30 已装入炮管，M33 再装左罩 A04 对 A10、右罩 A03 对 A09。现有插装路径可以用来找配合位置，还需要另查成品的活动路径。

**建模与复测**　先固定内天线和炮管，分别试移外天线组和单侧罩。记录 A12 是否始终入孔、罩后端是否留在同一支点。扫查罩孔、炮管口、白翼根部和侧甲上边。没有支点证据前，保留可拆与可翻两种解释。

<a id="K10"></a>

## K10　后盖下翻，侧甲向外让位

[按组查图与复测](../../observations/video/index.html#card=K10) · [图册第 11 页（见文字索引）](VideoMechanisms.md)

**外甲与合体**　[A02](../../engineering/assembly/Armor.md#A02)　[A06](../../engineering/assembly/Armor.md#A06)　[M31–M32](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36)<br>
**定位件**　`A01_C` `A01_D` `A01_Frame` `A01_Arm_L/R` `A01_L/R` `A03` `A04` `F04` `F05`

**实拍**　后方带字的箍仍在，白色后盖先离开背面再翻低。正面镜头中手从侧甲边缘打开一侧，内构露出。下排为另一段合缝特写，按压后缝变窄，松手后又张开。只能确认该样品有回弹，原因可能有多种。

| [V1 03:27.100](../../observations/video/Timecodes.md#v1_06213) | [V1 03:28.600](../../observations/video/Timecodes.md#v1_06258) | [V1 03:29.100](../../observations/video/Timecodes.md#v1_06273) | [V1 03:30.600](../../observations/video/Timecodes.md#v1_06318) |
| --- | --- | --- | --- |
| [V1 03:27.100 后箍与白盖接缝](../../observations/video/Timecodes.md#v1_06213) | [V1 03:28.600 白盖下翻](../../observations/video/Timecodes.md#v1_06258) | [V1 03:29.100 从侧甲前缘施力](../../observations/video/Timecodes.md#v1_06273) | [V1 03:30.600 侧甲与内框拉开](../../observations/video/Timecodes.md#v1_06318) |
| 后箍与白盖接缝 | 白盖下翻 | 从侧甲前缘施力 | 侧甲与内框拉开 |

| [V1 03:43.400](../../observations/video/Timecodes.md#v1_06702) | [V1 03:44.200](../../observations/video/Timecodes.md#v1_06726) | [V1 03:44.500](../../observations/video/Timecodes.md#v1_06735) |
| --- | --- | --- |
| [V1 03:43.400 查看合缝](../../observations/video/Timecodes.md#v1_06702) | [V1 03:44.200 压回侧甲](../../observations/video/Timecodes.md#v1_06726) | [V1 03:44.500 松手观察缝隙](../../observations/video/Timecodes.md#v1_06735) |
| 查看合缝 | 压回侧甲 | 松手观察缝隙 |

**现有工程**　历史工程记录（v0.3.0 M32 装配角，成品试算见 [v0.3.2 面柱专项 T04](MaskSpine.md#T04)）。M31 将 A01_C 装回。M32 按方肩连接侧甲与活动臂，绕后轴收拢，另将 A01_D 翻上。动作表中侧臂转过 68°、后盖转过 90°。这些是工程装配角。末端是否还允许第二次相对转动需要近拍确认。

**建模与复测**　在 M36 完成后分别开后盖、摆单侧甲、再双侧展开。依次检查后箍、炮罩、颊板与前缘扣位。关闭时先记录无载缝宽，再轻压、松开复测。排查内框顶住、定位深度不够和卡扣回弹，避免直接把缝做成零。

<a id="K11"></a>

## K11　颊板外摆，下巴翻离面部

[按组查图与复测](../../observations/video/index.html#card=K11) · [图册第 12 页（见文字索引）](VideoMechanisms.md)

**外甲与合体**　[A03–A04](../../engineering/assembly/Armor.md#A03)　[M25–M27](../../engineering/assembly/Combined.md#M25)　[M36](../../engineering/assembly/Combined.md#M36)<br>
**定位件**　`A17` `A18` `A19` `A20` `A21` `A26` `F14` `A01_L/R` `C05` `C06`

**实拍**　左右白色颊板先向外分开，白色中央面罩连红下巴向下翻，眼窗仍留在上方。下排对照同一区域，独立外甲打开后中部空，合体打开后能看见金属色面部。黑色侧面结构与白色颊板分层。

| [V1 03:31.600](../../observations/video/Timecodes.md#v1_06348) | [V1 03:32.600](../../observations/video/Timecodes.md#v1_06378) | [V1 03:33.600](../../observations/video/Timecodes.md#v1_06408) |
| --- | --- | --- |
| [V1 03:31.600 面颊处露缝](../../observations/video/Timecodes.md#v1_06348) | [V1 03:32.600 向外拨开颊板](../../observations/video/Timecodes.md#v1_06378) | [V1 03:33.600 中央面罩向下](../../observations/video/Timecodes.md#v1_06408) |
| 面颊处露缝 | 向外拨开颊板 | 中央面罩向下 |

| [V2 06:18.000](../../observations/video/Timecodes.md#v2_11340) | [V2 07:45.533](../../observations/video/Timecodes.md#v2_13966) |
| --- | --- |
| [V2 06:18.000 独立外甲内部](../../observations/video/Timecodes.md#v2_11340) | [V2 07:45.533 合体后露出面部内构](../../observations/video/Timecodes.md#v2_13966) |
| 独立外甲内部 | 合体后露出面部内构 |

**现有工程**　历史工程记录（v0.3.0 装配角，成品试算见 [v0.3.2 面柱专项 T04](MaskSpine.md#T04)）。A19／A20 在 A21 上绕立轴外摆，A18 夹在 A26 下端翻转。A17 留在面柱上，合体的 F14 固定在其后。M26–M27 以颊板 70°、下巴 90° 检查装配。装好侧甲和领框后仍需复核这些角度。

**建模与复测**　头先回中。左右颊板逐侧打开，再下翻 A18，反向复位时观察边缘相互搭接。比较独立外甲与合体的内侧余量，重点查 F14 两侧凸点、眼窗下沿、侧甲前唇和黄色领口。未确认颊板与下巴有机械联动。参见[成品开脸复测](MaskSpine.md#T04)。

<a id="K12"></a>

## K12　独立机体能相对底座低头

[按组查图与复测](../../observations/video/index.html#card=K12) · [图册第 13 页（见文字索引）](VideoMechanisms.md)

**独立驾驶舱**　[C06](../../engineering/assembly/Cockpit.md#C06)　[C10–C13](../../engineering/assembly/Cockpit.md#C10)<br>
**定位件**　`C01` `C19` `C23` `C24_L/R` `C17` `C17_Door_L/R` `C22_L/R`

**实拍**　以底座边缘和桌面为基准，机首由接近水平变为接近桌面，机尾抬高。另一段从下方可以看到双轮与支撑连接。手和机腹遮挡了上接头，仅凭这两组图无法区分轮轴转动、上端转动或接口松动。

| [V1 02:32.000](../../observations/video/Timecodes.md#v1_04560) | [V1 02:32.800](../../observations/video/Timecodes.md#v1_04584) | [V1 02:33.200](../../observations/video/Timecodes.md#v1_04596) |
| --- | --- | --- |
| [V1 02:32.000 机体接近水平](../../observations/video/Timecodes.md#v1_04560) | [V1 02:32.800 机首开始压低](../../observations/video/Timecodes.md#v1_04584) | [V1 02:33.200 机首靠近桌面](../../observations/video/Timecodes.md#v1_04596) |
| 机体接近水平 | 机首开始压低 | 机首靠近桌面 |

| [V2 03:19.800](../../observations/video/Timecodes.md#v2_05994) | [V2 03:20.467](../../observations/video/Timecodes.md#v2_06014) |
| --- | --- |
| [V2 03:19.800 从下方看轮架](../../observations/video/Timecodes.md#v2_05994) | [V2 03:20.467 双轮与底座的相对位置](../../observations/video/Timecodes.md#v2_06014) |
| 从下方看轮架 | 双轮与底座的相对位置 |

**现有工程**　历史工程记录（v0.3.0 驾驶舱安装路径）。C06 把 C17 和两扇小门装到腹面，C11–C12 将双轮接到 C23，再插入底座并绕轮轴倾斜就位。C13 打开双扉落下机体。C12 约 28.75° 的转角属于安装过程，不能作为机体落座后可低头的角度。

**建模与复测**　固定底座，分别追踪轮轴、支柱上端和机首尖点。先只放开一个接头，比较两种候选转轴的轨迹。检查轮子是否离座、双扉是否抵住支柱、机首是否触地。实测保持力后再定可停留姿态。

<a id="K13"></a>

## K13　透明舱盖越过竖直位置

[按组查图与复测](../../observations/video/index.html#card=K13) · [图册第 14 页（见文字索引）](VideoMechanisms.md)

**独立驾驶舱**　[C01](../../engineering/assembly/Cockpit.md#C01)　[C02](../../engineering/assembly/Cockpit.md#C02)　[C13](../../engineering/assembly/Cockpit.md#C13)　[M07–M08](../../engineering/assembly/Combined.md#M07)<br>
**定位件**　`C02_A` `C02_B` `C02_C` `C02_D` `C02_E` `C02_F` `C02_G` `C14`

**实拍**　V1 从前缘抬起透明盖，后缘始终靠近座舱后方。V2 侧视可见盖体越过接近竖直的位置，继续向机背方向放低。驾驶员与侧框都留在原处。末帧能说明展示姿态，不能确定是否已抵到机械止挡。

| [V1 02:33.800](../../observations/video/Timecodes.md#v1_04614) | [V1 02:34.200](../../observations/video/Timecodes.md#v1_04626) | [V1 02:34.733](../../observations/video/Timecodes.md#v1_04642) |
| --- | --- | --- |
| [V1 02:33.800 手捏前缘](../../observations/video/Timecodes.md#v1_04614) | [V1 02:34.200 前缘向上离开](../../observations/video/Timecodes.md#v1_04626) | [V1 02:34.733 后缘仍在座后](../../observations/video/Timecodes.md#v1_04642) |
| 手捏前缘 | 前缘向上离开 | 后缘仍在座后 |

| [V2 03:17.300](../../observations/video/Timecodes.md#v2_05919) | [V2 03:17.700](../../observations/video/Timecodes.md#v2_05931) |
| --- | --- |
| [V2 03:17.300 侧视起始位置](../../observations/video/Timecodes.md#v2_05919) | [V2 03:17.700 舱盖接近竖直](../../observations/video/Timecodes.md#v2_05931) |
| 侧视起始位置 | 舱盖接近竖直 |

| [V2 03:18.300](../../observations/video/Timecodes.md#v2_05949) | [V2 03:18.900](../../observations/video/Timecodes.md#v2_05967) |
| --- | --- |
| [V2 03:18.300 继续向后转动](../../observations/video/Timecodes.md#v2_05949) | [V2 03:18.900 盖体接近机背](../../observations/video/Timecodes.md#v2_05967) |
| 继续向后转动 | 盖体接近机背 |

**现有工程**　历史工程记录（v0.3.0 驾驶舱与合体动作表）。C13 第 4、5 动作目前按 0° 与 90° 往返。应补查 90° 之后的后翻区间。M08 则在开启后把 C02_E 从轴槽取出留存，标准合体不带这块盖。需要区分绕轴开启、轴槽解脱和彻底取下。

**建模与复测**　固定侧框，在侧视图跟踪透明盖前缘、后轴和机背。由现有开位逐步后转，记录首次碰到机背、后弯管或轴槽松脱的位置。回程再查前锁舌、驾驶员头顶和控制台上沿。拍清轴槽前不指定最大角。

<a id="K14"></a>

## K14　座椅留在舱内，驾驶员可取出

[按组查图与复测](../../observations/video/index.html#card=K14) · [图册第 15 页（见文字索引）](VideoMechanisms.md)

**独立与换装**　[C01–C02](../../engineering/assembly/Cockpit.md#C01)　[M07–M08](../../engineering/assembly/Combined.md#M07)<br>
**定位件**　`C02_A` `C02_B` `C02_E` `C02_F` `C02_G` `C09`

**实拍**　驾驶员先前倾再向上离开座位，座椅和前方仪表仍在舱内。另一段把空座与人偶并排展示，翻面后背部有矩形凹位。双手附近的小件随人偶离开，画面不足以判明是独立操纵件还是一体成型。

| [V1 02:34.400](../../observations/video/Timecodes.md#v1_04632) | [V1 02:35.467](../../observations/video/Timecodes.md#v1_04664) | [V1 02:35.700](../../observations/video/Timecodes.md#v1_04671) | [V1 02:36.400](../../observations/video/Timecodes.md#v1_04692) |
| --- | --- | --- | --- |
| [V1 02:34.400 舱内乘坐姿态](../../observations/video/Timecodes.md#v1_04632) | [V1 02:35.467 捏住上身前倾](../../observations/video/Timecodes.md#v1_04664) | [V1 02:35.700 向上取出](../../observations/video/Timecodes.md#v1_04671) | [V1 02:36.400 驾驶员单独展示](../../observations/video/Timecodes.md#v1_04692) |
| 舱内乘坐姿态 | 捏住上身前倾 | 向上取出 | 驾驶员单独展示 |

| [V2 02:50.200](../../observations/video/Timecodes.md#v2_05106) | [V2 02:53.800](../../observations/video/Timecodes.md#v2_05214) |
| --- | --- |
| [V2 02:50.200 对照空座和驾驶员](../../observations/video/Timecodes.md#v2_05106) | [V2 02:53.800 背面矩形凹位](../../observations/video/Timecodes.md#v2_05214) |
| 对照空座和驾驶员 | 背面矩形凹位 |

**现有工程**　历史工程记录（v0.3.0 驾驶舱分件与换装步骤）。工程将驾驶员与座椅并入 C02_A。已有 C02_B 控制台、C02_G 透明仪表片、C09 仪表贴及 C02_F 瞄准镜。独立时 C01 取下瞄准镜，合体 M07 再装回。瞄准镜和背后凹位是两处不同的检查对象。

**建模与复测**　保留 C02_A 对应的座椅定位基准，先试分离驾驶员，核查背部凹位是否有配对凸台。开盖后按前倾、抬起、回插复测头顶、膝部和手部净空。另试合体带瞄准镜的座位，暂不增加四肢关节。

<a id="K15"></a>

## K15　先掀胸门，再沿导轨抽出座舱

[按组查图与复测](../../observations/video/index.html#card=K15) · [图册第 16 页（见文字索引）](VideoMechanisms.md)

**标准合体**　[M07–M11](../../engineering/assembly/Combined.md#M07)　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36)<br>
**定位件**　`A28` `A34` `C17` `C17_Door_L/R` `C02_A` `C02_B` `C02_F` `C02_G` `C09` `C02_C` `C02_D` `C14` `C25` `C26`

**实拍**　胸门下沿先离开胸部，绕上沿翻起，门打开后座舱仍在后位。随后手移到蓝色座部，中央组件沿胸口向前拉出。两侧格架留在原处。镜头显示两次手动操作，没有显示门通过连杆自动带出座舱。

| [V1 03:20.167](../../observations/video/Timecodes.md#v1_06005) | [V1 03:20.433](../../observations/video/Timecodes.md#v1_06013) | [V1 03:20.867](../../observations/video/Timecodes.md#v1_06026) |
| --- | --- | --- |
| [V1 03:20.167 手搭胸门下沿](../../observations/video/Timecodes.md#v1_06005) | [V1 03:20.433 胸门向上翻](../../observations/video/Timecodes.md#v1_06013) | [V1 03:20.867 胸门开、座舱未拉](../../observations/video/Timecodes.md#v1_06026) |
| 手搭胸门下沿 | 胸门向上翻 | 胸门开、座舱未拉 |

| [V1 03:21.200](../../observations/video/Timecodes.md#v1_06036) | [V1 03:21.867](../../observations/video/Timecodes.md#v1_06056) | [V1 03:22.567](../../observations/video/Timecodes.md#v1_06077) |
| --- | --- | --- |
| [V1 03:21.200 手拉蓝色座部](../../observations/video/Timecodes.md#v1_06036) | [V1 03:21.867 座舱沿中线滑出](../../observations/video/Timecodes.md#v1_06056) | [V1 03:22.567 格架仍在胸内](../../observations/video/Timecodes.md#v1_06077) |
| 手拉蓝色座部 | 座舱沿中线滑出 | 格架仍在胸内 |

**现有工程**　历史工程记录（v0.3.0 合体动作表）。M08 将两片侧壁换向成为导轨。M13–M14 把 C17 和两扇小门挂在 A28 的横轴上。M36 第 2–5 动作先开门 90°，C02_A／B／F／G 和 C09 沿 −Y 前移 12.378 mm，再推回关门。C02_C／D、C14、C25／26 留在胸内。

**建模与复测**　先验证开门时滑舱位移为零，再验证拉出时门角不变。逐段查门下表面与瞄准镜、导轨限位与侧框、滑座尾部与弯管。回推后确认卡点复位、门能合平。单独测试半开门时最先碰到哪里。

<a id="K16"></a>

## K16　透明盖与轮架属于可选换装

[按组查图与复测](../../observations/video/index.html#card=K16) · [图册第 17 页（见文字索引）](VideoMechanisms.md)

**非标准示例**　[C11–C13](../../engineering/assembly/Cockpit.md#C11)　[M08](../../engineering/assembly/Combined.md#M08)　[M13](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36)<br>
**定位件**　`C02_E` `C17` `C17_Door_L/R` `C23` `C24_L/R` `A28` `A34` `C02_F` `C02_A`

**实拍**　第二段先把带轮支架接近胸门，又展示门下的透明盖。随后手里单独拿着实体门板，胸前只余透明盖，最后掀盖、拉舱。镜头之间有剪切，不能据此认定双盖同时锁紧，或轮架能随门自由开合。

| [V2 07:28.100](../../observations/video/Timecodes.md#v2_13443) | [V2 07:30.700](../../observations/video/Timecodes.md#v2_13521) |
| --- | --- |
| [V2 07:28.100 轮架试接于胸门](../../observations/video/Timecodes.md#v2_13443) | [V2 07:30.700 胸门下出现透明盖](../../observations/video/Timecodes.md#v2_13521) |
| 轮架试接于胸门 | 胸门下出现透明盖 |

| [V2 07:32.000](../../observations/video/Timecodes.md#v2_13560) | [V2 07:33.933](../../observations/video/Timecodes.md#v2_13618) |
| --- | --- |
| [V2 07:32.000 单独拿出实体门板](../../observations/video/Timecodes.md#v2_13560) | [V2 07:33.933 胸前只留透明盖](../../observations/video/Timecodes.md#v2_13618) |
| 单独拿出实体门板 | 胸前只留透明盖 |

| [V2 07:35.900](../../observations/video/Timecodes.md#v2_13677) | [V2 07:39.133](../../observations/video/Timecodes.md#v2_13774) |
| --- | --- |
| [V2 07:35.900 向上翻起透明盖](../../observations/video/Timecodes.md#v2_13677) | [V2 07:39.133 拉出中央座舱](../../observations/video/Timecodes.md#v2_13774) |
| 向上翻起透明盖 | 拉出中央座舱 |

**现有工程**　历史工程记录（v0.3.0 合体在位与留件清单）。标准合体共用 111 个已装实例，另有 12 个实例留出，其中包括 C02_E、C23 和 C24_L／R。常规路线保留 C17。这里把轮架试搭和透明盖替换分成两个独立候选，均不改变 M08、M13、M36 的默认装配。

**建模与复测**　在单独副本中逐项试配。轮架方案看双轮扫过蓝色前缘时有无碰撞、门轴能否保持。透明盖方案看轴距、框口宽度、瞄准镜顶面和滑舱全行程。没有闭锁与回程证据时，只记录可摆出的姿态。

<a id="K17"></a>

## K17　保留半边外甲的展示姿态

[按组查图与复测](../../observations/video/index.html#card=K17) · [图册第 18 页（见文字索引）](VideoMechanisms.md)

**合体选装**　[M24](../../engineering/assembly/Combined.md#M24)　[M26–M27](../../engineering/assembly/Combined.md#M26)　[M32–M36](../../engineering/assembly/Combined.md#M32)

**定位件**　`A01_L/R` `A01_Arm_L/R` `A01_C` `A01_D` `A02_B` `A03` `A04` `A17` `A18` `A19` `A20` `F14` `F13`

**实拍**　同一成品从正面转向侧后方。一侧能看到耳部机械细节，另一侧仍保留较完整的白色轮廓。作者在 01:05 左右说明有意只开一部分。各镜头的开度不宜当作对称全开极限。

| [V3 00:51.600](../../observations/video/Timecodes.md#v3_03096) | [V3 00:55.200](../../observations/video/Timecodes.md#v3_03312) |
| --- | --- |
| [V3 00:51.600 正面看两侧展开差异](../../observations/video/Timecodes.md#v3_03096) | [V3 00:55.200 俯看顶盖与红管](../../observations/video/Timecodes.md#v3_03312) |
| 正面看两侧展开差异 | 俯看顶盖与红管 |

| [V3 00:58.800](../../observations/video/Timecodes.md#v3_03528) | [V3 01:01.200](../../observations/video/Timecodes.md#v3_03672) |
| --- | --- |
| [V3 00:58.800 面罩下翻露出内构](../../observations/video/Timecodes.md#v3_03528) | [V3 01:01.200 侧甲内面与颊板分层](../../observations/video/Timecodes.md#v3_03672) |
| 面罩下翻露出内构 | 侧甲内面与颊板分层 |

| [V3 01:04.800](../../observations/video/Timecodes.md#v3_03888) | [V3 01:07.200](../../observations/video/Timecodes.md#v3_04032) |
| --- | --- |
| [V3 01:04.800 从背面看外甲间隙](../../observations/video/Timecodes.md#v3_03888) | [V3 01:07.200 留半边的展示角度](../../observations/video/Timecodes.md#v3_04032) |
| 从背面看外甲间隙 | 留半边的展示角度 |

**现有工程**　历史工程记录（图组文稿 7effdb1，半开姿态对应的成品模型版本待核）。对照 K10、K11。侧甲、后盖、两颊及下巴在工程中分属不同对象。首轮可以分别保存左右侧甲和颊板的姿态，让头顶、后脑和面部独立复位。灯光是作者提及的后期改造设想，未见原装电路。

**建模与复测**　从闭合态分别试左开右闭和右开左闭。检查未动侧的边缝、A01_C 下缘及 A17 两端是否被带偏。补拍背面确认哪一侧与后盖搭接。演示时不要让左右件共用不可分离的开度。

<a id="K18"></a>

## K18　归位时先收侧甲，再关后盖

[按组查图与复测](../../observations/video/index.html#card=K18) · [图册第 19 页（见文字索引）](VideoMechanisms.md)

**合体复位**　[M25](../../engineering/assembly/Combined.md#M25)　[M31–M32](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`A01_L/R` `A01_Arm_L/R` `A01_C` `A01_D` `A01_Frame` `A13` `F04` `F05`

**实拍**　看 RX-78-2 字样下方的白色板边。侧面先合，露出的金属色内构随后才被后盖遮住。作者提醒复位时两处会相互妨碍。镜头没有反序对照，无法仅凭这条缝确定发生干涉的两个实体。

| [V3 01:32.833](../../observations/video/Timecodes.md#v3_05570) | [V3 01:33.167](../../observations/video/Timecodes.md#v3_05590) |
| --- | --- |
| [V3 01:32.833 侧甲与上边留有楔形缝](../../observations/video/Timecodes.md#v3_05570) | [V3 01:33.167 先把侧甲向内送](../../observations/video/Timecodes.md#v3_05590) |
| 侧甲与上边留有楔形缝 | 先把侧甲向内送 |

| [V3 01:33.500](../../observations/video/Timecodes.md#v3_05610) | [V3 01:34.150](../../observations/video/Timecodes.md#v3_05649) |
| --- | --- |
| [V3 01:33.500 压平侧甲上沿](../../observations/video/Timecodes.md#v3_05610) | [V3 01:34.150 后盖仍离开侧甲](../../observations/video/Timecodes.md#v3_05649) |
| 压平侧甲上沿 | 后盖仍离开侧甲 |

| [V3 01:34.700](../../observations/video/Timecodes.md#v3_05682) | [V3 01:35.467](../../observations/video/Timecodes.md#v3_05728) |
| --- | --- |
| [V3 01:34.700 后盖沿接缝靠拢](../../observations/video/Timecodes.md#v3_05682) | [V3 01:35.467 检查竖缝和横缝](../../observations/video/Timecodes.md#v3_05728) |
| 后盖沿接缝靠拢 | 检查竖缝和横缝 |

**现有工程**　历史工程记录（v0.3.0 M32 六动作，后续五动作工况见[复测表 T08](../../observations/video/Retest.csv)）。M32 第 1–4 动作先装两侧并收臂，第 5–6 动作再装后盖、向上合拢。K10 中松手后重新张缝的样品来自 V1。两段互相补充，不能把 V1 的回弹全归因于关盖顺序。

**建模与复测**　后盖先保持低位。把侧甲的上缘和后端台阶送到位，松手确认不弹开，再上翻后盖。分别记录无载缝、按压缝与放手缝。若仍翘起，检查臂端插深、后箍和眉檐。反序只在数字模型上比较首碰。

<a id="K19"></a>

## K19　顶盖错台先查传感器后端

[按组查图与复测](../../observations/video/index.html#card=K19) · [图册第 20 页（见文字索引）](VideoMechanisms.md)

**合体复位**　[F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35)

**定位件**　`F13` `A02_A` `A02_A_R` `A02_B` `A02_C` `F08` `A04` `A26`

**实拍**　白盖压下后前端仍高，重新翻开后切入凸起与承接部位的两张特写。作者推测凸起没有卡准。画面未连续展示排除故障的过程，不能认定凸起过大，也不能仅凭颜色确认凸起属于哪一半。

| [V3 01:36.167](../../observations/video/Timecodes.md#v3_05770) | [V3 01:37.800](../../observations/video/Timecodes.md#v3_05868) |
| --- | --- |
| [V3 01:36.167 白盖开启，红管外露](../../observations/video/Timecodes.md#v3_05770) | [V3 01:37.800 盖前端与前额交界](../../observations/video/Timecodes.md#v3_05868) |
| 白盖开启，红管外露 | 盖前端与前额交界 |

| [V3 01:40.800](../../observations/video/Timecodes.md#v3_06048) | [V3 01:43.300](../../observations/video/Timecodes.md#v3_06198) |
| --- | --- |
| [V3 01:40.800 从侧面看盖面高差](../../observations/video/Timecodes.md#v3_06048) | [V3 01:43.300 重新翻开查看内部](../../observations/video/Timecodes.md#v3_06198) |
| 从侧面看盖面高差 | 重新翻开查看内部 |

| [V3 01:45.400](../../observations/video/Timecodes.md#v3_06324) | [V3 01:47.500](../../observations/video/Timecodes.md#v3_06450) |
| --- | --- |
| [V3 01:45.400 金属色零件边缘凸起](../../observations/video/Timecodes.md#v3_06324) | [V3 01:47.500 后轴前方的承接区域](../../observations/video/Timecodes.md#v3_06450) |
| 金属色零件边缘凸起 | 后轴前方的承接区域 |

**现有工程**　历史工程记录（v0.3.0 M24 装配表）。M24 第 6–7 动作要求 F13 底部对位、后端落入两半顶架内。先复核合体册第 25 页的正误图。第 8–10 动作才是入盖轴、放平顶盖、装回前盖。成品开合时还要区分 F13 的升降部与固定底座。

**建模与复测**　按 K08 的逆序收回上件。先检查后端是否跨在框边，再查盖轴两侧是否等深、前额件是否让位。现有 T03 单对试算中，F13 抬高 0.030 BU 时盖前唇高约 1.16 mm。这个模拟量不能作为实物修削尺寸。

<a id="K20"></a>

## K20　颈杆脱出先定位失效端

[按组查图与复测](../../observations/video/index.html#card=K20) · [图册第 21 页（见文字索引）](VideoMechanisms.md)

**合体去头**　[F04–F06](../../engineering/assembly/Frame.md#F04)　[M17–M19](../../engineering/assembly/Combined.md#M17)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`F15` `F03_Neck` `F17_Front_L/R` `F17_Rear_L/R` `F18_L/R` `F19` `F20` `F06` `C07` `C08`

**实拍**　头已取下，灰色颈座仍在身架上。拨动颈座时可见杆和筒改变相对位置。作者在 01:55–02:01 说明样品中有一根杆的末端球关节反复脱出。镜头没有拍清脱开的瞬间，也无法确认左右、前后。

| [V3 01:51.200](../../observations/video/Timecodes.md#v3_06672) | [V3 01:52.200](../../observations/video/Timecodes.md#v3_06732) |
| --- | --- |
| [V3 01:51.200 扶住灰色颈座](../../observations/video/Timecodes.md#v3_06672) | [V3 01:52.200 银杆与红色套筒](../../observations/video/Timecodes.md#v3_06732) |
| 扶住灰色颈座 | 银杆与红色套筒 |

| [V3 01:54.400](../../observations/video/Timecodes.md#v3_06864) | [V3 01:56.550](../../observations/video/Timecodes.md#v3_06993) |
| --- | --- |
| [V3 01:54.400 观察颈座与筒口间距](../../observations/video/Timecodes.md#v3_06864) | [V3 01:56.550 俯看四角与中间双杆](../../observations/video/Timecodes.md#v3_06993) |
| 观察颈座与筒口间距 | 俯看四角与中间双杆 |

| [V3 01:58.400](../../observations/video/Timecodes.md#v3_07104) | [V3 02:00.800](../../observations/video/Timecodes.md#v3_07248) |
| --- | --- |
| [V3 01:58.400 侧视颈座下方](../../observations/video/Timecodes.md#v3_07104) | [V3 02:00.800 作者说明仅其中一根](../../observations/video/Timecodes.md#v3_07248) |
| 侧视颈座下方 | 作者说明仅其中一根 |

**现有工程**　历史工程记录（v0.3.0 颈组装配关系，图组文稿 7effdb1）。先查 F15 下方四个 F17 小球窝。中央主球在 F03_Neck，颈前金色双杆属于 F06，下部两根 F16 另有支点。K02 的套深检查仍要保留，球头退出、杆滑出缸口和下销离孔是三种不同失效。

**建模与复测**　记录前左、前右、后左、后右各杆。先在中位拍球窝包入深度，再分别小幅俯仰和侧倾。若杆仍在缸内而上球离窝，查窝口包角和侧向撬力。若上球仍在，转查最小套深或销轴浮动。

<a id="K21"></a>

## K21　整头脱落与颈杆脱球分开查

[按组查图与复测](../../observations/video/index.html#card=K21) · [图册第 22 页（见文字索引）](VideoMechanisms.md)

**头身对接**　[F12](../../engineering/assembly/Frame.md#F12)　[M18](../../engineering/assembly/Combined.md#M18)　[M29](../../engineering/assembly/Combined.md#M29)　[M35–M36](../../engineering/assembly/Combined.md#M35)

**定位件**　`F15` `F07` `F08` `F03_Neck` `F17_Front_L/R` `F17_Rear_L/R` `A01_Frame` `A18` `A31`

**实拍**　头部取下后，灰色平台、银杆和红缸都留在黄领内。操作者将整头靠到平台后按回。作者提醒其样品的接合不够贴合，搬动时头可能落下。没有展示锁扣内部、脱落载荷或明确的卡入声。

| [V3 02:02.500](../../observations/video/Timecodes.md#v3_07350) | [V3 02:04.500](../../observations/video/Timecodes.md#v3_07470) |
| --- | --- |
| [V3 02:02.500 头与身架分离](../../observations/video/Timecodes.md#v3_07350) | [V3 02:04.500 颈座朝上，观察两侧凸缘](../../observations/video/Timecodes.md#v3_07470) |
| 头与身架分离 | 颈座朝上，观察两侧凸缘 |

| [V3 02:06.000](../../observations/video/Timecodes.md#v3_07560) | [V3 02:07.833](../../observations/video/Timecodes.md#v3_07670) |
| --- | --- |
| [V3 02:06.000 头架靠近颈座](../../observations/video/Timecodes.md#v3_07560) | [V3 02:07.833 接合面仍可见](../../observations/video/Timecodes.md#v3_07670) |
| 头架靠近颈座 | 接合面仍可见 |

| [V3 02:09.000](../../observations/video/Timecodes.md#v3_07740) | [V3 02:11.000](../../observations/video/Timecodes.md#v3_07860) |
| --- | --- |
| [V3 02:09.000 托住头部沿座接入](../../observations/video/Timecodes.md#v3_07740) | [V3 02:11.000 装回后检查居中](../../observations/video/Timecodes.md#v3_07860) |
| 托住头部沿座接入 | 装回后检查居中 |

**现有工程**　历史工程记录（v0.3.0 M36 及其数字锁止设计）。M36 把头架底部两槽与 F15 两侧凸起对准。当前工程用 F07／F08 导槽和 F15 双卡销保持头架。该双卡销属于工程设计，视频只能支持接合位置和分离层级，不能证明实物有同样的锁扣。

**建模与复测**　颈座先回中，手托头与躯干，对齐两侧再落座。查两边插深、接缝和轻微侧摆。若头架离开而 F15 留在身上，查导槽与保持面。若 F15 随头离开，查主球。勿靠天线或头部提起整机。

<a id="K22"></a>

## K22　换透明盖时核对瞄准镜去向

[按组查图与复测](../../observations/video/index.html#card=K22) · [图册第 23 页（见文字索引）](VideoMechanisms.md)

**合体选装**　[C01](../../engineering/assembly/Cockpit.md#C01)　[M07–M08](../../engineering/assembly/Combined.md#M07)　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`C02_E` `C02_F` `C02_A` `C02_B` `C17` `C17_Door_L/R` `C25` `C26` `A28` `A34`

**实拍**　作者说明将核心战机透明盖换回合体胸前。镜头可见盖体上掀，驾驶员仍坐在两侧格架之间。稍后单独拿起原瞄准镜。末图并列展示两个方案。未见瞄准镜与透明盖一起闭合的连续验证。

| [V3 00:18.000](../../observations/video/Timecodes.md#v3_01080) | [V3 00:43.200](../../observations/video/Timecodes.md#v3_02592) |
| --- | --- |
| [V3 00:18.000 透明盖位于胸前](../../observations/video/Timecodes.md#v3_01080) | [V3 00:43.200 从下沿抬起透明盖](../../observations/video/Timecodes.md#v3_02592) |
| 透明盖位于胸前 | 从下沿抬起透明盖 |

| [V3 00:46.500](../../observations/video/Timecodes.md#v3_02790) | [V3 01:30.000](../../observations/video/Timecodes.md#v3_05400) |
| --- | --- |
| [V3 00:46.500 盖已打开，驾驶员露出](../../observations/video/Timecodes.md#v3_02790) | [V3 01:30.000 单独展示瞄准镜侧形](../../observations/video/Timecodes.md#v3_05400) |
| 盖已打开，驾驶员露出 | 单独展示瞄准镜侧形 |

| [V3 01:31.500](../../observations/video/Timecodes.md#v3_05490) | [V3 02:18.000](../../observations/video/Timecodes.md#v3_08280) |
| --- | --- |
| [V3 01:31.500 对照瞄准镜与座位](../../observations/video/Timecodes.md#v3_05490) | [V3 02:18.000 左为透明盖，右为实体门](../../observations/video/Timecodes.md#v3_08280) |
| 对照瞄准镜与座位 | 左为透明盖，右为实体门 |

**现有工程**　历史工程记录（v0.3.0 驾驶舱与合体留件步骤）。按说明书，C01 收起 C02_F，M07 将其装回头侧，M08 取下 C02_E，M13 挂上 C17。V3 的桌面剩件不能直接代替标准合体留件清单。K16 的轮架试搭也不属于本段的必备结构。

**建模与复测**　分三组对照实体门带瞄准镜、透明盖带瞄准镜、透明盖暂去瞄准镜。记录镜尖至盖内壁、盖缘至 A34、滑座前拉后的净空。保留被替换件的存放位置。没有实测前，不认定透明盖一定要求拆镜。

<a id="K23"></a>

## K23　从胸门下沿起手，绕上沿掀开

[按组查图与复测](../../observations/video/index.html#card=K23) · [图册第 24 页（见文字索引）](VideoMechanisms.md)

**标准合体**　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`C17` `C17_Door_L/R` `A28` `A34` `C25` `C26` `C02_A`

**实拍**　以黄色领框下方蓝条和侧格架为基准。手从下沿起门，下端先向前、随后升高，上沿留在格栅下。到 00:03.833 门已接近水平，中央座部没有同步伸出。此处装的是灰色实体门。

| [V4 00:00.967](../../observations/video/Timecodes.md#v4_00029) | [V4 00:02.000](../../observations/video/Timecodes.md#v4_00060) |
| --- | --- |
| [V4 00:00.967 胸门直立，蓝色前缘在上](../../observations/video/Timecodes.md#v4_00029) | [V4 00:02.000 扶住肩部，捏住门底](../../observations/video/Timecodes.md#v4_00060) |
| 胸门直立，蓝色前缘在上 | 扶住肩部，捏住门底 |

| [V4 00:02.567](../../observations/video/Timecodes.md#v4_00077) | [V4 00:02.967](../../observations/video/Timecodes.md#v4_00089) |
| --- | --- |
| [V4 00:02.567 门下沿先离开胸口](../../observations/video/Timecodes.md#v4_00077) | [V4 00:02.967 门板斜展](../../observations/video/Timecodes.md#v4_00089) |
| 门下沿先离开胸口 | 门板斜展 |

| [V4 00:03.533](../../observations/video/Timecodes.md#v4_00106) | [V4 00:03.833](../../observations/video/Timecodes.md#v4_00115) |
| --- | --- |
| [V4 00:03.533 门板接近水平](../../observations/video/Timecodes.md#v4_00106) | [V4 00:03.833 舱仍在后方](../../observations/video/Timecodes.md#v4_00115) |
| 门板接近水平 | 舱仍在后方 |

**现有工程**　历史工程记录（v0.3.0 合体装配表）。M13 第 4–8 动作把小门装到 C17，再挂上 A28 的横轴。M14 合门，M36 第 2 动作重新掀门。画面中两片小门与大门一起翻起，未见它们各自单开。与 K22 的透明罩区分。

**建模与复测**　用门顶两角和门底中点跟踪姿态。固定 A28／A34，先只给 C17 转角，检查上沿与蓝条、两边与格架、门底与座舱。门打开时座舱应保留后位。检查手指能否接触下沿，不由本镜头指定锁扣结构。

<a id="K24"></a>

## K24　手换到座部，滑舱沿中线前移

[按组查图与复测](../../observations/video/index.html#card=K24) · [图册第 25 页（见文字索引）](VideoMechanisms.md)

**标准合体**　[M07–M11](../../engineering/assembly/Combined.md#M07)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`C02_A` `C02_B` `C02_F` `C02_G` `C09` `C02_C` `C02_D` `C14` `C17` `C25` `C26` `C27` `C28`

**实拍**　切换机位后，看蓝灰色前端相对三角格架下角的距离。手从门下方夹住座部，向画面左侧抽出，金色格栅和侧框留在躯干上。放手后滑座仍在前位。镜头没有显示门与座部之间有强制连杆。

| [V4 00:04.167](../../observations/video/Timecodes.md#v4_00125) | [V4 00:04.467](../../observations/video/Timecodes.md#v4_00134) |
| --- | --- |
| [V4 00:04.167 门下方换手](../../observations/video/Timecodes.md#v4_00125) | [V4 00:04.467 指尖接触座部前端](../../observations/video/Timecodes.md#v4_00134) |
| 门下方换手 | 指尖接触座部前端 |

| [V4 00:04.733](../../observations/video/Timecodes.md#v4_00142) | [V4 00:05.000](../../observations/video/Timecodes.md#v4_00150) |
| --- | --- |
| [V4 00:04.733 座部开始离开格架](../../observations/video/Timecodes.md#v4_00142) | [V4 00:05.000 前端伸出量增大](../../observations/video/Timecodes.md#v4_00150) |
| 座部开始离开格架 | 前端伸出量增大 |

| [V4 00:05.367](../../observations/video/Timecodes.md#v4_00161) | [V4 00:05.933](../../observations/video/Timecodes.md#v4_00178) |
| --- | --- |
| [V4 00:05.367 露出滑动部下沿](../../observations/video/Timecodes.md#v4_00161) | [V4 00:05.933 手移开后保持前位](../../observations/video/Timecodes.md#v4_00178) |
| 露出滑动部下沿 | 手移开后保持前位 |

**现有工程**　历史工程记录（v0.3.0 合体动作表）。M08 将 C02_C／D 转向成导轨。M36 第 3 动作使 C02_A／B／F／G 与 C09 共同向模型 −Y 移动。工程定义的 12.378 mm 只能作为复测起点。实拍不能证明每个内部件的位移或卡点位置。

**建模与复测**　固定门角，在座部前端和侧框前柱各取一点。查滑座鼻端、尾部弯管 C14 和瞄准镜的扫掠。分开测试开门、拉出、推回、关门。V4 未演示回程，复位顺序按 M36 第 4–5 动作复测。

<a id="K25"></a>

## K25　背部先拨下方长片

[按组查图与复测](../../observations/video/index.html#card=K25) · [图册第 26 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[F01](../../engineering/assembly/Frame.md#F01)　[M01](../../engineering/assembly/Combined.md#M01)　[M03](../../engineering/assembly/Combined.md#M03)　[M20–M23](../../engineering/assembly/Combined.md#M20)

**定位件**　`F03_A` `F03_B` `F03_C` `F03_Link_L/R` `A11_Ram` `A27` `F01_L/R`

**实拍**　背视偏侧。先看画面左侧灰色长片与红柱之间的窄缝。指尖拨动后，片端向后伸出，中央红色支撑露得更多。上方圆筒外罩此时仍闭合，另一侧长片保持原位。这个动作发生在肩盘后方。

| [V4 00:06.400](../../observations/video/Timecodes.md#v4_00192) | [V4 00:06.700](../../observations/video/Timecodes.md#v4_00201) |
| --- | --- |
| [V4 00:06.400 对照两侧灰色长片](../../observations/video/Timecodes.md#v4_00192) | [V4 00:06.700 指尖伸到金色圆饰下](../../observations/video/Timecodes.md#v4_00201) |
| 对照两侧灰色长片 | 指尖伸到金色圆饰下 |

| [V4 00:07.033](../../observations/video/Timecodes.md#v4_00211) | [V4 00:07.300](../../observations/video/Timecodes.md#v4_00219) |
| --- | --- |
| [V4 00:07.033 从内缘向外拨](../../observations/video/Timecodes.md#v4_00211) | [V4 00:07.300 长片下端已离开红柱](../../observations/video/Timecodes.md#v4_00219) |
| 从内缘向外拨 | 长片下端已离开红柱 |

| [V4 00:07.633](../../observations/video/Timecodes.md#v4_00229) | [V4 00:08.133](../../observations/video/Timecodes.md#v4_00244) |
| --- | --- |
| [V4 00:07.633 长片呈托板状](../../observations/video/Timecodes.md#v4_00229) | [V4 00:08.133 上方弧罩仍闭合](../../observations/video/Timecodes.md#v4_00244) |
| 长片呈托板状 | 上方弧罩仍闭合 |

**现有工程**　历史工程记录（图组文稿 7effdb1，背部长片的零件归属及活动机构版本待核）。以 F03 的金色圆饰、A27 黄横梁和 A11_Ram 红柱定位。长片可能位于侧臂外壳，尚未从说明书编号中拆出。K06 的弧片与它有邻接关系，不能直接判为同一件或同一转轴。

**建模与复测**　先固定中座、支臂和红柱。分别追踪长片上、下端，检查下缘能否绕过红柱、异形支座和侧缸。留出下方片打开后的空间，再试 K26 的上罩。对侧镜像只作试验，镜头没有逐侧验证。

<a id="K26"></a>

## K26　背部再翻弧罩，露出带纹圆筒

[按组查图与复测](../../observations/video/index.html#card=K26) · [图册第 27 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[F01](../../engineering/assembly/Frame.md#F01)　[M01](../../engineering/assembly/Combined.md#M01)　[M03](../../engineering/assembly/Combined.md#M03)　[M20–M23](../../engineering/assembly/Combined.md#M20)

**定位件**　`F03_A` `F03_B` `F03_C` `F03_Link_L/R` `A27` `A11_Ram` `F01_L/R`

**实拍**　下方长片已经伸出。手指换到同侧弧罩上沿向下拨，光滑弧面离开圆柱，露出一圈细竖纹。中央一叠深色散热片仍立在两圆筒之间。末帧同时看到弧罩与下方长片分处不同高度。

| [V4 00:08.200](../../observations/video/Timecodes.md#v4_00246) | [V4 00:08.600](../../observations/video/Timecodes.md#v4_00258) |
| --- | --- |
| [V4 00:08.200 下片打开，上罩未动](../../observations/video/Timecodes.md#v4_00246) | [V4 00:08.600 手指从上沿接近](../../observations/video/Timecodes.md#v4_00258) |
| 下片打开，上罩未动 | 手指从上沿接近 |

| [V4 00:08.900](../../observations/video/Timecodes.md#v4_00267) | [V4 00:09.100](../../observations/video/Timecodes.md#v4_00273) |
| --- | --- |
| [V4 00:08.900 接触弧罩顶边](../../observations/video/Timecodes.md#v4_00267) | [V4 00:09.100 罩体向下翻离圆柱](../../observations/video/Timecodes.md#v4_00273) |
| 接触弧罩顶边 | 罩体向下翻离圆柱 |

| [V4 00:09.400](../../observations/video/Timecodes.md#v4_00282) | [V4 00:09.700](../../observations/video/Timecodes.md#v4_00291) |
| --- | --- |
| [V4 00:09.400 圆筒竖纹露出](../../observations/video/Timecodes.md#v4_00282) | [V4 00:09.700 对侧外罩保持闭合](../../observations/video/Timecodes.md#v4_00291) |
| 圆筒竖纹露出 | 对侧外罩保持闭合 |

**现有工程**　历史工程记录（图组文稿 7effdb1，弧罩和内筒的机构版本待核）。用 F03_A 及 F03_B／C 的后部区域定位，按 K25 下片、K26 弧罩、带纹内筒三层检查。现有摆臂整体转动不能说明两片外壳能分别开合。金色圆饰只作观察基准，未确认它就是铰轴。

**建模与复测**　做两个独立的临时活动体，先开长片再开弧罩，检查弧罩内壁与带纹筒、侧边与中央散热片、下沿与已开长片。再在模型中试换序。只有两条路径的接触记录能判断先后是否为硬性约束。

<a id="K27"></a>

## K27　后脑白盖下翻，内部双框留位

[按组查图与复测](../../observations/video/index.html#card=K27) · [图册第 28 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A02](../../engineering/assembly/Armor.md#A02)　[M25](../../engineering/assembly/Combined.md#M25)　[M31–M32](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`A01_D` `A01_C` `A01_Frame` `A01_L/R` `F04` `F05` `A27` `F15`

**实拍**　后方正视。白盖正中虽有一道竖线，两边随同一次手动操作整体下翻。上缘先离开后箍，露出两块金属纹面和中间深色竖槽。内面朝上时，盖体伸到黄领后方。没有看到内部双框一起翻出。

| [V4 00:09.933](../../observations/video/Timecodes.md#v4_00298) | [V4 00:10.167](../../observations/video/Timecodes.md#v4_00305) |
| --- | --- |
| [V4 00:09.933 后盖合起，观察中央竖线](../../observations/video/Timecodes.md#v4_00298) | [V4 00:10.167 上缘离开后箍](../../observations/video/Timecodes.md#v4_00305) |
| 后盖合起，观察中央竖线 | 上缘离开后箍 |

| [V4 00:10.400](../../observations/video/Timecodes.md#v4_00312) | [V4 00:10.600](../../observations/video/Timecodes.md#v4_00318) |
| --- | --- |
| [V4 00:10.400 露出左右金属纹面](../../observations/video/Timecodes.md#v4_00312) | [V4 00:10.600 白盖经过斜开位](../../observations/video/Timecodes.md#v4_00318) |
| 露出左右金属纹面 | 白盖经过斜开位 |

| [V4 00:10.867](../../observations/video/Timecodes.md#v4_00326) | [V4 00:11.233](../../observations/video/Timecodes.md#v4_00337) |
| --- | --- |
| [V4 00:10.867 盖内表面转向上方](../../observations/video/Timecodes.md#v4_00326) | [V4 00:11.233 下翻后停在黄领上方](../../observations/video/Timecodes.md#v4_00337) |
| 盖内表面转向上方 | 下翻后停在黄领上方 |

**现有工程**　历史工程记录（v0.3.0 M32 六动作，后续五动作工况见[复测表 T08](../../observations/video/Retest.csv)）。M31 装 F04、F05 和 A01_C。M32 第 5–6 动作装 A01_D 再合盖。当前可用单件绕下横轴转动做基线，不能仅凭外侧刻线把它拆成左右门。拆出时沿轴槽退出是另一种动作。

**建模与复测**　固定头架，先看白盖两上角相对后箍的轨迹，再查下沿与领框、背部双罩和颈杆。开位叠加轻微仰头时复测最小后间隙。关盖时优先试 K18 的先侧后背顺序。

<a id="K28"></a>

## K28　侧甲前缘先离开，耳部逐步露出

[按组查图与复测](../../observations/video/index.html#card=K28) · [图册第 29 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A06](../../engineering/assembly/Armor.md#A06)　[M25](../../engineering/assembly/Combined.md#M25)　[M31–M33](../../engineering/assembly/Combined.md#M31)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`A01_L/R` `A01_Arm_L/R` `A01_Frame` `A01_C` `A13` `A19` `A20` `F07` `F08`

**实拍**　看五道开孔的白色外板。手抓在百叶区，外板前缘先离开面颊，随后整块向外摆，露出原来被遮住的侧框。后方仍有连接。下一镜两侧都已打开，另一侧的实际展开过程被剪去。

| [V4 00:11.533](../../observations/video/Timecodes.md#v4_00346) | [V4 00:11.933](../../observations/video/Timecodes.md#v4_00358) |
| --- | --- |
| [V4 00:11.533 手握有百叶孔的白侧甲](../../observations/video/Timecodes.md#v4_00346) | [V4 00:11.933 前缘开始离开颊板](../../observations/video/Timecodes.md#v4_00358) |
| 手握有百叶孔的白侧甲 | 前缘开始离开颊板 |

| [V4 00:12.333](../../observations/video/Timecodes.md#v4_00370) | [V4 00:12.767](../../observations/video/Timecodes.md#v4_00383) |
| --- | --- |
| [V4 00:12.333 炮罩下方形成开缝](../../observations/video/Timecodes.md#v4_00370) | [V4 00:12.767 露出耳部圆件与金属层](../../observations/video/Timecodes.md#v4_00383) |
| 炮罩下方形成开缝 | 露出耳部圆件与金属层 |

| [V4 00:13.467](../../observations/video/Timecodes.md#v4_00404) | [V4 00:14.033](../../observations/video/Timecodes.md#v4_00421) |
| --- | --- |
| [V4 00:13.467 侧甲移至耳部外侧](../../observations/video/Timecodes.md#v4_00404) | [V4 00:14.033 后端连接仍在头后方](../../observations/video/Timecodes.md#v4_00421) |
| 侧甲移至耳部外侧 | 后端连接仍在头后方 |

**现有工程**　历史工程记录（v0.3.0 M32 装配表，所引首碰为 [v0.3.2 面柱专项 T04](MaskSpine.md#T04)，母件库 d1c99ee0）。用 A01_Arm_L／R 的后轴及前端方肩建立两个跟踪点。M32 只规定装配时的套入及合拢。现有 T04 合体单侧外摆试算中，A01_L 约 0.028° 即碰 A13，显示当前闭合姿态还不能直接复现实拍。

**建模与复测**　分别比较后轴单转、先微移再转、臂端二次摆动三种假设。记录前缘越过眉檐和颊板时的首碰，保持方肩仍有足够插深。对照 K18 反向合缝，不能仅靠扩大耳部空腔解决。

<a id="K29"></a>

## K29　额部起手时，先看眉檐下方的缝

[按组查图与复测](../../observations/video/index.html#card=K29) · [图册第 30 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A08–A09](../../engineering/assembly/Armor.md#A08)　[M27–M29](../../engineering/assembly/Combined.md#M27)　[M34–M35](../../engineering/assembly/Combined.md#M34)

**定位件**　`A12` `A13` `A14` `A15` `A16` `A17` `A18` `F09` `F10` `F11` `F14`

**实拍**　双方手指分别扶住头侧和额心。前额附近出现小幅错位，眼窗下方可见金属结构。口播提到天线向前的动作阻力较大。手指遮住了结合部，这些帧只能标出施力区与相对变化。

| [V4 00:14.200](../../observations/video/Timecodes.md#v4_00426) | [V4 00:14.633](../../observations/video/Timecodes.md#v4_00439) |
| --- | --- |
| [V4 00:14.200 侧甲已开，手伸向眉檐](../../observations/video/Timecodes.md#v4_00426) | [V4 00:14.633 一手稳住炮罩一侧](../../observations/video/Timecodes.md#v4_00439) |
| 侧甲已开，手伸向眉檐 | 一手稳住炮罩一侧 |

| [V4 00:15.067](../../observations/video/Timecodes.md#v4_00452) | [V4 00:15.400](../../observations/video/Timecodes.md#v4_00462) |
| --- | --- |
| [V4 00:15.067 从红色额心下方托住](../../observations/video/Timecodes.md#v4_00452) | [V4 00:15.400 眉檐下出现空隙](../../observations/video/Timecodes.md#v4_00462) |
| 从红色额心下方托住 | 眉檐下出现空隙 |

| [V4 00:15.733](../../observations/video/Timecodes.md#v4_00472) | [V4 00:15.967](../../observations/video/Timecodes.md#v4_00479) |
| --- | --- |
| [V4 00:15.733 手移开看眼窗下沿](../../observations/video/Timecodes.md#v4_00472) | [V4 00:15.967 金属细节仍露在面罩上方](../../observations/video/Timecodes.md#v4_00479) |
| 手移开看眼窗下沿 | 金属细节仍露在面罩上方 |

**现有工程**　历史工程记录（v0.3.0 合体装配表）。M34 将白色眉檐 A13、额心 A14 和外翼组装。M35 由 A12 定位。以红色眼框 A17、白面罩 A18、炮管孔分别作参照，不能把出现的窄缝直接认定为眼罩升降或面罩已完成下翻。

**建模与复测**　将起手过程和 K30 的明显前移区分开。记录 A13 相对 A17 的间隔、A14 相对炮口的前后量，检查是否先解除定位或仅有间隙。没有根部近照前，不增加独立的眼窗驱动。

<a id="K30"></a>

## K30　外天线前移后露出内层双翼

[按组查图与复测](../../observations/video/index.html#card=K30) · [图册第 31 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A08–A09](../../engineering/assembly/Armor.md#A08)　[M28–M29](../../engineering/assembly/Combined.md#M28)　[M34–M35](../../engineering/assembly/Combined.md#M34)

**定位件**　`A12` `A13` `A14` `A15` `A16` `F09` `F10` `F11` `F12` `A02_C`

**实拍**　黑灰内翼处在头架一侧，白色外翼随红色额心向前移。松手后能分辨两层天线和额心后方的开口。讲解者明确表示对操作方法没有把握。不能由停留在前位推断存在专用定位卡点。

| [V4 00:16.300](../../observations/video/Timecodes.md#v4_00489) | [V4 00:17.767](../../observations/video/Timecodes.md#v4_00533) |
| --- | --- |
| [V4 00:16.300 再捏住红色额心](../../observations/video/Timecodes.md#v4_00489) | [V4 00:17.767 另一手固定白色头架](../../observations/video/Timecodes.md#v4_00533) |
| 再捏住红色额心 | 另一手固定白色头架 |

| [V4 00:19.467](../../observations/video/Timecodes.md#v4_00584) | [V4 00:20.333](../../observations/video/Timecodes.md#v4_00610) |
| --- | --- |
| [V4 00:19.467 额心被手遮住](../../observations/video/Timecodes.md#v4_00584) | [V4 00:20.333 外翼根部与内翼错开](../../observations/video/Timecodes.md#v4_00610) |
| 额心被手遮住 | 外翼根部与内翼错开 |

| [V4 00:21.100](../../observations/video/Timecodes.md#v4_00633) | [V4 00:22.067](../../observations/video/Timecodes.md#v4_00662) |
| --- | --- |
| [V4 00:21.100 外翼向前，内层尖端露出](../../observations/video/Timecodes.md#v4_00633) | [V4 00:22.067 额心后方可见灰色双孔](../../observations/video/Timecodes.md#v4_00662) |
| 外翼向前，内层尖端露出 | 额心后方可见灰色双孔 |

**现有工程**　历史工程记录（v0.3.0 合体装配表，成品局部前移的机构版本待核）。检查 A15 对 F10、A16 对 F11，另查 A12 在内天线根座附近的有效插深。M35 的完整装入／退出路径与成品的部分前移可能共享方向。V4 尚不能区分止挡滑动、局部松脱或转动。

**建模与复测**　先将内天线固定，试整组沿头部局部前向移动。分别记录内外翼根、白眉檐两端、定位键末端的相对距离。前位若已完全失去啮合，应标成可拆展示。禁止用拔出的终点充当正常开度。

<a id="K31"></a>

## K31　顶盖后翻后，前窗再向前放低

[按组查图与复测](../../observations/video/index.html#card=K31) · [图册第 32 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[F08](../../engineering/assembly/Frame.md#F08)　[M24](../../engineering/assembly/Combined.md#M24)　[M35–M36](../../engineering/assembly/Combined.md#M35)

**定位件**　`A02_A` `A02_A_R` `A02_B` `A02_C` `F13` `A04` `F08` `A14` `A26`

**实拍**　用红色透光窗和白盖后端区分两个动作。先向后掀开大顶盖，前窗仍直立。再从前窗顶面施力，窗面朝下方倾斜，后方黑红机构露出。V4 没有完整显示 F13 主体从低位上升的过程。

| [V4 00:22.567](../../observations/video/Timecodes.md#v4_00677) | [V4 00:22.867](../../observations/video/Timecodes.md#v4_00686) |
| --- | --- |
| [V4 00:22.567 外天线已前移，手到顶盖](../../observations/video/Timecodes.md#v4_00677) | [V4 00:22.867 后方白盖向上抬](../../observations/video/Timecodes.md#v4_00686) |
| 外天线已前移，手到顶盖 | 后方白盖向上抬 |

| [V4 00:23.333](../../observations/video/Timecodes.md#v4_00700) | [V4 00:24.333](../../observations/video/Timecodes.md#v4_00730) |
| --- | --- |
| [V4 00:23.333 顶盖竖起，红色前窗仍朝前](../../observations/video/Timecodes.md#v4_00700) | [V4 00:24.333 指尖转到前窗上沿](../../observations/video/Timecodes.md#v4_00730) |
| 顶盖竖起，红色前窗仍朝前 | 指尖转到前窗上沿 |

| [V4 00:25.267](../../observations/video/Timecodes.md#v4_00758) | [V4 00:25.867](../../observations/video/Timecodes.md#v4_00776) |
| --- | --- |
| [V4 00:25.267 前窗倾斜，背后红管显露](../../observations/video/Timecodes.md#v4_00758) | [V4 00:25.867 前窗放低，后盖仍立起](../../observations/video/Timecodes.md#v4_00776) |
| 前窗倾斜，背后红管显露 | 前窗放低，后盖仍立起 |

**现有工程**　历史工程记录（[v0.3.2 面柱专项 T03](MaskSpine.md#T03)，母件库 d1c99ee0，前额上窗为临时几何）。K07、K08 有 F13 提升的证据。此处尤其要分开 A02_B 后翻、A02_C 前窗倾转与 F13 升起。T03 中假定整块前额件直接转动会先碰 A14，只有上窗转动仍是临时几何假设。

**建模与复测**　对照 V1 与 V4，分别试先移外翼和先开大盖。跟踪前窗上沿与下唇，查下唇是否留在同一轴位。前窗、红管和眉檐三者逐对扫查。收拢时复查 K19 的后端落槽和盖前端高差。

<a id="K32"></a>

## K32　白炮罩翻起，炮管仍留在头架

[按组查图与复测](../../observations/video/index.html#card=K32) · [图册第 33 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A05](../../engineering/assembly/Armor.md#A05)　[A07](../../engineering/assembly/Armor.md#A07)　[M30](../../engineering/assembly/Combined.md#M30)　[M33](../../engineering/assembly/Combined.md#M33)　[M35](../../engineering/assembly/Combined.md#M35)

**定位件**　`A03` `A04` `A09` `A10` `F07` `F08` `A02_B` `A02_C` `F13`

**实拍**　白罩原先套在炮口外围。手接触罩体后，白色孔缘离开炮口，末帧可同时看到空孔和原位的金属色炮管。两侧出现在同一开位，手与切镜遮挡了起动先后，不能推断有同步连杆。

| [V4 00:25.633](../../observations/video/Timecodes.md#v4_00769) | [V4 00:26.067](../../observations/video/Timecodes.md#v4_00782) |
| --- | --- |
| [V4 00:25.633 白罩仍包住金属炮口](../../observations/video/Timecodes.md#v4_00769) | [V4 00:26.067 手指接近两侧外罩](../../observations/video/Timecodes.md#v4_00782) |
| 白罩仍包住金属炮口 | 手指接近两侧外罩 |

| [V4 00:26.333](../../observations/video/Timecodes.md#v4_00790) | [V4 00:26.567](../../observations/video/Timecodes.md#v4_00797) |
| --- | --- |
| [V4 00:26.333 白罩抬离炮管](../../observations/video/Timecodes.md#v4_00790) | [V4 00:26.567 圆孔与炮口错开](../../observations/video/Timecodes.md#v4_00797) |
| 白罩抬离炮管 | 圆孔与炮口错开 |

| [V4 00:26.933](../../observations/video/Timecodes.md#v4_00808) | [V4 00:28.067](../../observations/video/Timecodes.md#v4_00842) |
| --- | --- |
| [V4 00:26.933 两只罩抬起，内侧露出](../../observations/video/Timecodes.md#v4_00808) | [V4 00:28.067 松手后对照炮罩内面和炮管](../../observations/video/Timecodes.md#v4_00842) |
| 两只罩抬起，内侧露出 | 松手后对照炮罩内面和炮管 |

**现有工程**　历史工程记录（v0.3.0 合体炮管与炮罩装配步骤）。M30 先将 A10／A09 接入 F08／F07，M33 再安装 A04／A03。优先把炮管固定在内框，给外罩独立试验姿态。上方已经打开的 A02_B、放低的前窗和红管都是相邻限制。

**建模与复测**　绕候选支点扫查罩孔近端与炮管口的相对距离。若绕轴立即相交，先核查罩体是否有短距离退出。另测高位外罩与后翻顶盖、对侧罩是否相碰，回位时查炮孔是否重新对心。

<a id="K33"></a>

## K33　侧甲已让开，再展开面颊窄板

[按组查图与复测](../../observations/video/index.html#card=K33) · [图册第 34 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A03–A04](../../engineering/assembly/Armor.md#A03)　[M26–M27](../../engineering/assembly/Combined.md#M26)　[M32](../../engineering/assembly/Combined.md#M32)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`A19` `A20` `A21` `A18` `A01_L/R` `A17` `F14` `F07` `F08`

**实拍**　先找已经远离耳部的大侧甲，再看红色眼框下的窄白板。指尖拨开后，面罩两侧能看到黑色斜肋。中央白面罩仍处在上位。狭窄颊板和带百叶的大侧甲属于两层。

| [V4 00:28.600](../../observations/video/Timecodes.md#v4_00858) | [V4 00:28.767](../../observations/video/Timecodes.md#v4_00863) |
| --- | --- |
| [V4 00:28.600 大侧甲已开，中央面罩仍合](../../observations/video/Timecodes.md#v4_00858) | [V4 00:28.767 指尖靠近眼窗下侧](../../observations/video/Timecodes.md#v4_00863) |
| 大侧甲已开，中央面罩仍合 | 指尖靠近眼窗下侧 |

| [V4 00:28.967](../../observations/video/Timecodes.md#v4_00869) | [V4 00:29.200](../../observations/video/Timecodes.md#v4_00876) |
| --- | --- |
| [V4 00:28.967 窄颊板边缘出现黑缝](../../observations/video/Timecodes.md#v4_00869) | [V4 00:29.200 颊板向外移开](../../observations/video/Timecodes.md#v4_00876) |
| 窄颊板边缘出现黑缝 | 颊板向外移开 |

| [V4 00:29.567](../../observations/video/Timecodes.md#v4_00887) | [V4 00:30.000](../../observations/video/Timecodes.md#v4_00900) |
| --- | --- |
| [V4 00:29.567 金属肋纹显露](../../observations/video/Timecodes.md#v4_00887) | [V4 00:30.000 正视确认两颊与中央分离](../../observations/video/Timecodes.md#v4_00900) |
| 金属肋纹显露 | 正视确认两颊与中央分离 |

**现有工程**　历史工程记录（v0.3.0 M26 与 [v0.3.2 面柱专项 T04](MaskSpine.md#T04)，母件库 d1c99ee0）。按 M26，A19／A20 绕 A21 两侧立轴摆动，F14 位于后方。现有 T04 中闭侧甲单开颊板会顶同侧外甲。即使假定侧甲已开，左颊仍会早期遇 F08，右侧也要核查 F07。

**建模与复测**　固定侧甲于实拍开位，分别对左右颊板做小步扫掠。记录颊板背肋对内框、板尖对中央面罩的第一处接触。先找支点和偏置，再评估拆件。两颊可独立定位，不预设镜像同步。

<a id="K34"></a>

## K34　白面罩随红下巴翻到颈前

[按组查图与复测](../../observations/video/index.html#card=K34) · [图册第 35 页（见文字索引）](VideoMechanisms.md)

**合体成品**　[A03–A04](../../engineering/assembly/Armor.md#A03)　[M25–M27](../../engineering/assembly/Combined.md#M25)　[M36](../../engineering/assembly/Combined.md#M36)

**定位件**　`A18` `A26` `A17` `A19` `A20` `F14` `A28` `A31` `F06`

**实拍**　正视固定镜头中，面罩上沿先向外离开眼窗，再向下翻。白壳和红下巴共同移动，眼窗与金属色面部留在头架上。手移开后能看见红色连接臂、白壳内侧及其后面的金色双杆。

| [V4 00:30.100](../../observations/video/Timecodes.md#v4_00903) | [V4 00:30.467](../../observations/video/Timecodes.md#v4_00914) |
| --- | --- |
| [V4 00:30.100 面罩居中，两颊已开](../../observations/video/Timecodes.md#v4_00903) | [V4 00:30.467 手指从面罩上沿施力](../../observations/video/Timecodes.md#v4_00914) |
| 面罩居中，两颊已开 | 手指从面罩上沿施力 |

| [V4 00:30.700](../../observations/video/Timecodes.md#v4_00921) | [V4 00:31.000](../../observations/video/Timecodes.md#v4_00930) |
| --- | --- |
| [V4 00:30.700 面罩上端离开眼窗](../../observations/video/Timecodes.md#v4_00921) | [V4 00:31.000 中央金属格栅逐步露出](../../observations/video/Timecodes.md#v4_00930) |
| 面罩上端离开眼窗 | 中央金属格栅逐步露出 |

| [V4 00:31.533](../../observations/video/Timecodes.md#v4_00946) | [V4 00:32.467](../../observations/video/Timecodes.md#v4_00974) |
| --- | --- |
| [V4 00:31.533 白壳内面朝上](../../observations/video/Timecodes.md#v4_00946) | [V4 00:32.467 下巴悬在双杆前方](../../observations/video/Timecodes.md#v4_00974) |
| 白壳内面朝上 | 下巴悬在双杆前方 |

**现有工程**　历史工程记录（v0.3.0 M25 与 [v0.3.2 面柱专项 T04](MaskSpine.md#T04)，母件库 d1c99ee0）。对照 M25，A18 在 A26 下端定位。T04 中 A18 单动往返 0–90° 对所列相邻件采样无碰。此结果只覆盖指定姿态，不能说明两颊、侧甲以及颈部倾斜同时参与时都能通过。

**建模与复测**　以 A17 下沿为静止基准，跟踪面罩上缘、红臂根部及最低点。检查半开位对 F14、全开位对 F06 和领框。另测闭合时上缘是否顶眼窗。V4 没录回程，应把逆向顺序标为待测。

<a id="K35"></a>

## K35　全开近景核对面部前后层次

[按组查图与复测](../../observations/video/index.html#card=K35) · [图册第 36 页（见文字索引）](VideoMechanisms.md)

**合体全开**　[M25–M30](../../engineering/assembly/Combined.md#M25)　[M32–M36](../../engineering/assembly/Combined.md#M32)

**定位件**　`A01_L/R` `A01_Arm_L/R` `A17` `A18` `A19` `A20` `F14` `A03` `A04` `A15` `A16` `F10` `F11`

**实拍**　正面能分清眼窗、中部金属格栅、两侧窄颊板和向下的面罩。切到斜前方后，耳部立面、侧甲内壁、炮管和翻起的白罩分层可见。视角切换本身不能作为某个零件又动了一次的证据。

| [V4 00:32.133](../../observations/video/Timecodes.md#v4_00964) | [V4 00:32.733](../../observations/video/Timecodes.md#v4_00982) |
| --- | --- |
| [V4 00:32.133 松手前看红色下颌连接](../../observations/video/Timecodes.md#v4_00964) | [V4 00:32.733 正面比较两侧露出宽度](../../observations/video/Timecodes.md#v4_00982) |
| 松手前看红色下颌连接 | 正面比较两侧露出宽度 |

| [V4 00:33.233](../../observations/video/Timecodes.md#v4_00997) | [V4 00:33.567](../../observations/video/Timecodes.md#v4_01007) |
| --- | --- |
| [V4 00:33.233 正面确认眼窗与内构中线](../../observations/video/Timecodes.md#v4_00997) | [V4 00:33.567 斜面看颊板和炮管](../../observations/video/Timecodes.md#v4_01007) |
| 正面确认眼窗与内构中线 | 斜面看颊板和炮管 |

| [V4 00:34.833](../../observations/video/Timecodes.md#v4_01045) | [V4 00:36.267](../../observations/video/Timecodes.md#v4_01088) |
| --- | --- |
| [V4 00:34.833 从侧前方看耳部空隙](../../observations/video/Timecodes.md#v4_01045) | [V4 00:36.267 比较下翻面罩与黄领距离](../../observations/video/Timecodes.md#v4_01088) |
| 从侧前方看耳部空隙 | 比较下翻面罩与黄领距离 |

**现有工程**　历史工程记录（图组文稿 7effdb1，组合开位为拟议检查，适用模型版本待核）。用 K28、K30–K34 的开位组合检查。外层侧甲最远离头架，颊板夹在外甲与 F14 之间。A17 在上、A18 在下。前后顺序按可见遮挡关系判断，不能用透视图直接求壳厚或铰轴深度。

**建模与复测**　保存正面和斜前两个匹配视角。从同一套装配同时渲染，逐层开关外甲、颊板和内构。若正面轮廓相合而侧面间隙偏大，先复核关节中心和内侧偏置，不要分别缩放各层。

<a id="K36"></a>

## K36　全开转台检查门、头甲与底座

[按组查图与复测](../../observations/video/index.html#card=K36) · [图册第 37 页（见文字索引）](VideoMechanisms.md)

**合体全开**　[M08](../../engineering/assembly/Combined.md#M08)　[M13–M14](../../engineering/assembly/Combined.md#M13)　[M19](../../engineering/assembly/Combined.md#M19)　[M21–M24](../../engineering/assembly/Combined.md#M21)　[M32–M36](../../engineering/assembly/Combined.md#M32)

**定位件**　`C17` `C02_A` `C25` `C26` `A28` `A31` `A01_D` `A01_L/R` `A02_B` `A18` `F01_L/R` `F16_L/R` `F21_L/R`

**实拍**　成品以展开姿态转过镜头。灰色门板从蓝条下方前伸，滑舱位于下方，后脑盖朝身后伸出。斜侧可见肩盘和落到底座的红缸。镜头切到侧后时部分天线、底座已出画，不能据此量整机外包尺寸。

| [V4 00:37.000](../../observations/video/Timecodes.md#v4_01110) | [V4 00:39.167](../../observations/video/Timecodes.md#v4_01175) |
| --- | --- |
| [V4 00:37.000 斜前方看胸门与座舱](../../observations/video/Timecodes.md#v4_01110) | [V4 00:39.167 前方看侧甲宽度](../../observations/video/Timecodes.md#v4_01175) |
| 斜前方看胸门与座舱 | 前方看侧甲宽度 |

| [V4 00:40.667](../../observations/video/Timecodes.md#v4_01220) | [V4 00:43.467](../../observations/video/Timecodes.md#v4_01304) |
| --- | --- |
| [V4 00:40.667 正面看头胸中线](../../observations/video/Timecodes.md#v4_01220) | [V4 00:43.467 另一斜向看门板突出量](../../observations/video/Timecodes.md#v4_01304) |
| 正面看头胸中线 | 另一斜向看门板突出量 |

| [V4 00:47.333](../../observations/video/Timecodes.md#v4_01420) | [V4 00:50.367](../../observations/video/Timecodes.md#v4_01511) |
| --- | --- |
| [V4 00:47.333 侧面看前门和后脑盖](../../observations/video/Timecodes.md#v4_01420) | [V4 00:50.367 侧后方看领框后缘与后盖](../../observations/video/Timecodes.md#v4_01511) |
| 侧面看前门和后脑盖 | 侧后方看领框后缘与后盖 |

**现有工程**　历史工程记录（v0.3.0 M36，图组文稿 7effdb1 所提组合姿态的适用模型版本待核）。把 M36 的头身对接、胸门、滑舱及头部开位合并成一个检查姿态。转台带动整机换视角。黄领、格架和肩盘应共同转动，不能把相机相对运动解释为颈部又偏航或肩盘自行旋转。

**建模与复测**　回放开合路径之外再保留一套全开静态检查。对照正面总宽、侧面前伸、后盖最低点和胸门下净高。最后检查支撑投影与重心。实拍成品能展示这个姿态，当前模型仍需验证整条到达与复位路径。

<a id="neck"></a>

## 颈部取点与支点表

[回到 K04](#K04) · [手工取点 CSV](../../observations/video/NeckView.csv) · [已有俯仰数据](../../engineering/assembly/Pitch.csv)

### 侧倾的画面证据

在 V1 原图上人工取点，原点为左上，向右为正 x，向下为正 y，单位为像素。左右均按画面。两炮口取黑孔中心，黄梁取上表面两枚小方形银色标记的中心。两条线各从左向右取角，再用炮口角减去黄梁角。

| V1 时间 | 炮口中心 | 黄梁标记 | 相对倾角 |
| --- | --- | --- | --- |
| 03:16.700 | (147, 336) → (378, 282) | (225, 839) → (420, 843) | -14.3° |
| 03:17.467 | (266, 284) → (499, 315) | (237, 836) → (431, 846) | +4.6° |

### 转头的画面证据

取红下巴下缘中点的 x，减去颈前两根金色杆顶端中点的 x，再除以两枚银色标记的水平间距。正值指画面右。接近回中时仍有少量偏差，反映拍摄视角和手动定位误差。

| V1 时间 | 下巴 x − 双杆中点 x | 标记间距 px | 水平差 | 归一化偏移 |
| --- | --- | --- | --- | --- |
| 03:18.133 | 438 − 381 | 208 | +57 px | +0.27 |
| 03:18.833 | 326 − 376 | 207 | -50 px | -0.24 |
| 03:19.833 | 340 − 350 | 207 | -10 px | -0.05 |

手工点选可能有数像素偏差。比较符号和姿态变化即可。手持镜头有透视、遮挡和视差，这两项都不能换算成实物限位、球心位置或绝对长度。建模时可用同一机位复拍，检查倾斜方向和偏移趋势是否相符。

### 逐杆求解的起点

| 位置 | 套筒，左 ／ 右 | 下轴座，左 ／ 右 |
| --- | --- | --- |
| 内构 · 前 | F19 ／ F20 | F03_C ／ F03_B |
| 内构 · 后 | F21_L ／ F21_R | F21_Foot_L ／ F21_Foot_R |
| 合体 · 前 | F19 ／ F20 | C08 ／ C07 |
| 合体 · 后 | F18_L ／ F18_R | F03_C ／ F03_B |

以主球心 c 为中心，给定试验旋转 R，先算每个上球心 p′ = c + R(p − c)。将 p′ 投影到本形态对应的下销轴线得到 q′，杆长变化为 |p′ − q′| 与中位长度之差。另查 q′ 是否超出销的有效支撑段、缸体能否绕该销实现所需方向。仅算出长度不能证明机构可动。

<a id="checks"></a>

## 建模复测顺序

PDF 第 40 页附录 C 保留最初提出的工况。按模型版本查已测动作和剩余缺口，见[附录 C 分项进展](../../observations/video/AppendixC.md)及[逐项复测表](../../observations/video/Retest.csv)。

| 复测 | 起始状态 | 动作顺序 | 应记录的数据 |
| --- | --- | --- | --- |
| T01 · K01–04 | 装好头颈，领框固定 | 俯仰回零，单轴侧倾回零，单轴偏航回零，最后叠加 | 各杆最短重叠量、下销剩余长度、最先接触的零件及姿态 |
| T02 · K05–06 | 同一框架分阶段加件 | M04 → M06 → M09。M23 后再单独拨翻片 | 上下孔心差、支柱长度变化、翻片与盘背最小间隙 |
| T03 · K07–09 | 内构和合体各做一次 | 顶盖、前额让位后升降 F13。天线与炮罩分别单动 | 支点轨迹、顶件啮合量、炮口与孔缘距离、复盖齐平度 |
| T04 · K10–11 | M36 后头部先回正 | 后盖、侧甲、两颊和下巴先单动再组合，逆序合拢 | 首碰边缘、无载与松手缝宽、卡扣是否保持 |
| T05 · K12–14 | 独立驾驶舱已装底座 | 固定底座压低机首。回正后开盖，取人、装回、关盖 | 转轴轨迹、机首离地量、轴槽保持、手脚与仪表间隙 |
| T06 · K15 | 标准合体闭舱 | 开门，拉出，回推到锁位，关门。另试门未全开 | 门角、滑座位移、止挡接触、回推能否闭门 |
| T07 · K16 | 另存换装副本 | 轮架与透明盖分别单独试装。复做开门和拉舱 | 轴距、轮架扫掠、盖内净高、能否回锁或只能展示 |

### 新增动作复测

| 复测 | 起始状态 | 动作顺序 | 应记录的数据 |
| --- | --- | --- | --- |
| T08 · K17–18 | 半开与闭合各一次 | 单侧试开，先收侧甲再合后盖。数字副本对照反序 | 松手缝宽、接触边、两侧活动臂插深 |
| T09 · K19 | F13 后端落槽 | 与搭在框边的数字副本对照复盖。核对 T03 | 凸起归属、前唇高差、盖轴和孔位 |
| T10 · K20 | 卸头保留颈座 | 四杆分别回中和偏转，逐根定位首次松动处 | 杆号、球窝包入量、套深、下销余量 |
| T11 · K21 | 头颈回正 | 保持颈座，双槽一同入位，再复查偏斜与回位 | 两侧插深、松脱层级、头架保持力 |
| T12 · K22 | 标准和换盖各一套 | 对照实体门与透明盖，另试瞄准镜装回和取下 | 瞄准镜顶隙、盖缘和门轴、留件去向 |
| T13 · K23–24 | 标准合体闭舱 | 先开门再前拉。反向推回后关门，另查半开位 | 门角、滑座位移、尾部余量、回锁 |
| T14 · K25–26 | 背部两层闭合 | 先下片再弧罩，保持另一侧不动，反向收回 | 转轴与分件边界、两片叠放及红柱净距 |
| T15 · K27–28 | 后盖与侧甲闭合 | 先下翻后盖再开侧甲。按 K18 收回，对照 T04 | 后箍、眉檐、臂端、领口首碰位置 |
| T16 · K29–30 | 内天线固定 | 跟踪外翼与眉檐前移，检查 A12 是否仍受约束 | 键的剩余插深、前移量、松手位姿 |
| T17 · K31–32 | 额部已让位 | 先开顶盖，放前窗，逐侧试开炮罩。对照 T03 | 额窗枢点、罩孔与炮管、红管及顶盖净距 |
| T18 · K33–34 | 侧甲先让位 | 双颊分别外摆后下翻下巴，逆向收拢。对照 T04 | 内框与眼窗首碰、下颌与颈杆距离 |
| T19 · K35–36 | 上述单动完成 | 保存全开姿态，核对前、侧、后三视角并复位 | 总宽和前后伸出量、重心、能否完整复位 |

**图册编写时的状态**　T01 已有单轴俯仰数字检查，T03、T04 部分动作已有 v0.3.2 的数字结果。T08–T19 当时列为待复测。后续已按动作补录数字结果，仍待实测的项目见[附录 C 分项进展](../../observations/video/AppendixC.md)。V3 中提到的润滑与扩孔未指明位置和尺寸，不能由此统一放大孔径。若只打算展示合体，可在装配前确定形态，减少为换装反复拆卸的次数。

每项从原位开始。单动通过后再叠加，正向与复位都要检查。将首碰件对、姿态、最小间隙、实物批次及新截图编号写进[复测表](../../observations/video/Retest.csv)。未标定的数据留空。按[试件模板](../../engineering/print/Trial.md)另记实物保持力与回弹。

### 后续修订

新增画面在 [Frames.csv](../../observations/video/Frames.csv) 追加一行，填写来源、零基帧号、关联步骤和完整实例 ID。按原图组号修订正文，重排图册时保留 K01–K36。若实物复测推翻当前假设，保留原图并在同组写明修订依据。

按同一文件路径在 [Details.csv](../../observations/video/Details.csv) 补充主体、参照、状态、动作、视角、证据和待查问题。运行 `python scripts/video_query.py --check` 核对引用，再运行 `python scripts/video_index.py` 刷新离线查图页。详细示例见[查询说明](../../observations/video/Query.md)。
