# v0.3.10 复核记录

[返回九条意见](README.md) · [合体头甲操作](Showcase.md) · [展开与收回](../../../../release/index.html#play/helmet) · [整机展开](../../../../release/index.html#play/display/11)

## 结论和限制

合体状态下保留前额、眼罩、内脸和两侧炮罩，可打开顶盖、额窗、后盖、侧甲、颊板和下巴，并逆序收回。整机合拢时，直接拉颊板仍会碰到同侧外甲。先将同侧外甲摆出至少 16° 再展颊板。传感器要等顶盖打开至少 16° 再升到高位。两个 16° 都是验证过的操作条件，实物限位和材料弹性未测。[全装姿态](Installed.png)保留了 114 个零件，白色炮罩本身的翻起未纳入通过项。

基线 v0.3.9 提交 `9a9bf26`。本次 Blender 5.3.1 共享库 SHA-256 为 `9925ce1348b3eedc1a5cf74cad770bec598a8df6c3475f5e99d510bd2840fa89`。114 个母件中 93 个网格摘要相同，[21 个摘要有变化](Scope.csv)，其中 19 个改形，Frame_04、05 随相邻曲面重算仅有数值微差。单位为 Blender 单位 BU。按合体闭合高度 200 mm 换算，1 BU 约 20.62924 mm。角度从合拢位置量起。首碰以实体间距降到计算余量 0.000001 BU 为判据。区间下界、离散采样的最小值与打印公差分别记录。

## 合体外甲怎样避让

先照[原册与实拍](Review.md)分辨装入和成品试动。复开两版工程，取相同零件、轴线与起始条件，对照[六处首碰截面](Stops.svg)和[44 项两版单对试验](PairTests.csv)。旧版单对首碰只描述列出的那一对，不能把它解读成整组还能继续转到这个位置。新版再用全套在位件检验前进、回退和错序动作。

| 核对对象 | 原限制或错序 | v0.3.10 通过条件 |
| --- | --- | --- |
| 顶盖与炮罩、后箍 | 旧盖约 0.133° 触左罩、0.218° 触后箍 | 原横轴向后开 90°，白额窗另绕前轴倾 48°。盖对左右炮罩的最小采样距离约 0.000648、0.000645 BU。 |
| 侧甲与额架 | 旧侧甲约 0.028° 触额架 | 后盖向下翻 90°，两侧甲连摆臂各外摆 68°。对额架最小采样距离约 0.00500 BU。 |
| 颊板与内构 | 原右颊约 0.15460° 触 07，左颊约 0.15445° 触 08 | 同侧外甲让开后，双颊各至 90°。右、左在 46.5° 处采得最小间距 0.13633、0.13648 mm。 |
| 下巴与双颊 | 面柱缩短并抬轴会妨碍 M26 内脸装入 | 保留原轴，合拢或展开双颊时都可独立下翻 90°。 |
| 传感器与顶架 | 旧合体上提约 0.191 BU 遇半架。新模型闭盖时约 0.225 BU 碰顶盖 | 开盖后两态均可升降 0.60 BU。高位需手扶，合盖前先降回槽底。 |

### 两件同时活动

- [分步次序](Sequence.csv)检查 24 组、187,772 个角度或行程组合区间。侧甲在 16° 至 68°，颊板可遍历 0° 至 90°。颊板保持全开，左侧甲收至约 15.20266°、右侧甲约 15.20218° 就触及计算余量。顶盖在 16° 至 90°，13 可遍历 0 至 0.60 BU。13 升至顶端后，顶盖合到约 15.56755° 触及余量。三项各在 15° 另算了实体交叠体积。
- [独立角度](Sweep.csv)按顶盖与面部、下巴、左右侧和俯仰分组，共 59 项、15,125 个组合区间。含 11 个开合件对 73 个固定件或伸缩件的 803 对，颈座按 ±6° 复核。用各点最大位移约束区间内可能减小的距离，过宽的区间继续细分。手动摆动不要求两边同时到位。
- [同步试验](Timing.csv)另试 28 条路径。将先行动作进度归一到 0 至 1，第二个动作按指定倍数跟随，到终点即停。两态侧甲与颊板按 1 倍、2 倍可一起打开。颊板按 4 倍抢先，侧甲约 0.02063°、颊板约 0.10924° 时即受阻。顶盖带传感器试行 1、2、4 倍通过，8 倍在约 7.1137°、0.379397 BU 受阻。倍数是数模试验条件，未据此加联动机构。
- [内脸装入](Gauges.json)检查 M26.6。闭颊强装，推进约 0.25394 BU 就触及余量。每侧 401 个采样点中有 332 个发生实体相交。按装配动作先让开双颊，1.52 BU 全程通过 3,253 个区间。另查[原轴与移轴](Witness.json)、[额窗与导轨](Roof.json)、[错序试转](Braces.json)和[炮罩候选轴](Cowls.json)。炮罩实拍起动处被手指遮住，试过的横轴和纵轴都受阻，未用拆下炮罩代替在位翻起。

### 半开状态的查表方法

[半开行程表](Openings.svg)由 [33 次分段测量](Openings.csv)生成。共查 42,423 个矩形区间。左右侧甲各带摆臂，分别对同侧颊板验算。上盖对传感器另算。每行的可用值覆盖先开件的整个角度区间和后开件从零开始的连续行程。左右栏分别表示侧甲和顶盖，两件可以处在不同角度。绿色颊板数值取两侧都能通过的范围。最小的 0.02° 表示几乎不能动，实际操作先摆侧甲。

例如侧甲 8° 至 10° 时，颊板可走到 26°。侧甲固定在 8° 时，再开到 27° 就出现实体相交。顶盖 8° 至 10° 时可提 0.40 BU。顶盖恰为 8° 时提 0.41 BU 会相交。对 30 个这种额外试位各记录一个正交叠体积。橙色数值是保持先开件在区间起点时二分测得的受阻位置。角度范围内其余位置不沿用该值。

### 只留出 16° 时还有多少间隙

按[五次单对复测](OpeningGaps.json)把先开件固定在 16°，从零开始连续移动后开件。用中点两实体的间距减去半个区间的最大位移求下界，取实测最小值为上界。细分到上下界相差小于 0.00005 mm，共查 14,353 个区间。以下只计表中两件，整机最近处另算。前两项在颊板约 89.82° 时得到上界，第三项在传感器升至 0.60 BU 时得到上界。

| 合体零件对 | 后开件行程 | 16° 时全程最小净距约 mm | 15° 时末端交叠体积约 mm³ |
| --- | --- | ---: | ---: |
| 左侧甲与 20 | 0° 至 90° | 0.5661 | 0.05574 |
| 右侧甲与 19 | 0° 至 90° | 0.5664 | 0.05481 |
| 顶盖与 13 | 0 至 0.60 BU | 0.2182 | 0.15112 |

独立外甲左右侧甲也分别得到约 0.5661、0.5664 mm。把先开件改停在 15° 后，五项末端均有实体交叠，体积与 [Sequence.csv](Sequence.csv) 的错序试验一致。实物装配仍需另计材料、间隙和加工误差。

### 开着胸门和座舱复查

[整机记录](Installed.json)中，胸门转 90°，座舱前移 0.60 BU，按 M36 展开头甲，再单独使传感器落回槽底。高低两态各查 6,441 对。最近都是 Armor_02_A 与 Armor_02_C，静距约 0.008204 mm。另测传感器降回的 771 个区间，胸门、滑舱与俯仰件 441 对。逆序回位的最大误差小于 3 × 10⁻¹⁵ BU。

另查 11 个头甲活动件与 9 个胸门及滑舱活动件之间的 99 对。按[竖直方向的行程范围](OpeningGaps.json)比较双方所有中间位置。转动件按每个顶点的正弦、余弦分量取端点和区间内的极值，滑动件取两端并给活动锁舌留足压入量。头甲的最低点与胸部活动组的最高点沿 Z 至少隔 15.92 mm，最接近的是 Armor_18 与 Cockpit_17。再按头部各件 Y、Z 的全行程范围给俯仰 ±6° 留量，保守下界仍超过 10.09 mm。这项检验只说明两组活动件之间可错开，各组内部仍按各自的次序。

向下试移 0.012 BU 检查承托路径。高位有 113 件得到承托，Frame_13 需手扶。低位 114 件都有承托，按同密度实体计算的重心投影距支承边界约 42.26 mm。整机约宽 151.79、深 184.69、高 228.81 mm。未测实际重心、接触力、摩擦保持、手指可达性、材料形变和反复开合寿命。

## 四套工程

Blender 重开共享母件库和四套工程，按[清单](../../../../manifests/assets.json)复位。240 处使用记录全部保留，重算后的定位差小于 0.000010 BU。Cockpit 另有一件留用，静态零件对只计在位件。四套均为一个装配连接组。逐件闭合，开放边、非流形边和点、自交、体积交叠、表面交叉均为零。

| 工程 | 在位 / 列入 | 检查对数 | 指定接口 | 闭合位最小净距 mm | 连续路径 | 检查区间 | 分镜 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Armor | 47 / 47 | 1,081 | 56 | 0.0125931 | 83 | 60,478 | 86 |
| Frame | 37 / 37 | 666 | 49 | 0.0129721 | 57 | 29,882 | 47 |
| Cockpit | 41 / 42 | 820 | 51 | 0.0125292 | 70 | 91,087 | 63 |
| Combined | 114 / 114 | 6,441 | 147 | 0.0124985 | 225 | 221,898 | 214 |

- [逐动作行程](../assembly/Travel.csv)共 435 条、403,345 个区间。装配 78 步查 51,488 个采样位、9 项间距，无阻塞。另查 137 组错序或反向对照、1,139 个形变姿态，67 个让位动作合计 738,926 个区间。颈座俯仰查 12,281 个区间、104 次伸缩量。支承复查 1,434 次刚性平移和 4 次平衡。24 组约束方向中有 20 组的全部子集均受阻，[其余可动方向](../assembly/Restraints.csv)按拆卸条件保留。
- [装拆回放](../assembly/GuideCheck.csv)逐镜查 17 个姿态，合计 410 镜、6,970 姿态，覆盖 18,608 组既有行程对及 417 组补测。动作中另核对 1,516 组让位和 1,012 组往返件对。新增的 34 镜属于 A17 和 M36 的成品试动，逆拆不重复这些演示。换装 76 处，18 组可搬移预装件，72 页、263 个操作。
- [散件预装](../assembly/Preparation.csv)共 52 镜、65 对接口、884 个姿态、6,192 次对比。Blender 单独复演逆拆和两向换装的 20,805 个世界矩阵，并核对 100 个接口的进出和 2,038 处放置。预装有 34 个剖切。正装分离 559 对接口，215 个剖切共 1,038 个封口。复算 806 个世界矩阵和 1,300,449 个求值顶点，几何节点最大误差约 6.14 × 10⁻⁸ BU。
- [外观验收](../appearance/Pass.csv)126 个实例逐行重放，再与最终母件核对。逐件表覆盖 77 页、78 步、216 帧、114 个在位编号和 12 个留用编号。本轮在[机构实拍复测表](../../observations/video/Retest.csv)追加 65 行，保留旧版记录。

## 试件

本地复测目录为 `cache/review_v0310/trial_stl/`，四份报告及哈希见同级 `trial-index.json`。按各装配世界坐标单独导出，Armor 47、Frame 37、Cockpit 41、Combined 114 个 STL 共 239 个，分别有 392,824、490,294、472,620 和 1,213,958 个三角面。逐文件复核摘要、二进制长度和面数，阻塞项为零。

按母件局部坐标另导出 114 种、备料 126 件、1,280,126 个三角面。三种尺寸均在四种形态复装并检查 9,008 对。按 150、200、300 mm 名义高度，最小静距分别为 0.0093737、0.0124983、0.0187474 mm。仅交付 200 mm 版。沿用 [Cockpit_26 的文件原点平移](../print/Build.md#按母件导出整套试件)，用装配矩阵恢复位置。单精度 STL 复装顶点最大误差约 0.0000081 mm。未加打印补偿，切片与试打未测。请先核对[配合试件](../print/Samples.md)。

## 逐件记录和网页

九条意见均由 `ref.py add-report` 追加，登记后按原编号从历史回读。新旧记录的正文、索引、摘要和 SHA-256 已复核。对 29 个编号查回 35 条原意见。4 条评估阶段更正保留，31 条有效意见按各自的最高回执序号计数。最新为 22 条已验收、4 条部分完成、1 条受阻、4 条不采纳。九条中的分布为 3、4、1、1。资料库共 85 个原册号、126 个实例、114 个母件、269 份媒体、3,042 条区域、410 个动作。资料库 26 项测试通过。

- 本地复核页按[回执索引](Receipts.csv)和[使用表](Usage.csv)生成。逐条切换九条意见，逐件打开两版三维对照的 126 个实例。核对 57 个相关 ID 在四套中的 112 处在位使用、676 个不重复的动作链接、45 个说明书定位和 352 个逐件相对链接。驾驶员的 29 张原图均能解码。
- 正式离线页通过直接打开和本地 HTTP 两种测试。复查 38 个往返动作组、330 个逆拆动作、401 镜的 559 对标记、215 个实时剖切、102 个剖切平面及 736 个镜头状态。最低的分镜平均可见率为 C13.5 的 72.5%，只统计该镜的移动组。桌面和触屏均测试了语言切换、断网保存与恢复、图版、说明书以及无 WebGL 回退。三个直达链接分别停在第 10、11、9 段开始处。
- 含实拍的本机页在 `cache/viewer/local-photos/index.html`。核对 219 张原图、94 款有图母件、2,830 组母件与原图和 2,883 个区域框，保存副本一致。其余 20 款缺逐件原图。正式网页不含实拍。交付的网页、工程包内的网页和正式构建按原始字节核对。

### 从交付的网页回读

读取正式网页的压缩几何，按[回读记录](Viewer.json)核对 GLB 文件、三维坐标与动作。先将 glTF 的 Y 向上坐标变换回工程的 Z 向上坐标，再对照 Blender 重开的网格。用 Three.js 的实际行程函数求得每个零件的变换，逐件核对世界坐标、轴向、转心、起止位置和已到位的邻件。

四套在位模型共 239 个实例、2,569,696 个三角面。各顶点一一对应后检查顶点顺序和面朝向，最大顶点偏差小于 3.56 × 10⁻⁷ BU。四套闭合位查 9,008 对，再对合体头甲展开、整机展开和独立外甲展开分别查 6,441、6,441 和 1,081 对，合计 22,971 对。两种合体开位的最近处都在半架与额窗之间，约 0.008205 mm。

三组开合演示中，合体头甲 18 段、整机展开中的头甲 16 段、独立外甲 16 段。每段查 17 个位置，共 850 个姿态、78,676 个在位零件矩阵。世界变换矩阵元素的最大差异小于 4.54 × 10⁻¹²。整机展开时胸门 3 件、滑舱 6 件保持在各自的终点，传感器留在下止点。这里只比对用于布置模型的数值。屏幕投影与显卡精度未另测。

另以网页解出的三角面做连续查验。每段从起点到终点，把先完成的动作保持在对应位置，对移动件和其余在位件求间隙。逆序收回经过同一组刚体位姿。

| 网页开合条件 | 单向运动段 | 移动件对固定件的次数 | 连续区间 |
| --- | ---: | ---: | ---: |
| 合体头甲，传感器上提 | 9 | 1,239 | 29,391 |
| 整机开胸并拉出座舱，传感器留在低位 | 8 | 1,126 | 28,620 |
| 独立外甲 | 8 | 456 | 20,078 |
| 合体，侧甲和顶盖仅开 16° | 7 | 1,013 | 18,967 |
| 独立外甲，侧甲仅开 16° | 5 | 318 | 7,567 |

前三项合计 78,089 个区间。后两项另验 26,534 个区间，后盖和额窗保持关闭。先外摆左侧甲 16° 再开左颊至 90°，右侧重复，然后下翻面罩。合体再把顶盖打开 16°，沿槽上提传感器 0.60 BU。五项全部通过。后两项只检查数模能否让开，实际操作仍按[分步演示](Showcase.md)留出手扶空间。

## 复算方法

先按[重建说明](../../../../README.md#使用-powershell-重建)和[打印复核](../print/README.md#重跑)配置本机依赖。在工程根目录执行。对照基线要包含 v0.3.9 的母件、四份装配、清单及相应的 `cache/print_audit` 扫描记录。裸 Git 副本可先在旧版上执行 Blender 验证生成扫描。已有图版和已登记回执不覆盖。

~~~powershell
$old = 'cache/review_v0310/old'
$review = 'cache/review_v0310'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/verify.py
python -B scripts/print_audit.py
python -B scripts/assembly_review.py
python -B scripts/motion_check.py --jobs 2
foreach ($test in @('mechanism_check','flex_check','neck_check','neck_retention','support_check','restraint_check','installation','handoffs','changeover','guide_check','sections','mates','prepare_kit','fit_sheet','fit_samples')) {
    python -B "scripts/$test.py"
    if ($LASTEXITCODE) { throw $test }
}
& $blender -b --factory-startup --python-exit-code 1 -P scripts/verify_guide_blender.py
python -B scripts/print_tasks.py
python -B scripts/logic_head.py
python -B scripts/mask_check.py --baseline $old
python -B scripts/revision_checks.py
python -B scripts/revision_checks.py --roof
python -B scripts/revision_checks.py --sight
python -B scripts/revision_sections.py --baseline $old
python -B scripts/revision_sections.py --sight
python -B scripts/helmet_retest.py --baseline $old
foreach ($test in @('fit0310','helmet_sweep','helmet_phases','helmet_timing','helmet_limits','helmet_chart','helmet_pose','helmet_cowls','brace_probe')) {
    python -B "scripts/$test.py"
    if ($LASTEXITCODE) { throw $test }
}
python -B scripts/logic_delta.py --old $old --new .
python -B scripts/appearance_review.py --assembled --through 126
python -B scripts/appearance_review.py --assembled --library
python -B scripts/appearance_review.py --assembled --repeat
python -B scripts/logic_review.py --write
python -B scripts/logic_review.py
python -B scripts/appearance_review.py --assembled --check
python -B scripts/logic_browser.py --output "$review/Instances.html" --viewer release/index.html
& $blender -b --factory-startup --python-exit-code 1 -P scripts/compare_masters.py -- --baseline $old --output "$review/Compare.html"
python -B scripts/revision_usage.py --baseline $old
python -B scripts/revision_report.py --write
python -B scripts/revision_report.py
python -B -m unittest discover -s scripts -p 'test_*.py'
python -B references/script/ref.py build
python -B references/script/ref.py check
python -B -m unittest discover -s references/script/tests
python -B scripts/trial_set.py
python -B scripts/trial_set.py --size compact --check-only
python -B scripts/trial_set.py --size large --check-only
foreach ($mode in @('Armor','Frame','Cockpit','Combined')) {
    $parts = Get-Content "manifests/$mode.json" -Raw -Encoding utf8 | ConvertFrom-Json
    $ids = @($parts | Where-Object installed | Select-Object -ExpandProperty id)
    python -B scripts/print_build.py --mode $mode --parts @ids --size original --process design --stl
    if ($LASTEXITCODE) { throw $mode }
}
npm run verify --prefix viewer -- v0.3.10
npm test --prefix viewer -- --release
npm test --prefix viewer -- --release --hosted
python -B scripts/bundle.py --viewer --trials
~~~

切换版本时按[网页重建说明](../../../../viewer/README.md)的顺序生成同版模型、预览和单文件。已经验收的 v0.3.10 可直接做上述网页复核。本机日志保留在 `cache/review_v0310/log/`。同一复测目录的 `min_at_16.py`、`cross_motion.py` 用于复算开度间距与竖向范围。网页附加试验依次用 `web_mesh.mjs` 解出模型、`web_paths.py` 对比矩阵、`web_solid.py` 查静态与开位实体。`web_gates.py` 分别使用 `helmet-full`、`display`、`shells-full` 及无参数四次运行。上述本机脚本供追溯这次测量，常规工程复验用前述仓库脚本。

| 范围 | 主要日志文件 |
| --- | --- |
| 重建、实体及运动 | `b3-main.txt`、`b5-verify.txt`、`b3-print_audit.txt`、`b3-motion_check.txt`、`b3-assembly_review.txt`、`b3-mechanism_check.txt`、`b3-flex_check.txt`、`b3-neck_check.txt` |
| 合体外甲与九件 | `b3-pairs.txt`、`b3-sweep.txt`、`b3-sequence.txt`、`b5-repeat-timing.txt`、`b7-limits.txt`、`b3-pose-full.txt`、`b8-mask.txt`、`b5-repeat-fit.txt` |
| 装拆、逐件与回执 | `b8-guide_check.txt`、`b8-verify_guide_blender.txt`、`b8-logic.txt`、`b8-appear-check.txt`、`b6-add.txt`、`b8-history.txt`、`b8-ref-check.txt`、`b8-ref-tests.txt` |
| 网页与实拍 | `b9-release-verify.txt`、`b9-release-offline.txt`、`b9-release-hosted.txt`、`b9-release-walk.txt`、`b9-photo-audit.txt`、`b9-instances.txt`、`b9-compare.txt` |
| 网页几何及动作 | `b9-notes.txt`、`b9-web-mesh.txt`、`b9-paths.txt`、`b9-web-solid.txt`、`b9-web-helmet.txt`、`b9-web-display.txt`、`b9-web-shells.txt`、`b9-web-gates.txt`、`b9-viewer-proof.txt` |
| 半开验证与交付 | `b7-chart-view.txt`、`b8-at-16.txt`、`b8-cross.txt`、`b8-unit.txt`、`b9-nav.txt`、`b9-review.txt`、`b8-trials.txt`、`b9-bundle.txt`、`b9-bundle-lf.txt`、`b9-payloads-check.txt`、`b9-unpack-lf.txt` |

## 交付复验

工程测试共 102 项通过。按 `scripts/bundle.py --viewer --trials` 的清单打包，在本机临时目录完整解压，逐文件核对路径和 SHA-256。由 Blender 分别打开四套工程，114 个共享母件的顶点、三角面、材质索引及材质顺序与源清单一致。用压缩包所附脚本启动 C13 第 5 镜、M25 散件预装第 4 镜第 1 对剖切、M36 第 2、9、14 镜和 A17 第 2 镜。打包后统一 ArmorPaths.json 和 CombinedPaths.json 两份检查表的 LF 换行，复核 93 项只有这两处换行不同。重新解压工程包复测了四套装配及上述六个镜头。两个试件包查验 STL 文件、备料数量、长度及哈希。小样中的 10 个网格与整套中对应文件逐字节一致。

本版 `exports/` 的交付指纹如下。与压缩包同目录的 `SHA256SUMS` 可供复核，重新打包后以实际文件摘要为准。

| 文件 | 内容 | SHA-256 |
| --- | --- | --- |
| Blender.zip | 93 个文件，含共享库、四套工程、网页、四套预览、装配脚本、中英导览和九张对照图 | `24b7ba41a83ad22e4fa20a1ede9ec4d1fdf725a5d09ac0855e3e86ac8a80eb49` |
| index.html | 与 release/index.html 逐字节相同 | `ed867961e23cb4642b403b6e622dcb4c24047d46a1c798d4ff38003c0c424dfe` |
| TrialParts.zip | 122 个文件，114 份 STL，按清单备 126 件 | `130cb22d0f34e889d67e424638a12a82d4438e48933893d32372abdf69a32b60` |
| FitSamples.zip | 15 个文件，10 份 STL，按清单备 11 件 | `6845d220a864fc5d805b1ddf996a811f1eea511c2f2a2d101a7ce40cdac51ca8` |
