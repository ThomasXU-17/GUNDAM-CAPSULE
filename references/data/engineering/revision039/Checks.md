# v0.3.9 验收记录

[逐项回执与限制](README.md) · [逐件表](../logic/Parts.csv) · [原册状态](../logic/States.csv) · [装配检查](../assembly/GuideCheck.csv) · [打印检查](../print/index.html) · [清单指纹](../../../../manifests/assets.json)

以下数值来自重开后的网格、正式装配路径及试件回读。工程名义高度为 200 mm，1 BU = 20.6292433993 mm。局部试模回执中的尺寸和间隙保留其当次条件。最终结果以本页链接的检查表为准。实物未测。

## 母件与静态装配

共享库 [Parts.blend](../../../../assets/Parts.blend) 的 SHA-256 为 `7152d61c0efecdf6048a47b47f81cfe75fa94ec0d7bd24aa24c79d2c317c3152`。85 个原册号、126 个稳定 ID。Cockpit 的 42 个对象含 1 个留用件。独立三套共 125 个在位件，合体使用 114 件，留出 12 件，原留用的瞄准镜在合体中装入。

| 工程 | 闭合实体 | 在位件对 | 指定接口 | 最小静距 BU | 名义 mm | 最近件 |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Armor](../../../../previews/v0.3.9/Armor.png) | 47 | 1,081 | 56 | 0.000610448 | 0.0125931 | Armor_29 ↔ Armor_32 |
| [Frame](../../../../previews/v0.3.9/Frame.png) | 37 | 666 | 49 | 0.000629559 | 0.0129873 | Frame_05 ↔ Frame_07 |
| [Cockpit](../../../../previews/v0.3.9/Cockpit.png) | 42 | 820 | 51 | 0.000607354 | 0.0125292 | Cockpit_07 ↔ Cockpit_15 |
| [Combined](../../../../previews/v0.3.9/Combined.png) | 114 | 6,441 | 147 | 0.000502628 | 0.0103688 | Armor_20 ↔ Frame_08 |

9,008 对在位件中，穿面和体积干涉均为 0。303 个指定接口均有配合面。未检出自交、开口或非流形边和顶点。各工程均为一组相互接近的零件。详见[静态间距](../print/Contacts.csv)和[接口](../assembly/Interfaces.csv)。最近面距用于识别装配风险，实际加工补偿须按材料、方向和公差另行标定。

[后架保留范围](Rear.json)沿 Y 在两侧各取 5 条射线。旧支杆和轴座在原位都有实体，新版对应位置全部留空。以 Y=1.307、Z=−0.013 BU 为轴心，|X|=0.21、0.53 的四个截面分别保持 0.148、0.055 BU 厚。旧支杆和轴座范围外，旧到新抽查 13,433 处，新到旧 13,384 处，顶点及面心到对方网格最大约 0.00001725 BU。下轴区 Z < 0.090 BU 的样本最大偏差小于 0.00000008 BU。后箍、后盖和两支摆臂的母件指纹均不变。抽样不提供连续表面的误差上界。

## 装配、逆拆与预装

| 工程 | 原册步骤 | 连续路径 | 区间 | 配对查询 | 安装动作 | 逆拆动作 | 回放姿态 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Armor | 17 | 75 | 40,754 | 53,250 | 70 | 62 | 1,190 |
| Frame | 12 | 57 | 29,820 | 31,556 | 47 | 39 | 799 |
| Cockpit | 13 | 70 | 91,087 | 151,003 | 63 | 53 | 1,071 |
| Combined | 36 | 216 | 192,647 | 254,461 | 196 | 176 | 3,332 |

