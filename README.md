# RX-78-2 GUNDAM · EXCEED MODEL TRINITY

**本地 v0.2.0**　[交互模型](release/index.html) · [P0 几何验收](references/Solids.md) · [逐件查询与净距](references/print/index.html) · [装配步骤](references/Assembly.md)

[**在线查看模型 · Open 3D viewer**](https://thomasxu-17.github.io/GUNDAM-CAPSULE/)　·　[v0.1.0 固定链接](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.1.0/)　·　[v0.1.0 Release](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.1.0)　·　[离线下载](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.1.0/index.html)

上方公共链接对应初始版。用浏览器即可查看四套装配，无需安装 Blender。默认中文，点页眉的 **English** 切换英文。可旋转、拆解、按编号单独查看零件，也能对照七视图。点「保存网页」即可离线打开。**初始版本为 `0.1.0`**。详见[版本号约定](CONTRIBUTING.md#版本号约定)和[网页与发行版](CONTRIBUTING.md#网页与发行版)。

Open the viewer and select **English** in the header. Choose **Save page** for an offline copy. No Blender installation or GitHub account is needed to view the model.

用 Blender 5.3.1 按[四册装配图](Official_Manual/README.md)建立的分件模型。要查看合体，请打开 [Combined.blend](checkpoints/Combined.blend)。四个场景都通过相对路径 `//../assets/Parts.blend` 链接同一个[母件库](assets/Parts.blend)。**复制工程时请一起保留 `checkpoints/` 和同级 `assets/`。** 浏览无需运行脚本。需要单文件时可用[离线网页](release/index.html)。运行 `python scripts/bundle.py` 会在 `exports/Blender.zip` 打包工程、母件库、清单和编号图。

[120 件编号图](references/Parts_Index.png) · [说明书对照](references/README.md) · [版本预览](previews/) · [工程哈希](manifests/assets.json)

想反馈问题或一起修正模型？请看[模型修正与贡献指南](CONTRIBUTING.md)，从零件编号、说明书依据和同视角对比图开始。

**参与 3D 打印与拆装验证**　从 [120 件任务索引](references/print/Tasks.md)认领一个零件或一组配合件，按[打印构建流程](references/print/Build.md)修复、试切片和复测。欢迎提交[实测数据与失败记录](references/print/Trial.md)。目前整套模型仍待实物验证。

## 四种装配

| 工程 | 装配内容 | 网格对象 | 分件清单 | v0.2.0 |
| --- | --- | ---: | --- | --- |
| [Armor](checkpoints/Armor.blend) | 头部外甲、领甲和独立支架 | 45 | [清单](manifests/Armor.json) | [七视图](previews/v0.2.0/Armor.png) |
| [Frame](checkpoints/Frame.blend) | 头部内构、传感器和独立支撑 | 35 | [清单](manifests/Frame.json) | [七视图](previews/v0.2.0/Frame.png) |
| [Cockpit](checkpoints/Cockpit.blend) | 核心战机驾驶舱、起落架、底座和备用瞄准镜 | 40 | [清单](manifests/Cockpit.json) | [七视图](previews/v0.2.0/Cockpit.png) |
| [Combined](checkpoints/Combined.blend) | 三套零件按合体说明书装配的胸像 | 108 | [清单](manifests/Combined.json) | [七视图](previews/v0.2.0/Combined.png) |

![RX-78-2 合体多视图](previews/v0.2.0/Combined.png)

每张图为 4200 × 2700 像素，含前方斜视、正面、侧面、背面、俯视、局部特写和后方斜视。正面、侧面和背面使用相同的正交比例。四张图分别放大外甲面罩、内构光学机构、驾驶员和合体头盔。

## 找到零件与复位

在 Blender 的大纲视图搜索编号。外甲 01–34 共 45 个对象，内构 01–21 共 35 个对象，驾驶舱 01–30 共 40 个对象。独立驾驶舱显示 39 个对象，另一个瞄准镜在 Cockpit | Spare gunsight 集合中隐藏。

- Armor_15_V_Fin 对应外甲 15 号天线。Frame_17_Front_L 对应内构 17 号前左球头杆。Cockpit_02_E 对应驾驶舱 02 号组件中的舱盖。
- `part_id` 标识实例，`geometry_id` 指向唯一的网格。不同位置的同款件可单独选中和复位。120 个实物实例对应 [108 份母件](manifests/Parts.json)。例如四根 `Frame_17` 杆共用一份，左右镜像有结构差异的件各自保留。合体全部沿用这套母件。
- 合体不使用 Armor 22、Frame 02、Cockpit 02 的舱盖以及 10、15、16、18、20、21、23 和两只 24。合体时改用瞄准镜，重新配置支撑盘、活塞、机首框架和舱体。
- 如需分开展示，切到 Scripting 工作区，选择工程内的 assembly.py，按 Alt+P 运行一次。回到 3D 视图，按 N 打开 RX-78-2 侧栏。Spread parts 展开，Fit selected 复位选中件，Fit all 全部复位。按 Home 可将所有可见零件移入视野。复位基于检查点中的初始变换，建议将手工改动另存为新文件。

## 比例与验证范围

[尺寸基准与打印工艺](references/Dimensions.md) · [尺寸配置](configs/dimensions.json) · [工艺与接口参数](configs/manufacturing.json) · [打印与装配检查](references/print/README.md)

[万代商品页](https://gashapon.jp/products/detail.php?jan_code=4570118196217000)标注三套合体全高约 20 厘米。四种装配按同一基准换算，默认名义高度 200 mm。用 `scripts/main.py -- --measure` 只读测量，使用 `--size`、`--height-mm` 或 `--process` 显式构建时写入 `build/sizes/`。场景以毫米显示，清单和脚本仍用 BU。工艺参数尚未标定，当前只用于尺寸换算和接口设计。

Z 向上，负 Y 为正面，尺寸使用相对单位。说明书未提供零件尺寸、截面或公差。外轮廓和装配关系以图示为准，隐藏面、卡榫、内壁和部分铰接结构按比例推定。装配时仅改变零件的刚体位姿和取舍。分离活动件、开孔和避让都在同一套母件中完成。

四个工程中的每件均为单一闭合实体。已检查 8,104 对装入件，未检出自交、穿面或体积干涉。另核对了 [78 步装配关系](references/Assembly.md)和 [60 段指定运动](references/assembly/Travel.csv)。可按[打印构建流程](references/print/Build.md)导出毫米制 STL 试件。最小壁厚、打印补偿、保持力和实物反复装拆仍待验证。零件图中的英文名称和细分后缀为本项目添加。

## 目录和版本

- `checkpoints/` 中只有四个装配工程。`manifests/Parts.json` 记录母件、几何哈希和重复实例。清单记录零件号、名称、装配状态、原点、XYZ 欧拉角（弧度）、尺寸和面数。`manifests/assets.json` 记录四个工程、母件库的 SHA-256 和各模式验收数据。
- `previews/v0.1.0/` 存放初始版图像，[v0.2.0](previews/v0.2.0/) 存放本地新图。每次发布按[版本号约定](CONTRIBUTING.md#版本号约定)使用独立目录。`a.b.c` 的三位分别表示大版本里程碑、功能变化和模型变化。每个目录都包含 `Armor.png`、`Frame.png`、`Cockpit.png` 和 `Combined.png`。常规建模和试渲不写入这些目录。
- `scripts/` 包含建模、材质、相机、灯光、预览、装配辅助和验证脚本。`configs/` 设置装配模式、编号范围、头部俯角和渲染参数。
- `Official_Manual/` 保存原图和 PDF。`references/` 存放说明书对照及当前的零件编号图。`assets/` 存放共享母件库，`textures/` 存放贴图。
- `build/`、`renders/`、`exports/`、`cache/` 分别用于临时工程、单帧渲染、导出和缓存。Git 忽略这些目录的临时内容。

## 使用 PowerShell 重建

在仓库根目录运行。重建会替换同名的程序生成工程和清单。手工改过的工程请先另存。母件未变时可用 `--mode Armor` 单独重建一个场景。修改母件源文件后会重新生成共享库并更新相关场景。加 `-- --rebuild-parts` 可强制重新计算母件。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
# 外部 Python 3.13 首次使用时安装。需要时可设置 $env:GUNDAM_PYTHON 指定对应解释器。
python -m pip install --target cache/print_audit/lib --only-binary=:all: numpy==2.4.4 scipy==1.17.1 manifold3d==4.0.0 libigl==2.6.3
if ($LASTEXITCODE) { throw 'Dependency installation failed' }
$flags = @('--background','--factory-startup','--python-exit-code','1','--python')
& $blender @flags scripts/main.py
if ($LASTEXITCODE) { throw 'Build failed' }
& $blender @flags scripts/verify.py
if ($LASTEXITCODE) { throw 'Verification failed' }
& $blender @flags scripts/catalog.py
if ($LASTEXITCODE) { throw 'Catalog failed' }
```

`verify.py` 重新打开四个工程，校验母件哈希、编号、材质、清单、刚体位姿、合体取舍、装配复位及实体拓扑，再检测各对装入件之间的间隙和干涉。通过后按[验收说明](references/print/README.md#重跑)重建审计、步骤与动作报告。`catalog.py` 由三套独立工程和合体清单生成编号图。

需要试渲时，以下命令只会写入 `cache/`。

```powershell
& $blender @flags scripts/main.py -- --mode Frame --quick --rear
& $blender @flags scripts/preview.py -- --mode Combined --quick
```

确定发布版本后，使用一个尚未占用的版本号生成四张多视图。假设下一次只调整造型，版本从 `0.2.0` 升至 `0.2.1`。脚本先核对四个工程和母件库的哈希，全部图像渲染完毕后才会发布新目录。若同名目录已存在，脚本会退出并保留原图。字体优先使用 Windows 中的 Agency FB、Arial 和 Consolas。

```powershell
& $blender @flags scripts/preview.py -- --milestone v0.2.1
```

每个版本同时保留一份可交互网页。生成七视图后，按[网页构建与发布说明](viewer/README.md)运行 `npm run milestone --prefix viewer -- v0.2.1`，把 `release/index.html` 和对应模型一起提交。推送同名标签后，[发布工作流](.github/workflows/viewer.yml)校验版本并将网页附到对应 Release。旧网页由各自的标签和 Release 保留。

Git 跟踪源文件、说明书、工程、清单、编号图和版本预览。ModelScope 的整目录镜像是独立的备份步骤。备份前检查未跟踪文件、缓存和凭据，确保临时文件清理完毕。

本项目为个人建模研究。原始说明书、品牌和设计的权利归各自权利人所有。
