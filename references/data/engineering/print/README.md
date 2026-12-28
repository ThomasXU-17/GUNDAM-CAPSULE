# RX-78-2 打印与装配检查

[离线交互报告](index.html) · [逐件记录](Parts.csv) · [干涉对](Pairs.csv) · [静态净距](Contacts.csv) · [两件抽样](Motion.csv) · [按步骤查运动](../assembly/Travel.csv) · [零件编号图](../../archive/docs/Parts_Index.png)

[先试 11 件小样](Samples.md) · [按机构查配合面](Fits.md) · [打印文件与接口对照表](Fits.csv)

**参与修复**　从[逐件任务索引](Tasks.md)定位零件和装配步骤。下表记录已归档工程的检查结果。要验证新改的源码，请按[独立打印构建流程](Build.md)生成新报告和可选的试切片文件，再用[试验记录](Trial.md)提交实测结论。

## v0.3.10 在位开合与试件

[逐件结论](../revision0310/README.md)与[实例使用表](../revision0310/Usage.csv)覆盖九条续办意见的 57 个稳定 ID。要复做成品开合，先按[验收记录](../revision0310/Checks.md)核对运动区间，再查[整机支撑](../revision0310/Installed.json)。0.60 BU 高位的传感器需手扶。打印前须单独校准尺寸、方向、材料及最小间隙。几何通过不等于试装完成。

## v0.3.9 逐件复测

[上版改动和限制](../revision039/README.md)按意见编号检索。[实例使用表](../revision039/Usage.csv)列出独立态与合体态的装入、逆拆、换装、预装动作号和静态最近件。以 `original / design` 核对 47 件外甲、37 件内构、41 件独立驾驶舱和 114 件合体。独立驾驶舱另有留用瞄准镜，随合体核对。名义几何试算不含材料补偿。切片、试打、保持力和寿命均未测。

## v0.3.0 几何验收

**四种装配的零件都已闭合，已装入件之间没有检出重叠。** 保存后的四个 Blender 工程重新加载同一份母件库。原网格开放边、非流形边和顶点、反向共边、悬空几何、自交、件内重叠、件间穿面与体积干涉均为零。本次没有排除任何网格岛。按打印工艺验证壁厚、补偿与重复装拆仍需实物试验。

| 工程 | 装入 / 对象 | 静态件对 | 近邻件对 | 最小净距 BU | 体积干涉 | 穿面 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Armor | 47 / 47 | 1,081 | 94 | 0.0006104 | 0 | 0 |
| Frame | 35 / 35 | 595 | 55 | 0.0006307 | 0 | 0 |
| Cockpit | 40 / 41 | 780 | 77 | 0.0006073 | 0 | 0 |
| Combined | 111 / 111 | 6,105 | 250 | 0.0006059 | 0 | 0 |

[工程哈希与实体检查](../../../../manifests/assets.json) · [母件与实例](../../../../manifests/Parts.json) · [装配顺序](../../archive/docs/Assembly.md) · [验收方法](../../archive/docs/Solids.md)

- [逐件表](Parts.csv)记录每个对象和对应的 `geometry_id`。点击[离线报告](index.html)中的编号可查看近邻，同款件可按母件编号搜索。`Cockpit_02_F` 在独立模式隐藏，在合体模式装入。
- [净距表](Contacts.csv)列出 476 对间距不大于 0.002 BU 的零件。[指定接口表](../assembly/Interfaces.csv)将其中 289 处映射到首次合并的装配步骤。近邻关系不能判定装好后的保持力。
- [两件配合抽样](Motion.csv)保留 39 个抽样位置，另有[分步路径](../assembly/Paths.csv)和[区间复核](../assembly/Travel.csv)。后者列出分组、移向和范围，不能推广到未列出的零件组合。
- [运动、止挡与拆卸](../../archive/docs/Mechanisms.md)记录 410 条行程、卡销、球窝、扁轴和双钩的检查方法，以及网页和 Blender 中的操作。
- 常用数值避让为 0.00065 BU，约合 0.0134 mm。已装件最小净距约 0.000606 BU，按默认比例约为 0.0125 mm。此数值仅为几何运算留量。请按[试件说明](Build.md)另做工艺标定。

