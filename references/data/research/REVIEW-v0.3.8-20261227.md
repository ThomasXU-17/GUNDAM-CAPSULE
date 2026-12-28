# v0.3.8 逐零件评估总览（v0.3.8 vs 第一手资料）

- 评估日期：2026-12-27
- 模型基线：v0.3.8（git `a7a850e`；共享母件库 `assets/Parts.blend` sha256 `6b34db9d…`；113 个 geometry、85 个原册编号）
- 依据：仅官方说明书原图与实拍原帧（及其纯像素裁剪），不采用旧报告、工程表或派生结论。共 85 个编号全部完成独立评估。
- 评估维度：① 零件形状 ② 装配关系；忽略图案、贴纸、涂装等表面细节。
- 记录形式：
  - 逐件评估：`role=auxiliary`、`status=recorded`，ID `EVAL-<编号>-20261227`（修订版 `-R001`），共 89 条（含 3 条修订：Cockpit_01/02/25，及 1 条网格核实 EVAL-Cockpit_02-mesh）；
  - 修改意见：`role=recommendation`、`status=proposed`，ID `REC-<编号>-20261227-NN`，共 35 条；其中 3 条已撤销（`-R001` 回执 status=declined）、1 条被取代（Cockpit_01-01 partial → -02），**当前有效 31 条**。
- 检索方式（GUNDAM-CAPSULE 根目录）：
  - `python -B references/script/ref.py research <编号> --read`：取回该编号全部评估与意见；
  - `python -B references/script/ref.py research <编号> --history`：含历史；
  - 意见处理状态按"同一意见下序号最大的回执"判断（见 references/README.md）。

## 一、总体结论

- **85 个编号中 47 个相符（未发现偏差），38 个存在偏差或问题**（Armor 12、Cockpit 13、Frame 13）。
- 偏差按性质大致分三类：
  1. **结构/分件错误**（最需要处理）：Cockpit_14 后弯管为单管（应为并列双管 4 口）、Cockpit_27/28 延伸段几何完全不符、Frame_07/08_Rim 薄框形状与安装位错误、Frame_15 颈座座顶/球接层次、Cockpit_02 驾驶员与座椅融合、Armor_24/25 支臂缺两处筒座与枢轴错位、Armor_26 面柱过长/销位/孔列、Frame_02 后盖过大、Frame_07/08 缺前上罩壳与泪滴孔、Frame_13 顶置传感器不对称布局、Frame_04/05 后框开角/侧轨对调 等。
  2. **装配位姿错误**（仅调位姿，不改母件）：Cockpit_06 在 Combined 中转错 90°、Cockpit_11/12 在 Cockpit 中反装 180°；疑似项 Cockpit_07/08（Combined 姿态，待网格复核）。
  3. **局部形状/配合偏差**：Armor_01 侧甲百叶/内面 tab、Armor_02 半顶架透窗、Armor_21 颚架凸台/钩、Armor_11 活动柱尾端、Armor_19/20 颊板高度、Cockpit_15 格栅朝向/百叶、Cockpit_29/30 连杆端头、Frame_10/11 内翼锯齿与展角、Frame_19/20 前缸销端、Frame_21 大缸插口 等。
- **已撤销/更正**：Cockpit_02 控制台底孔、舱盖曲率（整帧复核否定）；Cockpit_25 左右/镜像/上下（p06 显示 ⑧ 与 26+28 结合 → 25 在机右；材质探针显示 Combined 百叶朝下，均正确）。

## 二、逐编号结论速查

### Armor（34 件）

