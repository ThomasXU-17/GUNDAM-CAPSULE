# 从单件修复到可拆装试件

[按编号找任务](Tasks.md) · [几何审计基线](README.md) · [装配步骤](../Assembly.md) · [尺寸与工艺](../Dimensions.md) · [试验记录模板](Trial.md)

目标是让别人拿到同一版源码和试验条件，能复建零件、定位失效步骤、重复实测。**当前没有经过整套实物装拆验证的打印包。** 试件文件名里的 `.trial` 表示仍需检查切片、工艺与装配。

## 1. 选定一个能复测的问题

先在[任务索引](Tasks.md)点编号查重。用[打印任务模板](../../.github/ISSUE_TEMPLATE/print-part.md)记录作者、两侧 ID、模式、步骤、基线提交、验收动作和分工。标题可写成 `[Print] Cockpit_23 + Cockpit_24_L 轮轴就位与拆出`。接手同一问题时沿用原 Issue。

| 建议起点 | 从哪里改 | 怎么判断有所改善 |
| --- | --- | --- |
| 左轮轴 `landing_axle` | [C11](../assembly/Cockpit.md#C11) · [cockpit.py](../../scripts/cockpit.py) 的 `landing()` | `Cockpit_24_L` 能沿轴向装到 `Cockpit_23`，转动不蹭支架，有保持也能取下。改共用轴时复测右轮。 |
| 舱盖 `canopy_hinge` | [C01](../assembly/Cockpit.md#C01) · `canopy()` 和 `flightdeck()` | 先补 `Cockpit_02_E` 内外壁和边缘，再核对两侧 `Cockpit_02_C`、`Cockpit_02_D`。验证开合、销轴取出及换装瞄准镜。 |
| 肩销 `shoulder` | [A14](../assembly/Armor.md#A14) · [F05](../assembly/Frame.md#F05) · [M22–M23](../assembly/Combined.md#M22) | 核对 `Armor_07_L` 的长短端、`Frame_01_L` 盘孔、台阶避让及承力位置。用同一实体换装，并检查反向退出空间。 |

## 2. 独立构建

从仓库根目录运行。沿用审计环境的 Blender 5.3.1 和外部 Python 3.13。首次使用时安装依赖，已有同版本环境可跳过安装。Blender 不在默认路径时设置 `BLENDER` 或传 `--blender`。

```powershell
$env:BLENDER = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
python -m pip install --target cache/print_audit/lib --only-binary=:all: numpy==2.4.4 scipy==1.17.1 manifold3d==4.0.0
if ($LASTEXITCODE) { throw 'Install failed' }
python scripts/test_dimensions.py
if ($LASTEXITCODE) { throw 'Dimension tests failed' }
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
- `--process` 选取[工艺配置](../../configs/manufacturing.json)。当前 `design`、`fdm`、`resin`、`sls` 和 `mjf` 都没有实测标定值。选择工艺只记录配置，现有几何没有自动补偿。**`null` 表示未标定，不能按零处理。**
- [构建脚本](../../scripts/print_build.py)在临时目录从源码重建四套装配，重新扫描、审计，然后只为所选零件检查 STL。每次在 `build/print/<装配>-<UTC时间>/` 留下独立结果。它不读旧的审计缓存来判断修复效果，也不替换正式工程、里程碑或网页。

## 3. 判读报告

| 结果 | 需要核对的内容 |
| --- | --- |
| `report.json` | 本次配置、每 BU 毫米数、接口、源码和工程哈希、软件版本。逐件看 `blockers`、`interferences` 和试件哈希。实物状态初始为 `untested`。 |
| `index.html`、`Parts.csv` | 四套装配的交互审计与分件结果。定位开放边、疑似自交、反向壳和被排除的岛。对照独立与合体的 `hull_change_pct`，形状不同的同号件先核实能否共用。 |
| `Pairs.csv`、`Motion.csv` | 分清体积重叠和仅表面命中。体积单位为 BU³，位移用 BU，角度用度。路径只抽样指定件对，表中没有记录的接口仍需单独检查。 |
| `<part_id>.trial.stl` | 仅在指定 `--stl` 且该件通过几何筛查时写出。保留装配的世界坐标方向，顶点已换算到毫米。STL 不携带单位，按 mm、100% 导入。调整打印朝向前对照 `world_xyz_mm`，避免二次缩放。 |

**退出码 0** 表示所选件通过单件筛查。**退出码 3** 表示有件被拦截，查看同批报告，通过的件仍可单独输出。参数错误或构建中断时先看终端报错。如果运行中脚本或配置发生变化，终端会列出变化的文件，本次结果不予保留。等改动完成后重跑。

脚本遇到开放边、非流形、疑似自交、排除岛或反向壳等问题会跳过该件。它将同一件的正向闭壳按实心求并集，要求结果连通，并用 STL 的单精度坐标复核流形、三角形和体积。这个方法不判断空腔意图、最小壁厚、支撑或活动关系。用截面检查孔道和内腔是否保留，活动子件不能靠布尔并集连死。

| `blockers` 中的常见结果 | 下一步 |
| --- | --- |
| `not_installed` | 对照清单切换到实际装入该件的模式。 |
| `open_edges`、`nonmanifold_vertices`、`flipped_edges` | 在 Blender 检查边界环、共享顶点和面朝向。先区分铭文接缝、缺壁和未封口的截面。 |
| `self_hits`、`excluded_islands`、`reversed_islands` | 分岛检查自交、体积和法线。被排除的几何未参与干涉计算，相关配合需重新核对。 |
| `separate_groups`、`not_one_shell` | 查找脱离主体的细节，决定并入、改为表面标记还是单独制造。 |
| `roundtrip_failed`、`nonmanifold_stl`、`zero_area_triangle` | 检查毫米坐标写入 STL 后是否出现重合顶点、极薄面或退化三角形。修正几何后重新导出。 |

**用轮轴和舱盖核对结果。** 当前基线中，`Cockpit_23` 与 `Cockpit_24_L` 均能生成试件，但就位时仍约有 0.003364 BU³ 交叠，不能据此认可轮轴配合。舱盖 `Cockpit_02_E` 有 316 条原始开放边及 3 个被排除的岛，按下方命令会留下报告并拦截导出。数字随修复变化，以当次报告为准。

```powershell
python scripts/print_build.py --mode Cockpit --parts Cockpit_02_E --size original --process fdm --stl
```

## 4. 修复、标定与装拆

1. **修正母件。** 在建模脚本中补内外壁、封边、统一法线，逐个处理浮字、贴花和悬空几何。不可全局焊接、删掉报错岛或依赖切片器自动补洞来通过检查。需要相对运动的部分应能单独运动。新增分件时按[贡献指南](../../CONTRIBUTING.md#建模约定)保留 ID 映射。
2. **约定接口。** 配合双方共用一个名义尺寸、轴线和接口名。直径差包含两倍单边径向间隙，以及孔径补偿减轴径补偿。轴向间隙、壁厚、最小特征和直径容差分别记录。按[尺寸基准](../Dimensions.md)将毫米转换为 BU，不能用干涉体积直接推算扩孔量。
3. **先标定，再试打。** 在相同设备、材料、朝向和后处理条件下做一组孔轴或卡扣试片。先定测点、允许范围和样本数，记录各档目标值、实测值和失效现象。把有证据的参数写到对应工艺或接口覆盖项，注明试验记录。保留未标定项。几何脚本实际采用这些参数后，核对导出尺寸确实随参数变化。
4. **逐层检查。** 复核切片尺寸、薄壁、孔道、桥接、支撑可达性和可清理性，再打印目标件。测量后处理后的关键尺寸，记录打磨、扩孔、胶粘等人工干预。需要手修的样本不能直接作为原始模型通过的证据。
5. **先试配，再装总成。** 对照[装配检查](../Assembly.md)，看定位面是否实际接触、承力点是否悬空。检查装入、就位保持、活动全程、工具进入和反向退出。增加相邻件后重测，不能只看终态。用同一批件在独立与合体间换装。
6. **按预先约定的循环数复测。** 每轮完成装入、保持、拆出、复装，记录卡滞、松脱、磨损、裂纹和首次失效轮次。破坏性拆解或依靠永久胶粘固定的接口不能标为可重复拆装。只有所有必要接口和整套顺序都经验证后，才能对该版本与工艺声明整套可拆装。

## 5. 交接与更新

复制[试验记录](Trial.md)，关联 Issue 和提交。未做的步骤明确标为未测。另一位作者可按相同条件复测，复测结果单独留档。更换母件、配合件、尺寸、材料或关键工艺后，重新验证受影响的结论。无需等待整机完成才提交一项修复。

试件和临时报告留在忽略目录。共享源码变更通过展示模型验收后，如需更新仓库的审计基线，按[审计重跑步骤](README.md#重跑)更新正式报告，再按[装配检查](../Assembly.md)更新装配表，最后运行 `python scripts/print_tasks.py` 重建索引。一起复核数字与说明。日常试打不触发网页发布，也不将试件当作 Release 制造包。
