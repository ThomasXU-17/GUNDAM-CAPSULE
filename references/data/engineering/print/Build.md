# 从单件修复到可拆装试件

[按编号找任务](Tasks.md) · [几何审计基线](README.md) · [装配步骤](../../archive/docs/Assembly.md) · [尺寸与工艺](../../archive/docs/Dimensions.md) · [试验记录模板](Trial.md)

目标是让别人拿到同一版源码和试验条件，能复建零件、定位失效步骤、重复实测。**当前没有经过整套实物装拆验证的打印包。** 试件文件名里的 `.trial` 表示仍需检查切片、工艺与装配。

## 1. 选定一个能复测的问题

先在[任务索引](Tasks.md)点编号查重。用[打印任务模板](../../../../.github/ISSUE_TEMPLATE/print-part.md)记录作者、两侧 ID、模式、步骤、基线提交、验收动作和分工。标题可写成 `[Print] Cockpit_23 + Cockpit_24_L 轮轴就位与拆出`。接手同一问题时沿用原 Issue。

| 建议起点 | 从哪里改 | 怎么判断有所改善 |
| --- | --- | --- |
| 左轮轴 `landing_axle` | [C11](../assembly/Cockpit.md#C11) · [cockpit.py](../../../../scripts/cockpit.py) 的 `landing()` | `Cockpit_24_L` 能沿轴向装到 `Cockpit_23`，转动不蹭支架，有保持也能取下。改共用轴时复测右轮。 |
| 舱盖 `canopy_hinge` | [C01](../assembly/Cockpit.md#C01) · `canopy()` 和 `flightdeck()` | 核对 `Cockpit_02_E` 的内外壁、封边及两侧 `Cockpit_02_C`、`Cockpit_02_D`。验证开合、销轴取出及换装瞄准镜。 |
| 肩销 `shoulder` | [A14](../assembly/Armor.md#A14) · [F05](../assembly/Frame.md#F05) · [M22–M23](../assembly/Combined.md#M22) | 核对 `Armor_07_L` 的长短端、`Frame_01_L` 盘孔、台阶避让及承力位置。用同一实体换装，并检查反向退出空间。 |

## 2. 独立构建

从仓库根目录运行。沿用审计环境的 Blender 5.3.1 和外部 Python 3.13。首次使用时安装依赖，已有同版本环境可跳过安装。Blender 不在默认路径时设置 `BLENDER` 或传 `--blender`。

```powershell
$env:BLENDER = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python -m pip install --target cache/print_audit/lib --only-binary=:all: numpy==2.4.4 scipy==1.17.1 manifold3d==4.0.0 libigl==2.6.3
if ($LASTEXITCODE) { throw 'Install failed' }
python scripts/test_dimensions.py
if ($LASTEXITCODE) { throw 'Dimension tests failed' }
python scripts/test_solids.py
if ($LASTEXITCODE) { throw 'Solid tests failed' }
python scripts/test_print_build.py
if ($LASTEXITCODE) { throw 'Print build tests failed' }
```

先跑一次原始模型，改源码后再跑一次。以下两种用法分别生成检查报告和试切片文件。

```powershell
python scripts/print_build.py --mode Cockpit --parts Cockpit_23 Cockpit_24_L --size original --process fdm
python scripts/print_build.py --mode Cockpit --parts Cockpit_23 Cockpit_24_L --size original --process fdm --stl
```

- `--mode` 选取试件所在的装配姿态，`--parts` 接一个或多个该装配清单里的完整 ID。跨分册配合在 `Combined` 下检查。未装入的备用件只做几何记录，例如 `Cockpit_02_F` 从合体模式导出。
- `--size` 可选 `compact`、`original`、`large`，也可改用 `--height-mm 240` 指定合体名义高度。两者互斥。所有分册沿用同一个换算比例。
- `--process` 选取[工艺配置](../../../../configs/manufacturing.json)。当前 `design`、`fdm`、`resin`、`sls` 和 `mjf` 都没有实测标定值。选择工艺只记录配置，现有几何没有自动补偿。**`null` 表示未标定，不能按零处理。**
- [构建脚本](../../../../scripts/print_build.py)在临时目录从源码重建四套装配，重新扫描、审计，然后只为所选零件检查 STL。每次在 `build/print/<装配>-<UTC时间>/` 留下独立结果。它不读旧的审计缓存来判断修复效果，也不替换正式工程、里程碑或网页。

### 按母件导出整套试件

打印件与手册的起点有一处区别。手册会先拆已经装好的组件。分件试打时可按[散件预装](../../archive/docs/Mechanisms.md#从散件装到开包状态)还原开包状态，再从原册开始。若测试目标只是一个接口，可在网页的预装清点表直接跳到该动作。

先按[静态检查流程](README.md#重跑)用 Blender 执行 `scripts/verify.py`。它会从四个场景回读母件和局部坐标。系统会检查工程、母件库及缓存哈希，再按 `geometry_id` 导出，每种形状只生成一个文件。

```powershell
python scripts/trial_set.py
python scripts/trial_set.py --size compact --check-only
python scripts/trial_set.py --size large --check-only
```

默认输出在 `build/print/original/design/Parts/`。每种母件导出一个 `*.trial.stl`，同目录生成 `Inventory.csv`、`Assembly.json` 和 `Report.json`。v0.3.10 沿用 v0.3.9 的备料数，按下表复算。

| 制作范围 | STL 种数 | 打印件数 | 复算与备料依据 |
| --- | ---: | ---: | --- |
| 三册整套，含备用瞄准镜及合体留件 | 114 | 126 | 合并 [Armor](../../../../manifests/Armor.json)、[Frame](../../../../manifests/Frame.json)、[Cockpit](../../../../manifests/Cockpit.json) 的全部实例，按 `geometry_id` 分组，分组键与[母件清单](../../../../manifests/Parts.json)的 `meshes` 核对。导出后按同版用量表每行的 `quantity` 备料，`instances` 列出这些实例的 ID。 |
| 只做合体 | 103 | 114 | 在[合体清单](../../../../manifests/Combined.json)中选 `installed` 为真的实例，按 `geometry_id` 分组得到文件种数，计实例数得到打印件数。导出后选用量表中 `Combined` 大于零的行，按该列数量备料。 |

`Inventory.csv` 的 `file` 列给出实际文件名，`Armor`、`Frame`、`Cockpit`、`Combined` 各列记录同一批母件在相应形态中的装入数量。复做 v0.3.0 时，全套为 111 种、123 件，合体为 100 种、111 件。v0.3.6 多出的两件为独立炮座薄框 `Frame_07_Rim`、`Frame_08_Rim`。v0.3.9 在 v0.3.6 至 v0.3.8 的 113 种、125 件基础上拆出独立驾驶员 `Cockpit_02_H`，两种备料方案各增加一件。实际导出数量和文件按同版用量表核对。[导出逻辑](../../../../scripts/trial_set.py)

试件采用局部轴和毫米坐标，尚未设定摆放方向、支撑或工艺补偿。每个文件写出后重新还原顶点索引，检查单一闭合、方向、自交及体积。`--check-only` 检查后不保留 STL。若已保留的同名试件不同，脚本会停止以便先另存旧试件。

按[完整验收流程](README.md#重跑)更新运动和接口证据后，运行 `python scripts/bundle.py --trials` 会将已检查的文件打到 `exports/TrialParts.zip`，并另打一个 `FitSamples.zip`。[小样包](Samples.md)从中选出 10 份原样 STL，按数量共 11 个试件。它自带用量、顺序、正反提示、对位链接和空白试验表。先试插接、扁轴、球窝和换装，再用[接口表](Fits.md)取其余配合件。不要把小样用量叠加到整套用量。

[STL 复装检查](../../../../scripts/trial_layouts.py)会把写出的文件重新读入，重建实际三角面及顶点索引，逐面核对绕向和毫米换算。随后对同一批文件复原四种形态，重新检查全部装入件对、表面穿越、近邻连通和指定接口。`Report.json` 中的 `assemblies` 给出各形态的最小净距和相对 Blender 的最大顶点位置误差。

若二进制 STL 用原点换算到毫米后产生了原网格没有的自交，脚本会先查源网格，再把文件原点移到该母件局部坐标的三个最小值处重试一次，重新校验每个顶点、三角形、绕向、闭合和体积。重试失败就停止导出。只有换过原点的母件列入 `stl_origins_local_BU`，这是相对 Blender 母件原点的偏移，单位 BU。复装矩阵已计入这项平移。母件、安装位姿及尺寸均不变。

`Assembly.json` 的 `modes → Combined → parts` 按实例编号索引。每条记录包含母件号、STL 文件名和 `matrix_mm`。矩阵按行存储，局部点与世界点都使用毫米。示例用 NumPy 计算同一个母件在合体左前杆位置的世界坐标，`v` 为从该 STL 读取的 N×3 顶点矩阵。

```python
import json
from pathlib import Path
import numpy as np

folder = Path('build/print/original/design/Parts')
layout = json.loads((folder/'Assembly.json').read_text(encoding='utf-8'))
rod = layout['modes']['Combined']['parts']['Frame_17_Front_L']
transform = np.asarray(rod['matrix_mm'])

def world_mm(v):
    return np.asarray(v) @ transform[:3, :3].T + transform[:3, 3]
```

无需再次缩放。位姿表用于检查组装，实际切片时各件应分开排布并选择成形方向。

需要转移文件时，在根目录运行 `python scripts/bundle.py --trials`。它会核对母件库、工程和用量表哈希，在 `exports/` 分别写入 `Blender.zip` 与 `TrialParts.zip`。后者只包含默认尺寸，按毫米导入。

## 3. 判读报告

| 结果 | 需要核对的内容 |
| --- | --- |
| `report.json` | 本次配置、每 BU 毫米数、接口、源码和工程哈希、软件版本。逐件看 `blockers`、`interferences` 和试件哈希。实物状态初始为 `untested`。 |
| `index.html`、`Parts.csv` | 四套装配的交互审计与分件结果。定位开放边、疑似自交、反向壳和被排除的岛。对照独立与合体的 `hull_change_pct`，形状不同的同号件先核实能否共用。 |
| `Pairs.csv`、`Motion.csv` | 分清体积重叠和仅表面命中。体积单位为 BU³，位移用 BU，角度用度。路径只抽样指定件对，表中没有记录的接口仍需单独检查。 |
| `<part_id>.trial.stl` | 仅在指定 `--stl` 且该件通过几何筛查时写出。保留装配的世界坐标方向，顶点已换算到毫米。STL 不携带单位，按 mm、100% 导入。调整打印朝向前对照 `world_xyz_mm`，避免二次缩放。 |

**退出码 0** 表示所选件通过单件筛查。**退出码 3** 表示有件被拦截，查看同批报告，通过的件仍可单独输出。参数错误或构建中断时先看终端报错。如果运行中脚本或配置发生变化，终端会列出变化的文件，本次结果不予保留。等改动完成后重跑。

遇到开放边、非流形、疑似自交、多层分离壳或排除岛时，脚本会跳过该件。STL 写入前用单精度坐标重新索引，再检查连通表面、朝向、三角形、实体体积和自交。贯穿孔和开口凹槽应与外表面连续。封闭内壳会被拦截，避免内部滞留树脂。仍需逐层核对孔道、壁厚与支撑，活动子件要分别成形。

| `blockers` 中的常见结果 | 下一步 |
| --- | --- |
| `not_installed` | 对照清单切换到实际装入该件的模式。 |
| `open_edges`、`nonmanifold_vertices`、`flipped_edges` | 在 Blender 检查边界环、共享顶点和面朝向。先区分铭文接缝、缺壁和未封口的截面。 |
| `self_hits`、`excluded_islands`、`reversed_islands` | 分岛检查自交、体积和法线。被排除的几何未参与干涉计算，相关配合需重新核对。 |
| `separate_groups`、`multiple_surfaces`、`not_one_shell` | 查找脱离主体的细节和封闭内壳，核对设计意图与连通性。 |
| `roundtrip_failed`、`nonmanifold_stl`、`zero_area_triangle` | 检查毫米坐标写入 STL 后是否出现重合顶点、极薄面或退化三角形。修正几何后重新导出。 |

**用轮轴和舱盖核对结果。** 旧版轮轴与左轮交叠约 0.003364 BU³，舱盖有 316 条开放边。v0.3.0 中，`Cockpit_23`、`Cockpit_24_L` 和 `Cockpit_02_E` 均为单层闭合网格，可以导出试件。轮轴与左轮就位无重叠。左右轮的 360° 转动与舱盖的 90° 开合见[运动记录](../assembly/Travel.csv)。实物旋转阻力、保持力和销轴取出仍待实测。

```powershell
python scripts/print_build.py --mode Cockpit --parts Cockpit_02_E --size original --process fdm --stl
```

## 4. 修复、标定与装拆

1. **修正母件。** 在建模脚本中补内外壁、封边、统一法线，逐个处理浮字、贴花和悬空几何。不可全局焊接、删掉报错岛或依赖切片器自动补洞来通过检查。需要相对运动的部分应能单独运动。新增分件时按[贡献指南](../../../../CONTRIBUTING.md#建模约定)保留 ID 映射。
2. **约定接口。** 配合双方共用一个名义尺寸、轴线和接口名。直径差包含两倍单边径向间隙，以及孔径补偿减轴径补偿。轴向间隙、壁厚、最小特征和直径容差分别记录。按[尺寸基准](../../archive/docs/Dimensions.md)将毫米转换为 BU，不能用干涉体积直接推算扩孔量。
3. **先标定，再试打。** 在相同设备、材料、朝向和后处理条件下做一组孔轴或卡扣试片。先定测点、允许范围和样本数，记录各档目标值、实测值和失效现象。把有证据的参数写到对应工艺或接口覆盖项，注明试验记录。保留未标定项。几何脚本实际采用这些参数后，核对导出尺寸确实随参数变化。
4. **逐层检查。** 复核切片尺寸、薄壁、孔道、桥接、支撑可达性和可清理性，再打印目标件。测量后处理后的关键尺寸，记录打磨、扩孔、胶粘等人工干预。需要手修的样本不能直接作为原始模型通过的证据。
5. **先试配，再装总成。** 对照[装配检查](../../archive/docs/Assembly.md)，看定位面是否实际接触、承力点是否悬空。检查装入、就位保持、活动全程、工具进入和反向退出。增加相邻件后重测，不能只看终态。用同一批件在独立与合体间换装。
6. **按预先约定的循环数复测。** 每轮完成装入、保持、拆出、复装，记录卡滞、松脱、磨损、裂纹和首次失效轮次。破坏性拆解或依靠永久胶粘固定的接口不能标为可重复拆装。只有所有必要接口和整套顺序都经验证后，才能对该版本与工艺声明整套可拆装。

## 5. 交接与更新

复制[试验记录](Trial.md)，关联 Issue 和提交。未做的步骤明确标为未测。另一位作者可按相同条件复测，复测结果单独留档。更换母件、配合件、尺寸、材料或关键工艺后，重新验证受影响的结论。无需等待整机完成才提交一项修复。

试件和临时报告留在忽略目录。共享源码变更通过展示模型验收后，如需更新仓库的审计基线，按[审计重跑步骤](README.md#重跑)更新正式报告，再按[装配检查](../../archive/docs/Assembly.md)更新装配表，最后运行 `python scripts/print_tasks.py` 重建索引。一起复核数字与说明。日常试打不触发网页发布，也不将试件当作 Release 制造包。
