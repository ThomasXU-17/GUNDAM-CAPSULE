# 交互模型、安装说明与版本发布

## 只想看模型

仓库中的 [v0.3.11 离线网页（不含实拍）](../release/index.html)与[补录的 v0.3.1 快照](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/tree/545a04f4ccfadf94400b9338edc76f6b869b1b24)可下载后本地打开。当前正式版是 v0.3.11。

[打开最新模型](https://thomasxu-17.github.io/GUNDAM-CAPSULE/) · [v0.3.11 安装说明](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.11/#install/M01) · [v0.2.0 历史快照](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.2.0/) · [v0.1.0 初始版](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.1.0/) · [Release](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.3.11)

在线查看无需登录。点「保存网页」即可保留离线副本。也可从 Release 下载原版 [index.html](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.3.11/index.html)，或在本机打开下载的文件。每个版本只需要这一个文件，模型、图片、字体和渲染代码都在里面。网页不依赖 CDN。左上角的版本号可以查看工程哈希前缀和装入件数。

[v0.3.11 内外天线对照](../references/data/engineering/revision0311/Compare.png) · [装入白翼](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.11/#install/M35/1) · [v0.3.10 装配导览](../references/data/engineering/revision0310/Showcase.md) · [Assembly tour](../references/data/engineering/revision0310/Showcase.md#english)

**中文 / English**　发行版默认中文。用页眉的「中文 / English」切换语言，视角、拆解程度、选中件和搜索内容保持不变。两种界面都支持按中英文名称和编号查找零件。「保存网页」生成的副本会保留保存时的语言。

The release opens in Chinese. Select **English** in the header to switch languages without resetting your view. Search by part ID, Chinese name or English name. **Save page** keeps the chosen language in your offline copy.

- **转动和放大**　鼠标拖动旋转，滚轮缩放，右键拖动平移。手机单指旋转、双指缩放。选用正面、侧面、背面或俯视时会重新取景。
- **找到一个零件**　点模型上的零件，或在「零件清单」输入 `Armor_15`、`天线` 或 `V Fin`。选中后可以隐藏或单独查看。「复位」会恢复装配和默认视角。
- **颈部俯仰**　在内构或合体下拖动滑杆，点「往复」连续观察，或打开[四杆特写](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#pitch/Frame/struts)。点「回正」返回 0°。
- **对照渲染图**　「渲染图集」提供四张 4200 × 2700 的 Cycles 七视图，可平移、缩放和下载。浏览器缺少 WebGL 2 时自动显示图集。
- **保存分享页**　选择装配、视角、光照和拆解程度后点「保存网页」。打开副本就能回到该状态。相机按钮只保存当前模型视图的 PNG。
- **临时看其他模型**　「导入 GLB」在本机读取内嵌资源的 GLB 2.0 文件。支持普通网格和 Meshopt，不包含 Draco 或 KTX2 解码器。保存导入模型时，分享页仅包含该模型，不带工程的发布数据。发布前请确认可以分享其中的几何与贴图。

实时画面由 Three.js 渲染。本版的四个场景共用 114 份网格，顶点坐标保留 Blender 导出的单精度值，法线与索引经 Meshopt 压缩，七视图由原始 PNG 转为 WebP。模型共用同一场景比例，相机按装配范围自动取景，屏幕上的大小不能用于测量。交互模型的零件展开滑杆遵循 [assembly.py](../scripts/assembly.py) 的展示性展开规则。驾驶舱的完成形态显示 41 件，包含分开的座椅和驾驶员。备用瞄准镜 Cockpit_02_F 会出现在安装说明和合体形态中。共用网格的零件会显示母件编号。搜索 `Frame_17_Front_L` 可查同一母件的四根杆，点其中之一只选中该实例。

## 在本地对照零件实拍

使用含实拍的单文件网页，先在「零件清单」选中零件，例如 `Armor_26`。点「单独查看」，再点「返回装配」旁的「实拍资料」。左侧可继续旋转模型，右侧可直接点缩略图或用左右方向键切图。窄屏时照片在模型下方。拖动分隔线或选中它后按方向键调整比例，双击分隔线恢复默认比例。

黄色定位框标出当前款式在图中可辨认的全部位置。点「定位框」可隐藏，重新打开资料时默认显示。用加号放大定位区域，也可滚轮缩放、双指缩放或拖动平移。点倍率还原整张图。关闭面板后仍单独查看当前零件。点「返回装配」或换件会收起实拍。

**资料范围**　按 `geometry_id` 查询[资料库](../references/script/README.md)中已核验、完整可见或局部可见的实拍。左右同款共享，原图按媒体 ID 去重。同号不同款、仅有关联、遮挡和无法确认的部位不会混入。没有匹配实拍时显示灰色「暂无实拍」。说明书仍在「安装说明」里。座椅和驾驶员使用不同的实拍框，选 `Cockpit_02_H` 可看 29 张驾驶员实拍，其中 V2 第 5214 帧可见背凹。见[实拍抽查记录](REFERENCE_CHECK.md)。

**本地构建**　准备完整的本地原图、Python 和下文所列网页构建依赖。在仓库根目录运行以下命令。已有相同版本且通过校验的模型缓存时，构建命令可加 `--ui-only`，仍会重新读取实拍资料。

```powershell
python -B references/script/ref.py check
node viewer/build.mjs v0.3.11 --local-photos
```

用浏览器打开 `cache/viewer/local-photos/index.html`。原图只嵌入一次，离线打开无需资料目录、Python 或数据库。「保存网页」会保留原图、定位数据、当前模型视角、选中的实拍与分栏比例。保存外部 GLB 时不携带本项目的资料。**含实拍的网页与副本仅供本地使用**，请勿放入公开站点、发行包或 Git。普通构建不读取实拍。`--local-photos` 与 `--review`、`--draft-guide`、`--milestone` 互斥。

在 Chrome 中验证交互后，用下面的第二条命令独立核对资料库、实际内嵌原图、全部定位框及保存副本。可将 `--public` 后的路径换为新生成的普通构建。

```powershell
node viewer/photo-test.mjs
python -B -X utf8 references/script/export/check_viewer.py cache/viewer/local-photos/index.html --saved cache/viewer/local-photos/tests/Saved.html --public release/index.html
```

## 观察颈座和四杆

从 v0.3.6 的本地构建开始，在合体或内构的「交互模型」里选「四杆特写」。拖动「颈部俯仰」，或点「往复」。前后两对杆按各自的球心和横销位置伸缩，显示相对中位的毫米行程。开「安装说明」或展开零件会回正，保存网页可保留角度和特写。独立外甲、驾驶舱及导入的模型没有该控件。详见[结构、止挡和检查](../references/data/archive/docs/NeckPitch.md)。

- `#pitch/Combined` 和 `#pitch/Frame` 打开整机，末尾加 `/struts` 直接查看四杆。系统偏好减少动态效果时，打开后保持静止。
- 经核对的本地预览可独立构建，无需覆盖正式的 `release/` 和 `exports/`。按下文准备依赖和四张多视图后，在仓库根目录依次运行以下命令。页面和便携工程包会写入 `cache/viewer/review/`。此目录可以重建，不作为长期归档位置。

```powershell
node viewer/build.mjs v0.3.11 --review
node viewer/snapshot.mjs v0.3.11 --review
node viewer/test.mjs --review
node viewer/test.mjs --review --hosted
python scripts/bundle.py --review
```

## 照着说明书安装和拆卸

**安装说明** 与 **交互模型**、**渲染图集** 并列。先选外甲、内构、驾驶舱或合体，再按编号找步骤。要试滑轨，建议从[拉出座舱](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#play/hatch)开始。演示也能在[Blender 中逐件检查](../references/data/archive/docs/Mechanisms.md#在-blender-检查运动)。

- **散件预装** 适用于还未组好的试件。A01、A02、F01、C01、M01、M07、M24、M25 八处可从当前页或步骤目录进入。用「清点」找出本组用件，点右侧的动作号定位。勾选结果回到原册后仍保留。可单独「拆回散件」，也可按「开始 M25」等按钮回到原步骤。
- 点一个动作单独播放，主播放键连续播放本步。箭头指示运动方向，进度条可停在任意中间姿态。点 **动手试装** 后拖动活动件或圆点，按键盘方向键微调，Home 和 End 跳到两端。Page Up 和 Page Down 翻页。
- **进出全程** 会将离开接口的直线移动和原动作连在一起。本版有 100 个动作提供这个按钮。比如先抬起驾驶员侧面的瞄准镜，再向前拿出。安装和拆卸都能看。用「返回」恢复原步骤与手册编号。观看两段过程中的任一位置都能保存网页。
- **原图对照** 边看模型边看日文图，原图随动作移动。点定位图标可暂停跟随。由书页按钮放大或查看整页。试拆和转轴细节有时借用同一张部位图，隐藏结构及动作参数按工程推定。
- **对位** 把相邻两件着色，蓝点和金环贴着各自的表面移动。若有多组可在列表中切换。用 **透视** 查看周围组件，或在 **接口剖面** 比较正确释放与漏掉解锁时的结果。红色代表受阻。
- **动态剖切** 在「对位」卡片和「接口剖面」中打开。镜头对准固定件，剖开当前两件。斜线填充来自两件实体在这一帧的截面。点 **看另一侧** 反转切面，点 **对合端** 定位到这段动作的配合端点。带弹性动作的接口还能跳到 **最大让位**。C09 底板横销和舱盖后轴的剖切里，**上销让位** 和 **前扣让位** 表示同步卡销的动作。换到第 1 对可看各自的卡销。蓝色与金色和接口表一致，其中任一件都可能是活动件。
- 剖切时，播放、反向和进度条只控制当前动作。行程读数以当前动作的对位端点为基准。**单侧让位** 表示运动函数给定的名义值。**退出剖切** 会保留姿态并恢复整步进度条。要查看故意省略解锁时的干涉，打开「看剖面」。设备不支持 WebGL 模板缓冲时仍可查看二维剖面。
- **拆卸顺序** 从装好的形态开始，沿原路径退出。本版的 410 个安装动作中，80 个属于会回到原位的试动，拆卸时跳过，保留 330 个动作。**反向** 只改变当前步骤的播放方向。**玩法演示** 中有 38 组连续操作。返回原步骤会定位到相应动作。组合演示临时移开的胸门和座舱按原步骤归位。
- 在 **交互模型** 点选一个零件，点 **装拆**（窄屏上是蓝色书本图标）。列表按手册顺序排列，可跳到相应的安装、拆卸或散件预装动作。在弹窗顶部切换装配，可以比较同一件在两册里的用法。点「对位」后的另一件编号，在对合端查看这两件。回到交互模型时会复原原来的视角、选择和显隐。
- **换装** 用同一套零件在三件独立成品和合体之间切换。本版两个方向各 72 页、263 个动作，跨册时按「下一步」继续。点上方进度栏查看 18 组可整组转用的组件。表格左右两侧分别跳到取下和装回的动作。**返回原册** 可回到当前动作对应的原步骤。离线副本也会保留换装进度。
- **清点零件** 支持按编号和名称过滤、标记已备件、查找首次操作和正式装入的位置。本版共列出 126 件，合体装入 114 件，另有 11 件不用，1 件舱盖只用于准备。**保存网页** 保留当前步骤、动作进度、对位选择、剖切方向、原图对照开关、语言和清点结果。
- 无 WebGL 2 的浏览器仍可翻页，查看原图、双向提示、清点表和剖面。页面直接从本文件读取打包数据，浏览器不需要运行外部脚本或连接服务器。

### v0.3.10 逐件复测

- [合体头甲](../release/index.html#play/helmet)从 M36 第 7 镜开始。保留额角和炮罩，先开盖，再让额窗绕销前倾。先开侧甲再展双颊，收回按相反顺序。[独立外甲](../release/index.html#play/shells)对应 A17 第 2 镜起的 16 个动作。
- [整机展开](../release/index.html#play/display)保留传感器低位。在第 10 段结束时，胸门、座舱和头甲同时展开。第 11 至 20 段逆序收回。三个演示会随动作切换前、后、左右视角。
- 在 `#play/名称` 后加段号可停在该段起点。直接查看[合体全开](../release/index.html#play/helmet/10)、[独立全开](../release/index.html#play/shells/9)或[连同胸门展开](../release/index.html#play/display/11)，点播放即可收回。

- [驾驶员](../release/index.html#play/pilot)在 C13 开盖后前倾，待背面脱开方舌再直提。C01 散件预装时，先将瞄准镜放在前方，驾驶员与控制台装好后再将它移回头侧。
- [内构](../release/index.html#play/sensor)与[合盖前](../release/index.html#play/optics)分别试提 13。导槽由当前头架限定。两态试提行程都为 0.60 BU。升到高位需手扶，后镜完全落槽后再合盖。
- [意见与回执](../references/data/engineering/revision0310/README.md)列出各编号的未完成项、对照图和在本机复查两份母件库的方法。

### 分享到具体动作

在 v0.3.6 中，以下入口方便逐项对照新版装拆。角度、让位距离和隐藏结构按模型推定。

| 本地入口 | 观察重点 |
| --- | --- |
| `#install/A11/1` | 托板 23 前缘抬起，后舌先入，再将前缘压平并推到底。模型试用约 8° 手持避让角，原图未标角度。 |
| `#install/A16/1` | 扶住后梁，两侧稍向外滑，保留浅插。整副 U 形领框向下放，再逐侧套住肩销。 |
| `#install/F08/4` | 内构中两片炮座薄框各随半架移动，左半架横销进入内天线根部。如需单独取下薄框，向机体左、右侧沿 X 轴直退。 |
| `#play/post` | M03 红柱接合后先收回两臂。分别拉开一侧、转回小连杆、收回该臂。 |
| `#align/M11/2/2` | 右侧格架的 C29 圆端销插入纵梁 C07。左侧在本页第一个动作，C30 对 C08。 |
| `#align/M15/1/2` | 左颈甲 C06 的短销在球座 F03_Neck 侧孔定位。第 1 对可看它与 C08 的间隙。 |
| `#align/M22/1/1`、`#align/M23/1/1` | 对照左肩销短端进入圆盘、长端进入纵梁的位置，观察两端之间的止挡。 |
| `#install/M25/6` | 第 6、7 个动作用于单独试拆再装后盖。通常后盖留在轴上，直至 M32 第 5 个动作才翻回。 |
| `#install/M26/7` | 双颊从 70° 转回到 35°，留出眼罩入口。M27 装入眼罩后再逐侧合拢。 |
| `#install/M29/1` | 先装左半架，再装内天线、右半架和眉框。两侧炮座薄框已预装。合体时内天线位置较高，靠面柱定位。 |
| `#install/M30/1` | 只取下左炮座薄框 `Frame_08_Rim`，插入 A10 再装回薄框。右侧 `Frame_07_Rim` 与 A09 同理。两侧头架始终留在原位。 |

在本地或同版静态网页地址后添加入口片段。动作和对位组都从 1 开始计数。A、F、C 和 M 分别对应 Armor、Frame、Cockpit、Combined。步骤号由本项目按装配顺序编排，日文原图保留书中的编号。下表保留 v0.3.6 的历史示例，动作号以该版为准。

| 入口 | 打开的位置 |
| --- | --- |
| [#merge](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#merge) | 从三件独立成品转为合体，从 A17 拆头开始 |
| [#split](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#split) | 从合体转回三套独立形态，从 M36 拆头开始 |
| [#merge/C06/4](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#merge/C06/4) | 在手中合上机腹小门，为 M13 做准备。末尾数字为换装页内的序号 |
| [#path/M26/3](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#path/M26/3) | 从下方抬起颊架，再推入后槽 |
| [#path/M07/4](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#path/M07/4) | 从正面送回瞄准镜，再向下就位 |
| [#prep/M25/4](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#prep/M25/4) | 从散件预装右侧甲，查看开槽销如何压入 |
| [#unpack/A02/2](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#unpack/A02/2) | 拆回散件，打开后盖 |
| [#install/M16/6](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#install/M16/6) | 左侧大缸联动、底脚落锁 |
| [#remove/M36](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#remove/M36) | 从合体成品拆下头部 |
| [#manual/A04](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#manual/A04) | 眼罩和反光箔原图 |
| [#compare/C03/5](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#compare/C03/5) | 机首右钩与原图对照 |
| [#align/M36/1/2](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#align/M36/1/2) | 头颈另一侧导槽与卡销 |
| [#slice/M36/1/2](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#slice/M36/1/2) | 在对合端打开 F08 一侧头颈卡销的三维剖切，点「最大让位」看压缩 |
| [#slice/M36/3/1](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#slice/M36/3/1) | 打开座舱导轨一侧的动态剖切 |
| [#cut/C06/1](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#cut/C06/1) | 底门扁轴解锁剖面 |
| [#play/socket](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.3.6/#play/socket) | 试拆一支球头杆，点播放或动手试装 |

在仓库完成正式网页核对后，运行 `python scripts/bundle.py --viewer` 可以把该网页、四个工程、母件库和 Blender 演示一起装进 `exports/Blender.zip`。网页和 Blender 共享配合组编号。例子 `#slice/M36/1/2` 对应演示参数 `--step M36 --shot 1 --pair 2 --cut`。

[完整双向动作表](../references/data/engineering/assembly/Actions.csv) · [接口与试件索引](../references/data/engineering/print/Fits.md) · [机构与验证边界](../references/data/archive/docs/Mechanisms.md)

## 制作一个新版本

维护者需要 Git、Node.js 24、Blender 5.3.1 和 Chrome。默认查找 Windows 或 macOS 上的标准安装位置，也可设置 `BLENDER` 和 `CHROME` 为完整可执行文件路径。以下命令在仓库根目录运行。

按[版本号约定](../CONTRIBUTING.md#版本号约定)选择标签。初始版本是 `0.1.0`。下例假设从本地 `v0.3.10` 开始迭代模型，因此使用 `v0.3.11`。实际发布时需把所有命令中的示例标签替换成同一个目标标签。

1. 按[重建说明](../README.md#使用-powershell-重建)更新工程和清单，完成[运动、支撑、拆卸和逐动作回放验证](../references/data/engineering/print/README.md#重跑)后，用 `scripts/preview.py -- --milestone v0.3.11` 生成新目录。四张 PNG 和对应工程应来自同一次建模结果。已有图版会按 Git 首次提交时的工程和清单进行核对。JSON 清单按 Git 的 LF 换行规则计算哈希，工程、母件库与 PNG 按文件原始字节计算。
2. 请保留 `references/data/originals/manuals/` 中的原始图和清单。首次使用或依赖变化后安装锁定版本。试构建写入 `exports/index.html`，不会替换发布文件。

```powershell
npm ci --prefix viewer
npm run build --prefix viewer -- v0.3.11
npm test --prefix viewer
```

3. 在浏览器中检查试构建。确认后用相同编号生成正式单文件，再验证实际附件。

```powershell
npm run milestone --prefix viewer -- v0.3.11
npm run verify --prefix viewer -- v0.3.11
npm test --prefix viewer -- --release
npm test --prefix viewer -- --release --hosted
```

正式构建会重新读取四个检查点及共享母件库，校验 SHA-256、母件映射、已装入的零件 ID 和预览图。仅在旧网页已提交且新版本号更大时才替换 `release/index.html`。同一版本的日常页面调试可以用 `npm run build --prefix viewer -- v0.3.11 --ui-only` 复用上次导出的缓存。模型、预览、安装数据、原图或版本变化后应完整构建。只测安装模块可以用 `node viewer/test.mjs --guide-only`。

4. 把已核对的工程、清单、预览、网页及相关代码随同一版本纳入 Git。标签指向包含全部文件的提交。本地 [release/index.html](../release/index.html) 对应 v0.3.11，可用 `npm run verify --prefix viewer -- v0.3.11` 验证。旧版 v0.3.6 的源路径和指纹请在原标签下核对。以下推送命令会触发对外发布，只在确定发布时执行。

```powershell
git tag -a v0.3.11 -m "RX-78-2 v0.3.11"
git push origin v0.3.11
```

[发布工作流](../.github/workflows/viewer.yml)按标签检查版本、四个工程、清单、图版及内嵌数据。GitHub 托管环境用 `npm test --prefix viewer -- --release --hosted` 在离线 Chrome 中验证实际 3D 加载、触屏语言切换、四张图版、无 WebGL 降级和版本链接。拖动过程截图、选件、保存与重开等完整交互按第 3 步在本机验收，避免在无显卡的机器上反复渲染运动中的场景。通过后用 [GitHub CLI](https://cli.github.com/manual/gh_release_create) 新建 Release 或给已有 Release 补上标签中的 `index.html`。v0.3.0、v0.3.6 与 v0.3.11 同时打包并回读 `Blender.zip`。工作流不会覆盖已有附件，网页按原始字节核验，工程包按解压后的路径和文件内容核验。此后继续更新主分支时，历史网页仍在对应标签和 Release 中。

## 调试安装动作

调试前准备好与当前模型一致的扫描缓存和分步表。用 `python scripts/installation.py --draft`、`python scripts/sections.py --draft`、`python scripts/mates.py --draft`、`python scripts/prepare_kit.py --draft`、`python scripts/changeover.py --draft` 在缓存中生成草稿。首次构建运行 `node viewer/build.mjs v0.3.11 --draft-guide`。调试界面时可加 `--ui-only` 复用同一版本的模型导出。用 `node viewer/test.mjs --draft-guide --guide-only` 检查交互。示例版本号须与本版目录一致。

正式网页校验安装数据、复核表、原图、配合标记、剖面、预装、进出空间记录及其输入哈希。草稿不能覆盖正式网页。修改几何、动作或解锁路径后要重跑受影响的检查。维护图示时同步更新 [manual.json](manual.json) 的原图裁剪位置和 [manual-focus.js](manual-focus.js) 的动作定位。原图坐标按同一步内图片从上到下拼接后的高度百分比表示。

## 在线浏览

发布工作流会重新下载正式版附件并和标签中的文件逐字节比对。通过后，工作流将静态网页更新到独立的 `gh-pages` 分支，提交信息保留下载文件的 SHA-256 和运行记录。这个分支没有建模工程的提交历史。

本仓库在 **Settings → Pages** 里选择了 **GitHub Actions**。站点面向所有访客，仓库和 Release 附件的访问权限由仓库单独控制。部署时只上传生成的站点目录。不要把 `main` 分支根目录设为发布源。

**部署已核验的网页。** 本仓库的 `github-pages` 环境限制了标签部署。标签发布后，工作流从 `main` 自动发起部署。需要重新部署时，在 **Actions → Release viewer → Run workflow** 选择 `main`，将 `milestone` 栏留空并运行。确认 `pages` 成功后，匿名打开首页和版本链接，核对左上角的版本号。

**重试附件发布。** 若需重新核验或补发附件，在同一表单的 `milestone` 栏填写已有的三段式标签，如 `v0.1.0`。工作流会先检查主分支的工程、清单、图版和网页是否仍与该标签完全一致，再从标签发布。工作流也支持 **Deploy from a branch → gh-pages → / (root)**。详见 [GitHub Pages 发布源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。

工作流从已有 `index.html` 附件的正式发行版中选择符合 `va.b.c` 格式的标签，读取各标签的网页，在临时目录生成静态站点。另保留 v0.2.0 和 v0.3.2 至 v0.3.5 的历史快照，从固定提交提取并按 SHA-256 校验。站点根路径跳转到按三段数字比较后版本号最大的页面。每个版本有独立的固定链接，如初始版本的 `/v0.1.0/`。点左上角的版本号可在正式版和历史快照之间切换。发布目录只部署独立网页。该网页包含模型和安装图示，另存的 Blender 工程和完整 PDF 分册保留在工程中。支持从相应的 Git 标签重新运行工作流。

## 文件位置

- `viewer/export.py` 只读打开检查点，导出安装件的 GLB 和透明缩略图。模型修改仍在原建模脚本中进行。
- `viewer/library.mjs` 逐件比对同号网格，将安装件和演示临时件合并为一个多场景 GLB。`viewer/kinematic-test.mjs` 解码后检查共享关系、顶点与面数、三角面退化和弹性变形复位。
- `viewer/build.mjs` 把资源与浏览器代码打入模板。`viewer/snapshot.mjs` 校验版本、来源和内嵌数据。`viewer/site.mjs` 生成可选在线归档。
- `viewer/guide.js` 管理安装、拆卸、玩法和原图对照。`guide-stage.js` 管理 3D 姿态，`kinematics.js` 处理运动和让位，`guide-drag.js` 处理试装操作，`sections.js` 显示实体剖面。`cutaway.js` 通过固定件的局部切面和模板缓冲显示实时剖切，同步使用原动画的顶点和变换。
- `viewer/visibility-test.mjs` 在五个行程位置比较活动组的单独投影和带固定件时的可见面积，查找镜头遮挡。此检查使用正交投影，忽略透明玻璃遮挡、弹片挠度和屏幕控件。
- `viewer/test.mjs` 通过 Chrome 检查离线交互、保存后重开、触屏布局、无 WebGL 降级及 HTTP 路径。临时文件在 `cache/viewer/`，不会加入 Git。
- `release/index.html` 是可直接交付的当前快照。页面包含 Three.js、Meshoptimizer、Barlow Condensed 与 Chakra Petch 的许可说明。