| 编号 | 结论 | 要点 / 意见 ID |
| --- | --- | --- |
| Armor_01 | 偏差 | 侧甲百叶应开放方齿 notch＋内面双长圆孔 tab → REC-Armor_01-20261227-01；其余 6 母件相符 |
| Armor_02 | 偏差 | 半顶架透窗应为近端部六边形双三角 → REC-Armor_02-20261227-01；顶盖/前额件相符 |
| Armor_03 | 相符 | — |
| Armor_04 | 相符 | Armor_03 镜像 |
| Armor_05 | 相符 | — |
| Armor_06 | 相符 | 反光箔；无实拍帧，精确尺寸为推定 |
| Armor_07 | 偏差（低） | 肩销筒体缺轴肩/环槽 → REC-Armor_07-20261227-01；轴开槽/倒刺待网格复核 |
| Armor_08 | 相符 | 圆轴开槽/倒刺待网格复核 |
| Armor_09 | 偏差 | 炮管隐藏区全长与后部结构 → REC-Armor_09-20261227-01（含 10） |
| Armor_10 | 偏差 | 同 Armor_09（共用母件镜像） |
| Armor_11 | 偏差 | 活动柱尾端宽 T 形 bar → REC-Armor_11-20261227-01 |
| Armor_12 | 相符 | 下插脚圆孔图版不可辨（证据缺口） |
| Armor_13 | 相符 | — |
| Armor_14 | 相符 | — |
| Armor_15 | 相符 | — |
| Armor_16 | 相符 | V 展幅差异归因红毂/头宽，不按本件改 |
| Armor_17 | 相符 | 开合联动与背面铰筒待网格复核 |
| Armor_18 | 相符 | 下翻行程待网格复核；枢轴座需随 Armor_26 同步 |
| Armor_19 | 偏差 | 颊板竖向覆盖不足 → REC-Armor_19-20261227-01（含 20） |
| Armor_20 | 偏差 | 同 Armor_19（镜像） |
| Armor_21 | 偏差 | 颚架缺中央凸台/两臂外翻钩 → REC-Armor_21-20261227-01 |
| Armor_22 | 相符 | 筒座上仰角待复核 |
| Armor_23 | 装配偏差 | 24/25 下端未入 23 侧翼孔（见 REC-Armor_24-20261227-01） |
| Armor_24 | 偏差 | 支臂四轴布局/杆长/枢轴 → REC-Armor_24-20261227-01（含 25） |
| Armor_25 | 偏差 | 同 Armor_24（共用母件） |
| Armor_26 | 偏差 | 面柱过长/过细、销位过低、孔列 → REC-Armor_26-20261227-01 / -02 |
| Armor_27 | 相符 | — |
| Armor_28 | 相符 | 栅条数 13 vs 约 14–17 待复核 |
| Armor_29 | 相符 | 长高比略高待复核 |
| Armor_30 | 相符 | 同 Armor_29（镜像） |
| Armor_31 | 相符 | 说明书 p13 编号疑为笔误 |
| Armor_32 | 相符 | — |
| Armor_33 | 相符 | — |
| Armor_34 | 相符 | — |

### Cockpit（30 件）

| 编号 | 结论 | 要点 / 意见 ID |
| --- | --- | --- |
| Cockpit_01 | 偏差 | 顶面孔组未贯通至底面 → REC-Cockpit_01-20261227-02（取代 -01；凹腔待核） |
| Cockpit_02 | 偏差 | 驾驶员与座椅融合 → REC-Cockpit_02-20261227-01；底孔/舱盖曲率两疑点已撤销；瞄准镜合体态证据不足 |
| Cockpit_03 | 相符 | — |
| Cockpit_04 | 相符 | 镜像实例 |
| Cockpit_05 | 相符 | 左件 Cockpit_06 另评 |
| Cockpit_06 | 装配偏差 | Combined 姿态转错 90° → REC-Cockpit_06-20261227-01 |
| Cockpit_07 | 疑似装配偏差 | Combined 姿态/落位待网格复核 → REC-Cockpit_07-20261227-01 |
| Cockpit_08 | 疑似装配偏差 | 同 Cockpit_07（镜像） |
| Cockpit_09 | 相符 | 贴纸件，图案忽略；轮廓上宽下窄待复核 |
| Cockpit_10 | 相符 | Combined 留出符合说明书 |
| Cockpit_11 | 偏差 | Cockpit 中反装 180° → REC-Cockpit_11-20261227-01；鼓顶/横杆 → -02 |
| Cockpit_12 | 偏差 | 同 Cockpit_11（共用母件） |
| Cockpit_13 | 相符 | — |
| Cockpit_14 | 重大偏差 | 后弯管应为并列双管 4 口 → REC-Cockpit_14-20261227-01 |
| Cockpit_15 | 偏差 | 格栅面朝外前、百叶斜向 → REC-Cockpit_15-20261227-01 |
| Cockpit_16 | 相符 | — |
| Cockpit_17 | 相符 | 两小门证据不足待复核 |
| Cockpit_18 | 相符 | — |
| Cockpit_19 | 相符 | 两定位销等长 vs 高销朝外待复核 |
| Cockpit_20 | 相符（局部存疑） | 内端壳体块/销位待网格复核 |
| Cockpit_21 | 相符 | — |
| Cockpit_22 | 相符 | 背脊横槽待复核 |
| Cockpit_23 | 相符 | 脚端细部待复核 |
| Cockpit_24 | 相符 | — |
| Cockpit_25 | 相符 | 原 eval-c5 误判已由 EVAL-Cockpit_25-20261227-R001 更正、REC-…-01 撤销 |
| Cockpit_26 | 相符 | — |
| Cockpit_27 | 偏差 | 延伸段几何与位置需重做 → REC-Cockpit_27-20261227-01（含 28） |
| Cockpit_28 | 偏差 | 同 Cockpit_27 |
| Cockpit_29 | 偏差 | 连杆双圆头/六角座卡块/衔接 → REC-Cockpit_29-20261227-01（含 30） |
| Cockpit_30 | 偏差 | 同 Cockpit_29（共用几何） |