<details>
<summary>修复前的打印审计 · 初始模型</summary>

以下保留修复前的原始记录，正文里引用的脚本与数据文件已更新。

**初始四个工程不能直接作为可拆装套件投产。** 下面的基线对应提交 `0da24cd` 中的四个检查点。报告末尾可核对工程 SHA-256。所有长度均使用 Blender 相对单位 BU，体积使用 BU³。检查不修改工程，也不导出生产用 STL。

## 基线结果

| 装配 | 已装入 / 对象数 | 有开放边的件数 | 原始开放边条数 | 至少两组分离几何的件数 | 体积干涉对 | 仅表面待复核对 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Armor | 42 / 42 | 8 | 8,132 | 4 | 75 | 14 |
| Frame | 30 / 30 | 0 | 0 | 1 | 42 | 3 |
| Cockpit | 37 / 38 | 5 | 5,630 | 14 | 73 | 0 |
| Combined | 98 / 98 | 12 | 13,446 | 17 | 231 | 25 |

Combined 复用三册的编号，不能把四行相加当作独立零件数。备用瞄准镜 `Cockpit_02_F` 在独立版只查几何，合体时参与干涉检查。合体中每件至少与另一件存在体积重叠。其中 103 对跨分册，分别为 Armor 与 Frame 49 对、Armor 与 Cockpit 20 对、Frame 与 Cockpit 34 对。

### 先修哪些位置

1. **消除零厚度和分离细节。** 三册中有开放边的 13 件为 `Armor_01_C`、`Armor_01_D`、`Armor_02_B`、`Armor_02_C`、`Armor_14`、`Armor_23`、`Armor_29`、`Armor_30`、`Cockpit_02_A`、`Cockpit_02_E`、`Cockpit_03`、`Cockpit_04`、`Cockpit_17`。在副本上合并距离不超过 10⁻⁶ BU 的顶点后，其中 11 件的开放边消失，许多是几何铭文接缝。驾驶员头盔外层及标记还剩 198 条，独立舱盖还剩 138 条。见 [cockpit.py](../../../../scripts/cockpit.py) 的 `Pose.grid`、`pilot`、`canopy`。应做内外壁并封边。试焊还使本来没有开放边的 `Armor_04` 新出现 4 条边界，其他位置也出现多面共边，不能全局焊接后直接交付。铆钉、浮字和反光贴需分别决定并入主体、做凹刻还是改成贴花。
2. **先统一母件，再挖出实际配合面。** 合体中有 22 个同号件的凸包体积相对独立版变化超过 0.1%，例如 `Frame_09` 约 +170.1%、`Armor_01_D` 约 −54.1%。刚体平移旋转不能改变这个量。需要共用的零件应采用同一份几何，分开建模伸缩段和活动子件。可先用 `Armor_07_L` 与 `Frame_01_L` 做试装，销半径 0.078、孔半径 0.058，台阶半径 0.143，孔后还有实心圆柱。参见 [armor_body.py](../../../../scripts/armor_body.py) 的 `Shoulder_Pin` 和 [frame.py](../../../../scripts/frame.py) 的 `hub`。销孔、台阶避让及可拆限位都需要重做。另需为 `Armor_16` 的实心天线外壳开出容纳 `Frame_11` 的槽。
3. **验证装入、保持、拆出。** 舱盖绕 X 轴过 (0, −0.246, 3.981) 的直线从 0° 到 −90° 每隔 5° 抽样，19 个姿态都与 `Cockpit_02_D` 有体积重叠。右侧滑动壁与舱盖需要同轴且交错的铰耳及可取出的销轴。底座和支架、轮轴与轮毂、肩销与肩盘也在接近就位时干涉。路径表只比较每行指定的两件，未验证对其他零件的避让或姿态之间的连续路径。

</details>

## 数值口径