- [连续路径](../assembly/Travel.csv)覆盖 354,308 个区间，预留量 0.000001 BU。另按[逐步检查](../assembly/Paths.csv)复核 48,856 个分步抽样和 9 项间隙试验。每个动作的障碍物、手扶、临时姿态及已安装范围按该工位取值。分步通过不能证明整机装完后仍有相同行程。
- [逐动作回放](../assembly/GuideCheck.csv)对 376 个正装动作各复算 17 帧，共 6,392 个姿态。未解决的比较为 0。逆拆按原册逆序执行 330 个动作，跳过已闭合的试动。
- [散件预装](../assembly/Preparation.csv)共 8 个预装页、52 个动作。C01 先在盖外留出瞄准镜，避开驾驶员前倾后的头盔。M07 在装回瞄准镜之前试取驾驶员。
- [驾驶员与瞄准镜的预装剖面](Pilot.svg)采用 X=0.025 BU。驾驶员直降时将瞄准镜留在前方，两件沿 Y 的分离量为 0.47399761 BU。[提前送回的反例](Pilot.json)中，前 0.29343323 BU 经 89 个区间确认畅通。继续下降至约 0.29343334 BU 时，操纵杆下端与瞄准镜的净距降至 10⁻⁶ BU，再下降 0.002 BU 相交约 5.37889e-07 BU³。对照试位未写入装配动作。
- [工作台转移](../assembly/Transfers.csv)共 71 次，339 件次。[换装](../assembly/Changeover.csv)记录 18 组刚体转用。[换位空间](../assembly/Access.csv)按预装和换装阶段分别检查。
- [回执页](README.md#在本机复查)映射 100 处实际装配，涉及 632 个不重复动作链接。正装 177，逆拆 157，预装与回拆各 12，合体与还原各 137。合并计数只取目标零件作为移动件的动作。

## 支撑、俯仰与止挡

| 形态 | 有承托路径的实例 | 均质重心投影余量 mm | 检出全部组受阻的方向 | 反例检查 | 变形姿态 |
| --- | ---: | ---: | --- | ---: | ---: |
| Armor | 47 | 11.6467 | +X +Y +Z -X -Y -Z | 30 | 289 |
| Frame | 37 | 22.1287 | +Y +Z -Y -Z | 16 | 204 |
| Cockpit | 41 | 41.1455 | +X +Y -X -Y | 22 | 187 |
| Combined | 114 | 42.1900 | +X +Y +Z -X -Y -Z | 69 | 459 |

- [支撑](../assembly/Supports.csv)对 239 个在位实例做 1,434 次六向平移试探，刚性位移 0.012 BU，约 0.24755 mm。[重心投影](../assembly/Balance.csv)按均质闭合体计算。[整组退出](../assembly/Withdrawals.csv)中仍能单向退出的位置须按装配次序手扶，在静态重力方向有支撑不保证全方向锁定。内构两侧炮座弧框可沿横轴卸下。
- [后弯管](C14-seat.txt)的两侧止肩分别落在纵梁和舱壁上。[单独机身](../assembly/Airframe.csv)在 C09 关门、C13 开门两种状态均不借底座，32 件各作六向整组退出检查。
- [反向止挡](../assembly/Retention.csv) 137 组，含座背方舌和传感器。对照[变形网格](../assembly/Flexures.csv) 1,139 个姿态，[弹性让位](../assembly/FlexTravel.csv) 67 段、738,926 个区间。只验证几何条件，未标定材料变形极限。
- [俯仰](../assembly/PitchTravel.csv)核查 ±6° 工作范围，另将非限位接触对探至 ±6.45°。共 12,281 个区间。前缸横销最小搭接在内构为 3.7878 mm，合体为 3.4191 mm。详见[套接与销](../assembly/PitchCapture.csv)、[止挡](../assembly/PitchStops.csv)及[俯仰支撑](../assembly/PitchSupport.csv)。侧倾、偏航叠加和载荷试验未测。

### 独立试动和让位顺序

- [独立外甲](ArmorPaths.json)单动下巴 90° 共 2,049 个区间。另一组数字试验先退出前额，再打开后盖、左右侧甲，含两侧颊板分别外摆 70°，最后转下巴，共 11,453 个区间。反序复位误差小于 10⁻⁸ BU。
- [合体](CombinedPaths.json)单动下巴 90° 共 5,951 个区间。另一组数字试验先退出前额，再打开后盖、左右侧甲，两侧颊板始终闭合，最后转下巴，共 14,501 个区间。反序复位误差小于 10⁻⁸ BU。

[三处转动限制的截面](Stops.svg)以相同剖切面叠合闭合和两次单轴试位，标注的是两个三维实体的交集体积。[单动首碰角](FirstHits.csv)按净距 10⁻⁶ BU 计。每一对独立复测，未用交体裁剪零件。不同工况的通过和受阻记录见[实拍与机构复测](../../observations/video/Retest.csv)，本轮新增 45 项。记录中的 13 个受阻工况属于成品单动或全开试验，不能与 31 条施工意见的处理状态相加。

## STL 回读与复装

两种检查均使用未补偿的 design 参数。按装配逐件生成世界坐标试件，再另按母件局部坐标各导出一次，重新读取二进制 STL，核对三角形绕向、顶点、体积及闭合，并用导出的毫米矩阵重新组装。

| 形态 | 独立试件回读 | 三角面 | 复装件对 | 复装最小静距 mm | 最大顶点误差 mm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Armor | 47/47 | 387,946 | 1,081 | 0.0125928 | 0.000005144 |
| Frame | 37/37 | 486,068 | 666 | 0.0129872 | 0.000005061 |
| Cockpit | 41/41 | 464,100 | 820 | 0.0125261 | 0.000004288 |
| Combined | 114/114 | 1,204,854 | 6,441 | 0.0103708 | 0.000008061 |

原尺寸整套 114 种，备料 126 件，共 1,262,502 个母件三角面。三种尺寸按合体名义高度换算。下表每行都在四种形态中检查了全部 9,008 对零件。

| 尺寸 | 合体高 mm | 最小静距 mm | 导出方式 |
| --- | ---: | ---: | --- |
| compact | 150 | 0.0077780 | 仅校验 |
| original | 200 | 0.0103708 | 原尺寸试件包 |
| large | 300 | 0.0155560 | 仅校验 |

两版 Cockpit_26 的母件网格哈希同为 d8a31a6796b7 开头。原尺寸的局部坐标转成单精度毫米后，有 3 对三角面出现自交。按[试件文件原点规则](../print/Build.md#按母件导出整套试件)，仅对该件将文件原点平移至局部最小点，原网格和装配位置不变。Assembly.json 中的矩阵已抵消平移。完整三角面、绕向、体积及复装均重检。STL 仍须按工艺验证，切片、试打、实际装入、拔出力和循环寿命均未测。

## 复算方法

在仓库根目录执行，先按[工程说明](../../../../README.md#使用-powershell-重建)配置 Blender，按[打印复核](../print/README.md#重跑)配置 Python 依赖。下面给出本轮主要命令。模型重新生成后使用新的对照副本，正式预览不要覆盖既有目录。

~~~powershell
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
python -B scripts/revision_checks.py
python -B scripts/revision_checks.py --roof
python -B scripts/revision_checks.py --sight
python -B scripts/revision_stops.py --baseline 'cache/review_v039/old'
python -B scripts/logic_delta.py --old 'cache/review_v039/old' --new .
python -B scripts/appearance_review.py --assembled --through 126
python -B scripts/appearance_review.py --assembled --library
python -B scripts/appearance_review.py --assembled --repeat
python -B scripts/logic_review.py --write
python -B scripts/logic_review.py
python -B scripts/appearance_review.py --assembled --check
python -B scripts/revision_usage.py --baseline 'cache/review_v039/old'
python -B scripts/revision_sections.py
python -B scripts/revision_sections.py --sight
@'
import sys
sys.path.insert(0, 'scripts')
from mask_paths import prove
for mode in ('Armor', 'Combined'):
    print(prove(mode))
'@ | python -B -
python -B scripts/logic_browser.py --output cache/review_v039/Instances.html --viewer release/index.html --check
& $blender -b --factory-startup --python-exit-code 1 -P scripts/compare_masters.py -- --baseline cache/review_v039/old --output cache/review_v039/Compare.html --check
python -B scripts/revision_report.py
python -B scripts/trial_set.py
python -B scripts/trial_set.py --size compact --check-only
python -B scripts/trial_set.py --size large --check-only
foreach ($mode in @('Armor','Frame','Cockpit','Combined')) {
    $parts = Get-Content "manifests/$mode.json" -Raw -Encoding utf8 | ConvertFrom-Json
    $ids = @($parts | Where-Object installed | Select-Object -ExpandProperty id)
    python -B scripts/print_build.py --mode $mode --parts @ids --size original --process design --stl
    if ($LASTEXITCODE) { throw $mode }
}
python -B -m unittest discover -s scripts -p 'test_*.py'
python -B references/script/ref.py build
python -B references/script/ref.py check
python -B -m unittest discover -s references/script/tests -v
~~~

两份库均需配套的清单与扫描缓存。模型变化后，逐件对照表和差异表的刷新顺序见[交接页](README.md)和[打印复核](../print/README.md#重跑)。装配网页按[同版构建与复验](../../../../viewer/README.md)执行。正式网页与工程包不包含实拍原图。

## 交付复验

### 逐件与资料库

- [外观验收表](../appearance/Pass.csv)共 126 行，从最终库逐件复开、独立重放后核对。四套共 240 处使用位置，包含留用对象。按每个目标件累计 6,696 次分镜检查、15,432 次邻件查询，同一镜头可能涉及多个目标件。
- [回执表](Receipts.csv)按编号取回 29 组历史，共 35 条原意见。4 条评估阶段更正原文不变。此次登记 44 份施工和复测回执，31 条有效意见按最高序号计一次。最新状态为 19 条通过、7 条部分完成、2 条受阻、3 条未采纳。具体反证、待补图和保留面见[逐件说明](README.md#仍受阻或只完成一部分)。
- 核验了先前 3,013 条可见性标注的原文。独立驾驶员另增 29 条人工定位，V1、V2、V3、V4 对应 12、7、2、8 帧。全身可见 1 帧，部分可见 28 帧。[本轮选图](../appearance/Context.csv)中 V3_05490 和 V4_00178 只用于观察遮挡。复核脚本读取审阅标记和实例区域，保留原始视频卡片。资料库重建、校验和 26 项测试通过，收录 269 份媒体、3,042 条区域记录。工程测试通过 93 项。
- 本地离线浏览测试逐项切换 31 条回执、126 个实例和两版三维对照，检查 216 张帧图的路径、驾驶员 29 张原图的解码、352 个逐件链接、42 个说明书定位及 632 个动作链接。回执中的移动实例和动作中英文提示已与装拆表核对。

### Blender 与装配页

- Blender 5.3.1 重开四份检查点，核验母件链接、复位和清单。演示复算 764 个世界矩阵、1,285,407 个求值顶点，最大几何节点误差约 6.14 × 10⁻⁸ BU。复查 20,805 个逆拆和换装矩阵、52 个散件逆动作、100 组接口进出及 2,038 个进出放置状态。预装核验 34 个剖切，正装核验 189 个剖切。
- [正式离线页](../../../../release/index.html)分别通过直接打开和本地 HTTP 测试，覆盖触屏、英文、断网恢复、无 WebGL 回退、四套图集和操作说明。检查 648 个相机状态、35 组连续玩法、503 对标记和 102 个剖切平面。最低分镜平均可见率为 C13.5 的 72.5%，仅统计该镜移动组。
- 单独的本地实拍页位于 `cache/viewer/local-photos/index.html`。核对 219 张原图、94 份有图母件、2,830 组母件与原图、2,883 个定位框及另存副本。20 份母件没有专属图。正式页通过无实拍检查。[实拍复核说明](../../../../viewer/REFERENCE_CHECK.md)记录本机生成方式和图片适用范围。

### 离线交付包

用 `python -B scripts/bundle.py --viewer --trials` 打包。装配导览按仓库约定统一为 LF 后，再用 `--viewer` 单独更新工程包。在新目录完整解压工程包，逐文件核对原件和哈希，重开共享库与四份装配。114 份母件的几何摘要一致。独立启动 C13 第 5 镜、M25 散件预装第 4 镜第 1 对剖切和 M36 第 2 镜。两个试件包逐件检查数量、二进制长度和 SHA-256。小样的 10 个文件与整包中对应的试件相同。

以下为本次本地 `exports/` 的交付指纹，校验清单为 `SHA256SUMS`。压缩包与临时日志按工程约定不入库。重新打包时应以新文件实际摘要为准。

| 文件 | 内容 | SHA-256 |
| --- | --- | --- |
| Blender.zip | 67 个文件，含共享库、四个工程、演示、导览和四张七视图 | `baf8985184ec4822f60907d99cd71418aa4910413a5e8a1ada4377624f089ec6` |
| index.html | 与 release/index.html 逐字节相同 | `9dc5885e8dd113c569a0b58762dfd0036de922124b5b3bfe78a5ca3d0d38d4c7` |
| TrialParts.zip | 122 个文件，114 份 STL，按清单备 126 件 | `887b81a77273918d0818675f11cf130418d1efb8f41dadf1a9527a8193d85c5c` |
| FitSamples.zip | 15 个文件，10 份 STL，按清单备 11 件 | `d5c6a0384ec9ec601540d07ff2e4b5d2cf9a00e0de16906175179c82bbfafb9a` |

本地原始输出在 `cache/review_v039/log/`。工程可查 `post-verify.txt`、`seat-motion_check.txt`、`seat-guide_check.txt`、`seat-verify_guide_blender.txt`、`seat-mask-check.txt`。逐件与资料库可查 `seat-appearance-full.txt`、`seat-appearance-repeat.txt`、`post-appearance.txt`、`post-usage.txt`、`post-history.txt`、`post-pilot-regions.txt`、`post-ref-check.txt`、`post-ref-tests.txt`、`seat-tests-final.txt`。网页与导出可查 `post-compare-test.txt`、`post-instances-test.txt`、`post-review-test.txt`、`post-nav-test.txt`、`post-release-*.txt`、`seat-photo-audit.txt`、`seat-export-*.txt`、`pack-final-validate.txt`。这些是本次在本机的数模和文件验证记录，不代表已有实物试拼结论。