### Frame（21 件）

| 编号 | 结论 | 要点 / 意见 ID |
| --- | --- | --- |
| Frame_01 | 相符 | — |
| Frame_02 | 偏差 | 内构后盖过大（并入 07/08 瓦片带）→ REC-Frame_02-20261227-01 |
| Frame_03 | 相符 | 六母件 |
| Frame_04 | 偏差 | 上内角开口、非对称侧轨对调 → REC-Frame_04-20261227-01（含 05） |
| Frame_05 | 偏差 | 同 Frame_04（镜像） |
| Frame_06 | 相符 | — |
| Frame_07 | 偏差 | 缺前上罩壳/泪滴孔 → REC-Frame_07-20261227-01；Rim 薄框错误 → -02（含 08） |
| Frame_08 | 偏差 | 同 Frame_07（镜像） |
| Frame_09 | 偏差 | 缺 4 方孔、偏扁宽 → REC-Frame_09-20261227-01 |
| Frame_10 | 偏差 | 阶梯段/根部 → REC-Frame_10-20261227-01（含 11） |
| Frame_11 | 偏差 | 根部/展角 → REC-Frame_11-20261227-01 |
| Frame_12 | 相符 | — |
| Frame_13 | 偏差 | 不对称布局/护罩/底座 → REC-Frame_13-20261227-01 |
| Frame_14 | 相符 | — |
| Frame_15 | 偏差 | 颈座座顶/球接层次 → REC-Frame_15-20261227-01 |
| Frame_16 | 相符 | 伸缩行程待复核 |
| Frame_17 | 相符 | — |
| Frame_18 | 相符 | 圆靴/销简化待复核 |
| Frame_19 | 偏差 | 前缸销端（偏置舌片+灰销）→ REC-Frame_19-20261227-01（含 20） |
| Frame_20 | 偏差 | 同 Frame_19（镜像） |
| Frame_21 | 偏差 | 大缸接杆端/一体件拆分 → REC-Frame_21-20261227-01 |

## 三、待网格/机构复核与证据缺口（汇总）

- 需先网格复核再决定是否改：Cockpit_07/08 Combined 姿态、Cockpit_20 局部壳体、Cockpit_17 小门、Cockpit_19 销长、Frame_09 枢轴、Frame_18 圆靴、Armor_07/08 轴开槽倒刺、Armor_28 栅条数、Armor_29/30 长高比、Armor_17/18 开合联动、Cockpit_02_F 方板/合体安装。
- 活动/机构关系（静态图版无法证）：各面部开合/外摆行程与限位、眼罩联动、天线展开角、传感器上提、Frame 伸缩行程、Frame_21 活动范围、Cockpit 底座俯仰等。
- 实拍源分歧：V2 补充视频中某些形态（如颊板高度、头部内构）与 V3/V4 及说明书不一致；本次以说明书＋V3/V4 为主，相关条目已在草稿注明，必要时重核。
- 多条 REC 涉及跨件联动，需成组实施：Armor_26 ↔ Armor_18；Armor_24/25 ↔ Armor_23 侧翼孔；Cockpit_27/28 ↔ 29/30；Frame_02 ↔ Frame_07/08；Frame_07/08 ↔ Rim；Frame_19/20 ↔ 孔座；Frame_21 ↔ 16/17 管端。