- Blender 复开后，`verify.py` 从文件本身核对顶点、三角面、材质索引和局部刚体姿态。`solid_check.py` 对原始三角网格额外检查自交、孤岛、相邻半边方向、实体体积和直接接口。包围盒重叠时使用三角形相交与闭实体布尔交两种检查，连完全包含的情况也检查。只要交集非空、净距低于 0.0001 BU 或指定接口脱开，就会停止验收。以下为第二套统计和旧报告的字段说明。

- `Parts.csv` 中 `open_edges` 为只属于一个面的原始边。P0 要求每件 `islands` 为 1，`reversed_islands`、`excluded_islands` 和 `internal_excess` 均为 0。网格岛以共享顶点分组，多个岛可能重叠或互相包覆。`separate_groups` 用岛的世界坐标轴对齐包围盒，把间距不超过 10⁻⁶ BU 的盒归到同组，得到保守的分离组数下限。`self_hits` 为同岛中不共享顶点的三角形相交候选对数，可能包含贴合和数值误差。
- 体积计算排除开口、疑似自交、体积近零及无法构造有向流形的网格岛。用双精度 Manifold 将每件剩余闭壳按实心求并集，再做两件的布尔交。此口径可能遗漏碰撞，不能替代对实际制造件的验证。`internal_excess` 是该件参与计算的闭壳体积之和减去并集体积，多重重叠会重复累计。
- `Pairs.csv` 中 `volume` 为交集体积大于 10⁻⁶ BU³ 的零件对。`pct_smaller` 的分母是较小件参与计算的并集体积。仅表面检测有命中且体积未过阈值的列为 `surface_review`，可能只是接触。此阈值只用于过滤数值噪声。干涉量不能直接换算为应扩孔的长度。
- 合体高度约 9.695 BU。给定目标高度 H 毫米时，1 BU 对应 H / 9.695 毫米。还需确定打印工艺、材料、成型方向和标定结果，再检查最小壁厚、孔径、可拆间隙与多次装拆磨损。单件可切片和实际装配可行性均未通过实物验证。

## 重跑

最后一条命令包含[报告一致性测试](../../../../scripts/test_reports.py)。它对照母件库、场景摘要、离线报告与表格，检查每件只有一个连通表面，核对指定接口、步骤分组、抽样点与运动范围。提交前应先完成全部报告生成。

在仓库根目录运行。Blender 负责导出只读测量数据，外部 Python 负责布尔运算和几何验收。当前使用 Blender 5.3.1、Python 3.13、NumPy 2.4.4、SciPy 1.17.1、manifold3d 4.0.0 和 libigl 2.6.3。依赖装在项目缓存。已有这些版本时可跳过安装步骤。设置 `GUNDAM_PYTHON` 可指定 Blender 调用的外部解释器。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python -m pip install --target cache/print_audit/lib --only-binary=:all: numpy==2.4.4 scipy==1.17.1 manifold3d==4.0.0 libigl==2.6.3
if ($LASTEXITCODE) { throw 'Install failed' }
$env:PYTHONPATH = (Resolve-Path -LiteralPath 'cache/print_audit/lib').Path
$env:PYTHONUTF8 = '1'
& $blender -b --factory-startup --python-exit-code 1 -P scripts/verify.py
if ($LASTEXITCODE) { throw 'Scan failed' }
python scripts/print_audit.py
if ($LASTEXITCODE) { throw 'Audit failed' }
python scripts/assembly_review.py
if ($LASTEXITCODE) { throw 'Step or motion sample failed' }
# 多核机器也可用 python scripts/motion_check.py --jobs 3
python scripts/motion_check.py
if ($LASTEXITCODE) { throw 'Travel check failed' }
foreach ($test in @('mechanism_check','flex_check','neck_check','neck_retention','support_check','restraint_check','installation','handoffs','changeover','guide_check','sections','mates','prepare_kit','fit_sheet','fit_samples')) {
    python "scripts/$test.py"
    if ($LASTEXITCODE) { throw "$test failed" }
}
& $blender -b --factory-startup --python-exit-code 1 -P scripts/verify_guide_blender.py
if ($LASTEXITCODE) { throw 'Native guide failed' }
python scripts/print_tasks.py
if ($LASTEXITCODE) { throw 'Task list failed' }
python -m unittest discover -s scripts -p 'test_*.py'
```
