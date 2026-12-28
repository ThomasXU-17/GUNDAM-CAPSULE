# RX-78-2 模型修正与贡献指南

**一次修正一个可独立验收的问题，用 `part_id` 标明范围。** 同一处接口涉及的零件可以一起改。其他造型调整、脚本重构和渲染风格变更请分开提交。

[按零件认领打印任务](references/data/engineering/print/Tasks.md) · [打印构建与实物验收](#打印构建与实物验收) · [网页与发行版](#网页与发行版) · [PR 说明模板](#pr-说明模板)

## 先定位零件

1. 在[零件编号图](references/data/archive/docs/Parts_Index.png)找到零件，再到[分件清单](manifests/)查 `id` 和对象名。编号图的缩略图各自缩放，比较比例时请看装配图。
2. 用完整的 `part_id` 搜索已有 Issue 和拉取请求（PR）。有人在改同一零件时，先在原讨论里分工。新任务在 Issue 或草稿 PR 里写明零件、装配、参考图和预期变化，从最新的 `main` 开分支。
3. 用[分册清单和装配步骤](references/script/README.md)核对编号、朝向和连接关系，合体取舍以[第 4 册](references/data/originals/manuals/04_合体方法.pdf)为准。区分图中可见的结构和按比例推定的细节。资料有冲突时，列出两处出处和判断理由，保留原图。

**只想反馈或擅长手工建模？** 可以直接提 Issue，附上标出问题的截图、说明书页码或原图步骤，以及希望怎样改。手工试改请把工程另存到 `build/`，附同视角前后图和关键参数，方便其他作者用脚本复现。

> **示例 · 核对天线根部**
>
> [外甲原图第 6 步](references/data/originals/manuals/原图/01_外甲/01_img_04.webp)展示了 15、16 号天线怎样插入 14 号红色基座。在 [armor_head.py](scripts/armor_head.py) 的 `crest()` 中搜索 `V_Fin`，两片天线共用一个循环。若调整共用截面，PR 应列出 `Armor_15` 和 `Armor_16`。在 Armor 和 Combined 中分别从正面看两侧张角，从背面看根部与 `Armor_14` 的衔接。

## 建模约定

以 `scripts/` 和 `configs/` 中可重建的内容为准。直接保存在 `checkpoints/` 里的手工修改会被下一次构建覆盖。

| 装配 | 建模入口 | 说明书编号 | 网格对象 / 装入数 |
| --- | --- | --- | ---: |
| Armor 外甲 | [头部](scripts/armor_head.py) · [领甲和支撑](scripts/armor_body.py) | 01–34 | 47 / 47 |
| Frame 内构 | [头部和支撑机构](scripts/frame.py) | 01–21 | 37 / 37 |
| Cockpit 驾驶舱 | [舱体、底座和起落架](scripts/cockpit.py) | 01–30 | 42 / 41 |
| Combined 合体 | [装配入口](scripts/main.py)依[刚体位姿](scripts/placements.py)放置同一套母件 | 沿用三套编号 | 114 / 114 |

- **编号与命名**　用 [geometry.py](scripts/geometry.py) 的 `part(number, name, suffix='')` 定义零件。工程、对象和预览使用英文名。`part_id` 由分册名 `capsule`、两位编号 `manual_number` 和可选后缀 `instance` 组成。例如 `Armor_15_V_Fin` 的 ID 是 `Armor_15`，`Frame_17_Front_L_Ball_Rod` 的 ID 是 `Frame_17_Front_L`。合体沿用原 ID，保留现有左右、前后和子件后缀。
- **分件与材质**　每个实例独占一个对象，装入后能单独选中、展开和复位。同一件在不同模式下以 `geometry_id` 链接 [Parts.blend](assets/Parts.blend) 中唯一的网格。固定螺钉和铭文与本体连为单一闭合实体。各模式共用同一套[母件规则](references/data/archive/docs/Solids.md)。复用 [materials.py](scripts/materials.py) 中的材质，改共享色值时要检查所有使用该材质的零件。
- **坐标与复位**　Z 向上，负 Y 向前，使用相对单位。头部高度和俯角由 [model.json](configs/model.json) 与 `placements.py` 统一处理，避免在零件里重复旋转。完成装配变换后由 `main.py` 记录 `assembly_xyz`、`assembly_rot`（XYZ 欧拉角，弧度）和 `assembly_scale`。
- **装配差异**　独立版保留本套形态。支撑、活塞和舱体换位写入 `placements.py`。独立活动件分开建模，销孔和滑道在母件坐标内统一加工。独立驾驶舱装入舱盖 `Cockpit_02_E`，隐藏备用瞄准镜 `Cockpit_02_F`。合体移除舱盖并装入瞄准镜。整号排除项见 `combined_omit`，其中 24 号包括左右两件。

改动编号、拆分或合并零件、改变合体取舍时，先在 Issue 列出依据、新旧 ID 对照和四套数量变化。按需同步更新配置、[验证规则](scripts/verify.py)、[编号图脚本](scripts/catalog.py)里的统计文字及相关文档。不要为消除报错而放宽检查。

## 活动件与安装说明

先从[机构与拆装](references/data/archive/docs/Mechanisms.md)和[双向动作表](references/data/engineering/assembly/Actions.csv)确认配合对象。在 [mechanisms.json](configs/mechanisms.json) 维护几何参数。按母件局部坐标放置插销或槽口，核对所有复用实例的轴、插入方向和让位。更新分步运动、反向提示及网页玩法时保留原说明书的页码。补充测试说明哪个错误动作会被挡住，按什么顺序可以通过。

改动装配、接口或共享网格后，按[完整验收命令](references/data/engineering/print/README.md#重跑)刷新各报告并核对浏览器和 Blender 回放。网页中的拆卸顺序保留步骤号，跳过的试玩动作必须在结束时回到原位。新增文字同时提供中文和英文。换位必须保持整个组件的相对姿态，离开前核对已经脱开，取件过程另行说明。

说明书开包时已装好的组件，另用[预装程序](scripts/prepare_kit.py)从散件建立，不占用原册步骤号。检查首帧所有件都能分开，整个过程只沿声明的运动换位，末帧能按原件号和位姿交回说明书。改动装入方向时，同时复核[进出空间](references/data/engineering/assembly/Access.csv)。

## 打印构建与实物验收

**当前模型可以拆件查看，整套实物的打印、拼装和无损拆卸仍待验证。** 可以只认领一个零件、一个配合面或一次复测。没有打印机也可以提交几何修正，注明下一步需要谁验证。

1. **认领。** 在 [126 件任务索引](references/data/engineering/print/Tasks.md)点编号查看现有 Issue。用[打印任务模板](.github/ISSUE_TEMPLATE/print-part.md)写出完整 ID、装配模式、说明书步骤和计划做到的阶段。接口任务把两侧 ID 都写进标题，两位作者分别改两侧时，共用一份尺寸约定和验收记录。
2. **复现和修复。** 按[打印构建指南](references/data/engineering/print/Build.md)安装审计依赖，记录修改前的结果。修改建模源码，再用相同命令复测。下例检查起落架和左轮，导出毫米坐标的试切片 STL。只做检查时去掉 `--stl`。

   ```powershell
   python scripts/print_build.py --mode Cockpit --parts Cockpit_23 Cockpit_24_L --size original --process fdm --stl
   ```

3. **验证和交接。** 在 `build/print/` 下对照两次报告中的开放边、排除的网格岛、干涉对和路径抽样。独立版和合体版都用的零件要在两种姿态下复核。用[试验记录](references/data/engineering/print/Trial.md)提交实际数据、失败照片及未解决的问题。换人时在原 Issue 写明最后验证的提交、参数和下一步。

| 可以报告的进度 | 需要的证据 |
| --- | --- |
| 几何修复 | 同一配置的前后报告，说明剩余缺陷和受影响的邻件 |
| 切片已检查 | 试件哈希、导入尺寸、方向、壁厚和关键截面的逐层预览 |
| 单件已试打 | 设备、材料、工艺参数、后处理、样本数及关键尺寸实测值 |
| 接口已试装 | 两件的版本和实测配合、装入顺序、保持与活动范围，附就位照片 |
| 可重复拆装 | 拆出路径、工具、计划与完成的循环数、磨损或损伤、复装后的保持情况 |

一次试验只覆盖记录中的零件、尺寸和工艺。脚本退出成功只表示所选件通过了脚本能检查的几何项目。界面上的展开动画、无干涉的单个姿态、一次插入成功都不足以证明可反复拆装。

## 展示模型的重建与验收

使用 Blender 5.3.1，在仓库根目录的同一个 PowerShell 会话中运行。先按本机安装位置调整路径，按[打印构建流程](references/data/engineering/print/Build.md)准备外部 Python 和几何依赖。**正式构建会覆盖同名工程和清单**，请先另存手工改动。

### 1. 从源码试渲

以天线为例，修改前后各跑一次。结果写到 `cache/Armor.png` 和 `cache/Combined.png`，第二次运行前请另存对照图。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$flags = @('--background','--factory-startup','--python-exit-code','1','--python')
foreach ($mode in 'Armor','Combined') {
    & $blender @flags scripts/main.py -- --mode $mode --quick
    if ($LASTEXITCODE) { throw "Quick render failed for $mode" }
}
```

### 2. 重建受影响的装配

- **局部修正**　母件未变时可重建指定场景。若共用几何源文件已更新，重建时会更新母件库和已有的相关场景。下例适用于两片天线，修改内构或驾驶舱的共用件时，将两段循环中的 `Armor` 换成 `Frame` 或 `Cockpit`。
- **跨模块变更**　修改公共几何、共享材质、全局装配配置或嵌入工程的 `assembly.py` 时，按 [README 的全量命令](README.md#使用-powershell-重建)重建四套。影响范围不确定时也用全量命令。
- **只改文档**　核对内容和链接即可，无需重存工程。

```powershell
foreach ($mode in 'Armor','Combined') {
    & $blender @flags scripts/main.py -- --mode $mode
    if ($LASTEXITCODE) { throw "Build failed for $mode" }
}
& $blender @flags scripts/verify.py
if ($LASTEXITCODE) { throw 'Verification failed' }
& $blender @flags scripts/catalog.py
if ($LASTEXITCODE) { throw 'Catalog failed' }
```

`verify.py` 会打开四个工程，检查编号、母件几何与刚体变换、材质、清单、合体取舍、复位、拓扑、间隙和指定接口。通过后写入 `manifests/assets.json` 并输出 `OK - all checkpoint files, meshes and combined IDs verified`，随后由 `catalog.py` 更新编号图。**验证不会重建模型**，几何源码摘要与母件库不一致时须重建。按[检查说明](references/data/engineering/print/README.md#重跑)重建逐件报告和运动表。若检查失败，按报错定位装配和对象，修正源码后重建并重新验证。

### 3. 人工复核

- [ ] 用 `git diff main -- manifests/` 对照本地最新的主分支，核对变化的 ID、装入状态、原点、角度、尺寸和面数。重建相同模型也可能改变工程的 SHA-256，不能单凭哈希判断造型是否改变。
- [ ] 在独立版与合体版对比同视角的修改前后图。检查轮廓、左右对应、接口缝隙、遮挡和明显穿插。接触检查能发现悬空件，不能保证接到正确的邻件，也不能证明实物卡合或可打印。
- [ ] 涉及装配位置时，按 [README](README.md#找到零件与复位) 试用 `Spread parts`、`Fit selected` 和 `Fit all`，确认零件回到预期位置。

想查看七视图，可在重建后运行下列命令。它读取**已保存的工程**，输出到 `cache/plates/Armor.png`。只改了脚本就运行这条命令，看到的仍是旧模型。

```powershell
& $blender @flags scripts/preview.py -- --mode Armor --quick
```

## 提交与合并

**模型 PR 先提交源码，生成物单独放在最后一次提交中，两者随同一个 PR 合入。** 可以先提交源码开草稿。准备合并时，默认由作者基于最新 `main` 和本次修正统一生成文件。若由维护者接手，请在 PR 中注明，避免重复生成。

| 提交 | 包含的内容 |
| --- | --- |
| 1 · 修正源码 | 相关脚本、配置、必要素材和说明。请阅读仓库 [LICENSE](LICENSE)。新增素材放入 `assets/` 或 `textures/`，使用相对路径，注明来源与许可，仅提交有权公开分享的内容。 |
| 2 · 更新生成物 | `assets/Parts.blend` 与 `manifests/Parts.json`、受影响的 `checkpoints/<装配名>.blend` 和 `manifests/<装配名>.json`、`manifests/assets.json`、`references/data/archive/docs/Parts_Index.png` 及对应审计表。只提交有变化的文件。 |

**遇到生成物冲突时**，例如两份 PR 都改到 `Combined.blend`，先合入其中一份。后一份从更新后的 `main` 新建分支，只移植源码提交，逐处解决脚本冲突。重新构建和验证，确认两份修正都保留后再提交生成物。不要直接选用任一方的旧 `.blend`、手拼清单或改写哈希。

试渲图附在 PR 中。`build/`、`cache/`、`renders/`、`exports/` 的临时文件、个人路径、凭据和临时签名链接不入库。打印试验只提交可复建的源码、必要配置和脱敏的实测记录。只补充实测数据时不必重存展示工程。改动共用几何时，仍要完成上面的展示模型验收。

## 版本号约定

**初始版本为 `0.1.0`。** 项目用 `a.b.c` 标记一次发布，模型和网页共用同一个版本号。

| 位次 | 何时递增 | 示例 |
| --- | --- | --- |
| `a` 大版本 | 项目达到重大里程碑时才更新，通常很少变动 | 确认首个大版本里程碑，`0.2.3 → 1.0.0` |
| `b` 功能 | 修改已有功能或引入新功能 | 网页新增零件对比功能，`0.1.1 → 0.2.0` |
| `c` 模型 | 修改模型的造型、尺寸或装配关系 | 调整脸型，`0.1.0 → 0.1.1` |

一次发布涉及多类改动时，只将最靠左的相关位加一，右侧各位归零。例如同时修改脸型并新增网页功能，从 `0.1.0` 升至 `0.2.0`。仅修改文档时沿用当前版本。

每一位用非负整数表示，除 `0` 本身外不写前导零。按从左到右的数值比较版本，因此 `0.10.0` 高于 `0.9.9`。Git 标签、网页和发布目录统一加小写 `v` 前缀。初始版对应 `v0.1.0`、`previews/v0.1.0/` 和站点路径 `/v0.1.0/`。

## 网页与发行版

**当前正式版 v0.3.11**　[版本目录](README.md#版本与下载) · [在线查看](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.11/) · [发行附件](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.3.11)

[合体天线纠正与复测](references/data/engineering/revision0311/README.md)列出定位、叠合和整组逆拆结果。另见[头甲开合与跨件验收](references/data/engineering/revision0310/README.md)。GitHub 保留标注、时间码与不含实拍的网页。含实拍的页面在[本地单独构建](viewer/README.md#在本地对照零件实拍)。推送版本标签会触发正式发布。

### v0.3.11 发布核对

2026-12-28（UTC+8）核对了 [v0.3.11 标签](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/v0.3.11)对应的提交 [`f165086`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/commit/f165086a8c7c03c0a9640f0669b7ccd1379b949e)、[附件发布记录](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/52249020950/job/161579111957)和 [Pages 部署记录](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/52249020950/job/161580265339)。从[正式发行页](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.3.11)下载两个附件并校验。

| Release 附件 | 下载字节数 | SHA-256 |
| --- | ---: | --- |
| [Blender.zip](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.11/Blender.zip) | 103,864,694 | `edcd4e63887b1a7cb6f2c046e097e643c2d912cfb934e9b18b4d76420928d39b` |
| [index.html](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.11/index.html) | 32,821,270 | `d6c3fe943767001e521923d219e93bfc1522a6b870f9ec7b10c937f76de1d463` |

[首次测试](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/52247865205)沿用旧版 M36 的固定进度值，在云端逆播时超时。[主分支复测](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/52249020950)从实际终点检查逆向移动，验证了全部发布步骤。模型、清单、预览和离线网页均保留原标签内容。

离线网页与标签逐字节一致。工程包 71 个文件中，70 个与标签中的文件逐字节一致，另一个是打包时生成的双语说明。用 Blender 5.3.1 重开解压后的四套工程，均按相对路径引用同一份母件库，共 114 份母件。外甲、内构、驾驶舱、合体各装入 47、37、41、114 件。

[首页](https://thomasxu-17.github.io/GUNDAM-CAPSULE/)默认进入 [v0.3.11](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.11/)。匿名访问首页和九个版本的网页并核对 [`gh-pages` 归档](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/7448513cc0ef520dfab0e5c59eb1f8c1ead3798a)。在线版只在离线网页中填入版本列表。用浏览器检查了桌面和手机宽度、往返切换 v0.3.6、[天线逆拆](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.11/#remove/M35/1)和[合体头甲全开](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.11/#play/helmet/10)。

### v0.3.6 发布核对

**v0.3.6**　[打开最新模型](https://thomasxu-17.github.io/GUNDAM-CAPSULE/) · [版本目录](README.md#版本与下载)

2026-12-27（UTC+8）核对了 [v0.3.6 标签](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/v0.3.6) 对应的提交 [`5436957`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/commit/5436957eb002d10a8aa1403e53a1803c55aa6a28)、[附件发布记录](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/52060150028)和 [Pages 部署记录](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/52061157573)。[正式发行页](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.3.6) 的两个附件均已下载并校验。

| Release 附件 | 下载字节数 | SHA-256 |
| --- | ---: | --- |
| [index.html](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.6/index.html) | 32,697,342 | `8b5611148c721f2dfa1af25da75a5375c486534a7d549c1d16550274355737dc` |
| [Blender.zip](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.6/Blender.zip) | 102,814,783 | `e786f538a3924c365e8649dc1c7d99c79c440ce31732166a37c7e584d958ab34` |

离线网页与标签文件逐字节一致。工程包的 60 个文件中，59 个与标签内对应文件逐字节一致，另一个是打包脚本生成的双语使用说明。解压后用 Blender 5.3.1 重新打开四个工程，确认按相对路径加载了同一份 `assets/Parts.blend`，共 113 份几何母件。外甲、内构、驾驶舱、合体分别装入 47、37、40、113 件。

当时[首页](https://thomasxu-17.github.io/GUNDAM-CAPSULE/)默认进入 [v0.3.6](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/)。八个版本可通过左上角版本号切换。[Pages 归档](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/4e95aeb2b110b639697579861f2ff67f8dba4e10)中，正式版网页与 Release 附件仅相差版本菜单。v0.2.0 和 v0.3.2 至 v0.3.5 的工程快照以固定提交和 SHA-256 校验，原始记录保留在 `main` 历史中。v0.3.1 的颈部联动在本地开发，随 v0.3.6 发布。

### 历史核对

2026-12-26（UTC+8）完成核对。[v0.3.0 标签](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/v0.3.0) 对应 [`91e48d1`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/commit/91e48d1dfe6f215a769d48b2a5100880f41a8b2c)。[附件发布记录](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/51924143709)和 [Pages 部署记录](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/actions/runs/51925149475)均已通过。从首页切换至三个版本，合体装入数按新到旧分别为 111、108 和 98。

| Release 附件 | 下载字节数 | SHA-256 |
| --- | ---: | --- |
| [index.html](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.0/index.html) | 31,304,006 | `d049042ff010247c1a509f4eda946337504364582366f5601dcc08e29be4dc49` |
| [Blender.zip](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.0/Blender.zip) | 98,521,397 | `7b45d07a0190dc80f533520dd4071bf0cb0ff3d6bc83d78757bd87ea8f11b51f` |

离线网页与标签内的文件逐字节相同。Pages 额外填入版本菜单，在线网页可按 [`gh-pages` 归档](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/1567f3af49a23c308ce53d698e99dd865fc631e4) 核对。便携包内已核对四个工程、共享母件、操作脚本、七视图和离线网页。重新打包时文件时间可能改变压缩包哈希。

| 入口 | 版本信息 |
| --- | --- |
| [v0.3.0 Release](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.3.0) · [固定链接](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.0/) | [离线网页](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.0/index.html) 包含外甲 47 件、内构 35 件、驾驶舱 40 件和合体 111 件。另见[装拆和换装](references/data/archive/docs/Mechanisms.md)及[四张七视图](previews/v0.3.0/)。 |
| [v0.2.0 历史快照](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.2.0/) | [原始提交](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/cbf5f113a0d6c8212c98829b028a2762bd0d7c0c) 内的网页按固定 SHA-256 校验后加入版本菜单，未补发历史 Release。 |
| [v0.1.0 Release](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.1.0) · [下载 index.html](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.1.0/index.html) | 标签 [`v0.1.0`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/v0.1.0) 指向提交 [`6664f77`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/commit/6664f7746678a49257cc2f6250d7042c9cf20777)。下载的附件与标签内的网页逐字节一致，SHA-256 为 `093fed4a5606fa0cf6dc968e6cf7de3d2d83af8f704ba2c40598cfa6f3f80ee5`。 |
| [GitHub Pages](https://thomasxu-17.github.io/GUNDAM-CAPSULE/) · [v0.1.0 固定链接](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.1.0/) | 已验证匿名访问。根路径进入最新版，固定链接打开对应版本。可直接用「保存网页」下载离线副本。详见[部署说明](viewer/README.md#在线浏览)。 |

### 发行流程

用浏览器离线打开 `index.html`，可按 ID 查询零件、单独查看、展开装配或对照七视图。反馈问题时附上左上角显示的版本、工程哈希前缀和视角截图。网页只装入可见件，驾驶舱备用瞄准镜请切到 Combined 查看。网页网格经过压缩，测量与打印请回到建模源码。

修改网页时同步维护中文和英文界面。用同一零件检查按编号搜索、切换语言、隔离显示和复位，再保存网页并断网重开，核对语言、视角和所选零件。

| 环节 | 维护者的操作与验收 |
| --- | --- |
| 准备新版本 | 按[版本号约定](#版本号约定)确定标签。下例假设在 `v0.3.10` 后只改脸型，使用 `v0.3.11`。工程和清单只用装配名。验证四套工程后，在新的 `previews/v0.3.11/` 生成四张七视图。按[网页构建说明](viewer/README.md)用 `npm ci --prefix viewer` 安装依赖。 |
| 试做网页 | 用 `npm run build --prefix viewer -- v0.3.11` 写入 `exports/index.html`，用 `npm test --prefix viewer` 检查交互与离线打开。 |
| 核对附件 | 用 `npm run milestone --prefix viewer -- v0.3.11` 生成 `release/index.html`。用 `npm run verify --prefix viewer -- v0.3.11` 和 `npm test --prefix viewer -- --release` 检查实际附件。验证初始版时使用 `v0.1.0`。 |
| 发布与回查 | 用同名标签指向包含模型、清单、图版和网页的提交。推送标签将触发[发布工作流](.github/workflows/viewer.yml)。从 Release 下载 `index.html`，离线打开并对照编号、零件数和哈希。更新上表的核对日期和链接。修订时发布新版本。 |

日常模型 PR 不发标签。工作流核验附件后会更新 `gh-pages` 分支，并从 `main` 发起 Pages 部署。本仓库的 Pages 环境限制了标签部署。按[在线浏览说明](viewer/README.md#在线浏览)从 `main` 部署，再实际打开根路径和版本链接，确认匿名访问可用。

**网页发行与打印验证分别记录。** 若日后随 Release 提供制造文件，应另列零件清单、尺寸、工艺、校验值、实测记录和未验证范围。

## PR 说明模板

```markdown
## 修正内容
- 关联 Issue（如有）及零件 ID
- 受影响的装配与相邻件
- 原问题和修正效果
- 说明书分册、页码或原图步骤
- 图中可见的依据与仍需推定的部分

## 验收记录
- Blender 版本、重建范围和 verify.py 结果
- 同视角前后图及相邻件检查结果
- 预期的清单变化、未验证项和已知限制

## 打印或网页变更（按需保留）
- 试件 ID、配合件、尺寸与工艺、构建命令和报告差异
- 已完成的验证阶段、实测记录、失败现象与下一位复测人需要做的事
- 网页版本、源工程哈希、离线测试结果及发行范围
```
