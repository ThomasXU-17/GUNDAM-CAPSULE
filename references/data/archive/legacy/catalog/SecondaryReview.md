# 二手资料修订记录

**8 项已按用户确认完成，删除 0 项。** 按下面的文件入口查看结果。此次以本地工作副本的工程提交 `500a895` 为核对基线，各次历史试验保留各自的提交、模型版本和工况。修订前后文件指纹登记在[分类清单](Files.csv)。

## 已确认的八项及结果

| 项目与文件 | 修订前的问题 | 已完成的修订与核查依据 |
| --- | --- | --- |
| 1 · [颈部俯仰](../../docs/NeckPitch.md) | 旧头组件数、端点支撑和整组试拔结论容易被套用到薄框已经独立分件的内构。 | 分列 v0.3.1 与 v0.3.6。新版随动组为 13／40 件，俯仰共 11,933 个区间，端点支撑为 37／113 件。完整内构有两只可定向退出的薄框，去框后的 35 件内构与 113 件合体各自列出试拔条件。依据见[俯仰区间](../../../engineering/assembly/PitchTravel.csv)、[端点支撑](../../../engineering/assembly/PitchSupport.csv)及[试拔记录](../../../engineering/assembly/PitchLocks.json)。 |
| 2 · [打印构建与备料](../../../engineering/print/Build.md) | 默认用量仍为旧版全套 111 种／123 件、合体 100 种／111 件。 | 保留旧数，补入 v0.3.6 全套 113 种／125 件、合体 102 种／113 件，写明按母件与在位实例复算的方法，以及导出后用 `Inventory.csv` 核对的列。源数据见[母件清单](../../../../../manifests/Parts.json)、[合体实例](../../../../../manifests/Combined.json)及[导出逻辑](../../../../../scripts/trial_set.py)。 |
| 3 · [外甲装配](../../../engineering/assembly/Armor.md) | A01、A04、A05 和 A14–A16 的早期测量引用指向随工作分支漂移的行号。 | 五个源码位置补上函数或几何特征，固定到提交 `c1ef9db`。同段的模型、检测表与路径样本也绑定该快照，保留原测量值。 |
| 4 · [内构装配](../../../engineering/assembly/Frame.md) | F01、F03–F05 和 F12 的五个位置也已漂移，旧第 810 行无法在新版定位活塞。 | 固定到同一提交，逐处列出函数或具体结构，连同几何辅助函数、模型与历史检测表一并按旧快照核对。 |
| 5 · [实拍对照正文](../../docs/VideoMechanisms.md) | 单独提取 K01–K36 任一图组会失去前言中的版本范围，读者容易把旧工程描述当作当前模型结论。 | 36 组可单独提取的工程段均注明历史来源、适用版本或待核范围，保留原组号、原图观察与查询字段。[图组提取逻辑](../../../../../scripts/video_query.py)可直接读取修订后的正文。 |
| 6 · [离线查询页](../../../observations/video/index.html) | 从单帧直接打开图组时，同样看不到来源版本。 | 使用[现有生成器](../../../../../scripts/video_index.py)从修订后的正文重新生成。网页覆盖既有 216 帧、36 组和分项复测记录。[单帧示例](../../../observations/video/index.html#file=frames/V2_11340.jpg)可核对工程文字、原帧和复测版本。 |
| 7 · [查询说明](../../../observations/video/Query.md) | 把 `card_notes.model` 解释为当前工程，会混淆历史图组文字与带工况的数字试验。 | 说明该字段来自对应图组保存的历史工程段，并给出按图组、测试号、模型版本、起点和动作查分项的读法。保留既有命令、参数、JSON 字段。 |
| 8 · [原版图册第 40 页（见文字索引）](../../docs/VideoMechanisms.md) | 附录 C 保留的是 T08–T19 原始计划，单读“待复测”会漏掉后续分项。 | 保留 40 页原版及其指纹。在图册入口、正文和查询说明链接[附录 C 分项进展](../../../observations/video/AppendixC.md)，列出 12 项、49 条分项对应的版本、工况、已测结果与缺口。源数据见[复测表](../../../observations/video/Retest.csv)。 |

## 首轮疑点复核

初查列出的两张表均有明确的原字段含义，建议按下列方式读取，保留原始记录。

- [logic/Parts.csv](../../../engineering/logic/Parts.csv) 的 pages 汇总装入归属、动作和接口。Cockpit_02_B、G 随组进入 C01，C、D 随组进入 M07。这些关系记录在 [States.csv](../../../engineering/logic/States.csv) 和[预装定义](../../../../../scripts/logic_review.py)中。[按号合并的清单](../sources/Cockpit_02/Candidates.md)已覆盖两步。将随组引入写成独立操作会改变原字段含义。
- [video/Retest.csv](../../../observations/video/Retest.csv) 保存 19 个总项和 196 个分项。16 个待测总项中，15 个已有部分数字结果，T07 的两个分项均未测。第 76–77 行分别记录 M23 肩盘动作通过和背后小片未测。按 test、model_revision、起始状态和动作合读，保留各行的原始状态。

## 删除核查

**0 项。** 本次未发现同时满足内容重复或失效、已有完整替代且相关引用可妥善承接的二手资料。以下易混淆的文件已查过用途和引用。

| 相对路径 | 核查依据及删除影响 |
| --- | --- |
| [corrections/issues/.gitkeep](../../../research/corrections/issues/.gitkeep) 与 [corrections/template/evidence/.gitkeep](../../../research/corrections/template/evidence/.gitkeep) | 原有资料中仅这两个占位文件的指纹相同。各自维持正式单目录和模板标注图目录，移除后对应空目录无法随 Git 保留。 |
| [assembly/PairsByStep.csv](../../../engineering/assembly/PairsByStep.csv) | 表头保留分步干涉结果的字段，本次记录为零行。[装配总表](../../docs/Assembly.md)与[打印任务](../../../engineering/print/Tasks.md)引用它，删除会使正常的空结果变成缺失报告。 |
| [print/Pairs.csv](../../../engineering/print/Pairs.csv) | 表头保留静态干涉件对的字段，核查对象与分步表不同。[打印说明](../../../engineering/print/README.md)直接引用，删除会中断该项追溯。 |
| [logic/FirstPass.csv](../../../engineering/logic/FirstPass.csv) 与 [logic/Delta.csv](../../../engineering/logic/Delta.csv) | 两份差异表的比较基线不同。[差异计算程序](../../../../../scripts/logic_delta.py)还读取第一轮记录，删除会丢失阶段依据。 |
