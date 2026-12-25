# RX-78-2 GUNDAM · EXCEED MODEL TRINITY

用 Blender 5.3.1 按 [四册装配图](Official_Manual/README.md) 建立的分件模型。打开 [合体工程](checkpoints/v007_Combined.blend) 即可查看。材质、标记和网格已保存在工程里，查看和编辑模型无需运行脚本。

[合体正面](previews/v007_Combined.png) · [合体背面](previews/v007_Combined_Rear.png) · [110 件编号总览](previews/Parts_Index.png) · [清单与原图对照](references/README.md)

## 工程版本

| 阶段 | Blender 工程 | 内容 | 预览 |
| --- | --- | --- | --- |
| 1 | [Armor](checkpoints/v001_Armor.blend) | 头部外甲、领甲和支架 | [查看](previews/v001_Armor.png) |
| 2 | [Frame](checkpoints/v002_Frame.blend) | 头部内构、传感器和支撑件 | [查看](previews/v002_Frame.png) |
| 3 | [Cockpit](checkpoints/v003_Cockpit.blend) | 核心战机驾驶舱、起落架和展示座 | [查看](previews/v003_Cockpit.png) |
| 4 | [Armor](checkpoints/v004_Armor.blend) | 按合体肩轴位置调整领甲，保留外甲支架 | [查看](previews/v004_Armor.png) |
| 5 | [Frame](checkpoints/v005_Frame.blend) | 完善头部散热结构及颈部连接，保持独立支撑 | [查看](previews/v005_Frame.png) |
| 6 | [Cockpit](checkpoints/v006_Cockpit.blend) | 完善侧架、仪表和接合细节，保留舱盖和底座 | [查看](previews/v006_Cockpit.png) |
| 7 | [Combined](checkpoints/v007_Combined.blend) | 三套合体，98 个独立网格对象 | [查看](previews/v007_Combined.png) |

## 找到零件与复位

在 Blender 的大纲视图搜索编号。外甲 01–34 共 42 个对象，内构 01–21 共 30 个对象，驾驶舱 01–30 共 38 个对象。独立驾驶舱显示 37 个对象，另一个瞄准镜在 Cockpit | Spare gunsight 集合中隐藏。

- Armor_15_V_Fin 对应外甲 15 号天线。Frame_17_Front_L 对应内构 17 号前左球头杆。Cockpit_02_E 对应驾驶舱 02 号组件中的舱盖。
- 每件均包含 part_id、manual_number、capsule、instance 和装配变换属性。A/B/C 等标识同编号子件，L/R 标识同号左右件。按编号拆出的部件与重复件分别占用独立网格。
- 合体不使用 Armor 22、Frame 02、Cockpit 02 的舱盖以及 10、15、16、18、20、21、23 和两只 24。合体时改用瞄准镜，重新配置支撑盘、活塞、机首框架和舱体。
- 如需分开展示，切到 Scripting 工作区，选择工程内的 assembly.py，按 Alt+P 运行一次。回到 3D 视图，按 N 打开 RX-78-2 侧栏。Spread parts 展开，Fit selected 复位选中件，Fit all 全部复位。Home 可将所有可见零件移入视野。复位基于检查点中的初始变换，建议将手工改动另存为新文件。

## 比例与验证范围

Z 向上，负 Y 为正面，尺寸使用相对单位。说明书未提供零件尺寸、截面或公差。外轮廓和装配关系以图示为准，隐藏面、卡榫、内壁和部分铰接结构按比例推定。活塞位置、开合件与部分接口按装配状态调整。独立版和合体版通过编号关联，部分形状随装配状态改变。

模型适合拆件查看、装配演示和渲染。网格允许零件之间局部重叠。接触检查只能排查悬空件，实体卡合、运动范围、制造公差及 3D 打印可行性均未验证。零件图中的英文名称和细分后缀为本项目添加。

## 目录与重建

- scripts 含入口 main.py、各套几何脚本、材质、灯光、相机、渲染、装配辅助和验证脚本。
- configs 保存编号范围、合体排除项、装配高度和渲染参数。manifests 按版本记录零件、位置、外包尺寸和面数，assets.json 存放检查点哈希。
- checkpoints 保存七个可编辑工程，previews 保存各版本静帧。references 指向 Official_Manual 中的原始图纸。assets、textures 预留给外部文件。
- build、renders、exports、cache 用于临时工程、渲染、导出和缓存。Git 保留目录，忽略临时内容。

在仓库根目录运行下列 PowerShell 命令可重建全部版本。重建会覆盖对应的检查点和预览，先另存手工编辑的文件。将 1..7 改为单个数字可只重建某一阶段。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
foreach ($stage in 1..7) {
    & $blender --background --factory-startup --python-exit-code 1 --python scripts/main.py -- --stage $stage
    if ($LASTEXITCODE) { throw "Build failed at stage $stage" }
}
& $blender --background --factory-startup --python-exit-code 1 --python scripts/verify.py
& $blender --background --factory-startup --python-exit-code 1 --python scripts/catalog.py
```

main.py 的 --quick 选项只往 cache 写预览，可同时使用 --rear。verify.py 重新打开全部工程，检查编号、独立网格、材质、复位和修订版接触关系。catalog.py 使用第 4 至 7 阶段工程和清单生成零件总览。

本项目为个人建模研究。原始说明书、品牌和设计的权利归各自权利人所有。
