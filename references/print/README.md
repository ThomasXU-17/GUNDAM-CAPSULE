# RX-78-2 打印与装配检查

[离线交互报告](index.html) · [逐件记录](Parts.csv) · [干涉对](Pairs.csv) · [装拆抽样](Motion.csv) · [零件编号图](../Parts_Index.png)

**参与修复**　从[逐件任务索引](Tasks.md)定位零件和装配步骤。下表记录已归档工程的检查结果。要验证新改的源码，请按[独立打印构建流程](Build.md)生成新报告和可选的试切片文件，再用[试验记录](Trial.md)提交实测结论。

**现有四个工程不能直接作为可拆装套件投产。** 下面的基线对应提交 `0da24cd` 中的四个检查点。报告末尾可核对工程 SHA-256。所有长度均使用 Blender 相对单位 BU，体积使用 BU³。检查不修改工程，也不导出生产用 STL。

## 基线结果

| 装配 | 已装入 / 对象数 | 有开放边的件数 | 原始开放边条数 | 至少两组分离几何的件数 | 体积干涉对 | 仅表面待复核对 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Armor | 42 / 42 | 8 | 8,132 | 4 | 75 | 14 |
| Frame | 30 / 30 | 0 | 0 | 1 | 42 | 3 |
| Cockpit | 37 / 38 | 5 | 5,630 | 14 | 73 | 0 |
| Combined | 98 / 98 | 12 | 13,446 | 17 | 231 | 25 |

Combined 复用三册的编号，不能把四行相加当作独立零件数。备用瞄准镜 `Cockpit_02_F` 在独立版只查几何，合体时参与干涉检查。合体中每件至少与另一件存在体积重叠。其中 103 对跨分册，分别为 Armor 与 Frame 49 对、Armor 与 Cockpit 20 对、Frame 与 Cockpit 34 对。

### 先修哪些位置

1. **消除零厚度和分离细节。** 三册中有开放边的 13 件为 `Armor_01_C`、`Armor_01_D`、`Armor_02_B`、`Armor_02_C`、`Armor_14`、`Armor_23`、`Armor_29`、`Armor_30`、`Cockpit_02_A`、`Cockpit_02_E`、`Cockpit_03`、`Cockpit_04`、`Cockpit_17`。在副本上合并距离不超过 10⁻⁶ BU 的顶点后，其中 11 件的开放边消失，许多是几何铭文接缝。驾驶员头盔外层及标记还剩 198 条，独立舱盖还剩 138 条。见 [cockpit.py](../../scripts/cockpit.py) 的 `Pose.grid`、`pilot`、`canopy`。应做内外壁并封边。试焊还使本来没有开放边的 `Armor_04` 新出现 4 条边界，其他位置也出现多面共边，不能全局焊接后直接交付。铆钉、浮字和反光贴需分别决定并入主体、做凹刻还是改成贴花。
2. **先统一母件，再挖出实际配合面。** 合体中有 22 个同号件的凸包体积相对独立版变化超过 0.1%，例如 `Frame_09` 约 +170.1%、`Armor_01_D` 约 −54.1%。刚体平移旋转不能改变这个量。需要共用的零件应采用同一份几何，分开建模伸缩段和活动子件。可先用 `Armor_07_L` 与 `Frame_01_L` 做试装，销半径 0.078、孔半径 0.058，台阶半径 0.143，孔后还有实心圆柱。参见 [armor_body.py](../../scripts/armor_body.py) 的 `Shoulder_Pin` 和 [frame.py](../../scripts/frame.py) 的 `hub`。销孔、台阶避让及可拆限位都需要重做。另需为 `Armor_16` 的实心天线外壳开出容纳 `Frame_11` 的槽。
3. **验证装入、保持、拆出。** 舱盖绕 X 轴过 (0, −0.246, 3.981) 的直线从 0° 到 −90° 每隔 5° 抽样，19 个姿态都与 `Cockpit_02_D` 有体积重叠。右侧滑动壁与舱盖需要同轴且交错的铰耳及可取出的销轴。底座和支架、轮轴与轮毂、肩销与肩盘也在接近就位时干涉。路径表只比较每行指定的两件，未验证对其他零件的避让或姿态之间的连续路径。

## 数值口径

- `Parts.csv` 中 `open_edges` 为只属于一个面的原始边。网格岛以共享顶点分组，多个岛可能重叠或互相包覆。`separate_groups` 用岛的世界坐标轴对齐包围盒，把间距不超过 10⁻⁶ BU 的盒归到同组，得到保守的分离组数下限。`self_hits` 为同岛中不共享顶点的三角形相交候选对数，可能包含贴合和数值误差。
- 体积计算排除开口、疑似自交、体积近零及无法构造有向流形的网格岛。用双精度 Manifold 将每件剩余闭壳按实心求并集，再做两件的布尔交。此口径可能遗漏碰撞，不能替代对实际制造件的验证。`internal_excess` 是该件参与计算的闭壳体积之和减去并集体积，多重重叠会重复累计。
- `Pairs.csv` 中 `volume` 为交集体积大于 10⁻⁶ BU³ 的零件对。`pct_smaller` 的分母是较小件参与计算的并集体积。仅表面检测有命中且体积未过阈值的列为 `surface_review`，可能只是接触。此阈值只用于过滤数值噪声。干涉量不能直接换算为应扩孔的长度。
- 合体高度约 9.695 BU。给定目标高度 H 毫米时，1 BU 对应 H / 9.695 毫米。还需确定打印工艺、材料、成型方向和标定结果，再检查最小壁厚、孔径、可拆间隙与多次装拆磨损。单件可切片和实际装配可行性均未通过实物验证。

## 重跑

在仓库根目录运行。Blender 负责导出只读测量数据，外部 Python 负责布尔运算。基线使用 Blender 5.3.1、Python 3.13、NumPy 2.4.4、SciPy 1.17.1 和 manifold3d 4.0.0。以下命令将依赖安装到项目缓存，重建 HTML 和三张 CSV。本文的基线数字不会自动更新。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python -m pip install --target cache/print_audit/lib --only-binary=:all: numpy==2.4.4 scipy==1.17.1 manifold3d==4.0.0
if ($LASTEXITCODE) { throw 'Install failed' }
& $blender -b --factory-startup --python-exit-code 1 -P scripts/print_scan.py
if ($LASTEXITCODE) { throw 'Scan failed' }
python scripts/print_audit.py
if ($LASTEXITCODE) { throw 'Audit failed' }
```
