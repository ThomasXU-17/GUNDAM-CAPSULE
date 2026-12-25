# 交互模型与版本发布

## 只想看模型

**本地 v0.2.0**　打开 [release/index.html](../release/index.html) 查看共享母件版。下面的公共链接保留初始版。

[打开最新模型](https://thomasxu-17.github.io/GUNDAM-CAPSULE/) · [查看 v0.1.0](https://thomasxu-17.github.io/GUNDAM-CAPSULE/v0.1.0/) · [v0.1.0 Release](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/tag/v0.1.0)

在线查看无需登录。点「保存网页」即可保留离线副本。也可从 Release 下载原版 [index.html](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/releases/download/v0.1.0/index.html)，或在本机打开 [release/index.html](../release/index.html)。每个版本只需要这一个文件，模型、图片、字体和渲染代码都在里面。网页不依赖 CDN。左上角的版本号可以查看工程哈希前缀和装入件数。

**中文 / English**　发行版默认中文。用页眉的「中文 / English」切换语言，视角、拆解程度、选中件和搜索内容保持不变。两种界面都支持按中英文名称和编号查找零件。「保存网页」生成的副本会保留保存时的语言。

The release opens in Chinese. Select **English** in the header to switch languages without resetting your view. Search by part ID, Chinese name or English name. **Save page** keeps the chosen language in your offline copy.

- **转动和放大**　鼠标拖动旋转，滚轮缩放，右键拖动平移。手机单指旋转、双指缩放。选用正面、侧面、背面或俯视时会重新取景。
- **找到一个零件**　点模型上的零件，或在「零件清单」输入 `Armor_15`、`天线` 或 `V Fin`。选中后可以隐藏或单独查看。「复位」会恢复装配和默认视角。
- **对照渲染图**　「渲染图集」提供四张 4200 × 2700 的 Cycles 七视图，可平移、缩放和下载。浏览器缺少 WebGL 2 时自动显示图集。
- **保存分享页**　选择装配、视角、光照和拆解程度后点「保存网页」。打开副本就能回到该状态。相机按钮只保存当前模型视图的 PNG。
- **临时看其他模型**　「导入 GLB」在本机读取内嵌资源的 GLB 2.0 文件。支持普通网格和 Meshopt，不包含 Draco 或 KTX2 解码器。保存导入模型时，分享页仅包含该模型，不带工程的发布数据。发布前请确认可以分享其中的几何与贴图。

实时画面由 Three.js 渲染。GLB 做了网格量化和压缩，七视图由原始 PNG 转为 WebP。模型固定共用一个场景比例，相机按装配范围自动取景，屏幕上的大小不能用于测量。滑杆遵循 [assembly.py](../scripts/assembly.py) 的展示性展开规则，未模拟装配运动或碰撞。驾驶舱只展示已装入的 39 件，备用瞄准镜仅随合体出现。共用网格的零件会显示母件编号。搜索 `Frame_17_Front_L` 可查同一母件的四根杆，点其中之一仍只选中该实例。

## 制作一个新版本

维护者需要 Git、Node.js 24、Blender 5.3.1 和 Chrome。默认查找 Windows 或 macOS 上的标准安装位置，也可设置 `BLENDER` 和 `CHROME` 为完整可执行文件路径。以下命令在仓库根目录运行。

按[版本号约定](../CONTRIBUTING.md#版本号约定)选择标签。初始版本是 `0.1.0`。下例假设从本地 `v0.2.0` 开始只修改模型，因此使用 `v0.2.1`。实际发布时需把所有命令中的示例标签替换成同一个目标标签。

1. 按[重建说明](../README.md#使用-powershell-重建)更新工程和清单，通过 `scripts/verify.py` 后用 `scripts/preview.py -- --milestone v0.2.1` 生成新目录。四张 PNG 和对应工程应来自同一次建模结果。已有图版会按 Git 首次提交时的工程和清单进行核对。JSON 清单按 Git 的 LF 换行规则计算哈希，工程、母件库与 PNG 按文件原始字节计算。
2. 第一次使用或依赖变化后安装锁定版本。试构建写入 `exports/index.html`，不会替换发布文件。

```powershell
npm ci --prefix viewer
npm run build --prefix viewer -- v0.2.1
npm test --prefix viewer
```

3. 在浏览器中检查试构建。确认后用相同编号生成正式单文件，再验证实际附件。

```powershell
npm run milestone --prefix viewer -- v0.2.1
npm run verify --prefix viewer -- v0.2.1
npm test --prefix viewer -- --release
```

正式构建会重新读取四个检查点及共享母件库，校验 SHA-256、母件映射、已装入的零件 ID 和预览图。仅在旧网页已提交且新版本号更大时才替换 `release/index.html`。同一版本的日常页面调试可以用 `npm run build --prefix viewer -- v0.2.1 --ui-only` 复用上次导出的缓存。模型、预览或版本变化后应完整构建。

4. 把已核对的工程、清单、预览、网页及相关代码随同一版本纳入 Git。标签指向包含全部文件的提交。本地 [release/index.html](../release/index.html) 可直接运行 `npm run verify --prefix viewer -- v0.2.0` 验证。以下推送命令会触发对外发布，只在确定发布时执行。

```powershell
git tag -a v0.2.1 -m "RX-78-2 v0.2.1"
git push origin v0.2.1
```

[发布工作流](../.github/workflows/viewer.yml)按标签检查版本、四个工程、清单、图版及内嵌数据。GitHub 托管环境用 `npm test --prefix viewer -- --release --hosted` 在离线 Chrome 中验证实际 3D 加载、触屏语言切换、四张图版、无 WebGL 降级和版本链接。拖动过程截图、选件、保存与重开等完整交互按第 3 步在本机验收，避免在无显卡的机器上反复渲染运动中的场景。通过后用 [GitHub CLI](https://cli.github.com/manual/gh_release_create) 新建 Release 或给已有 Release 补上标签中的 `index.html`。已存在的同名附件必须逐字节一致，工作流不会覆盖它。此后继续更新主分支时，历史网页仍在对应标签和 Release 中。

## 在线浏览

发布工作流会重新下载正式版附件并和标签中的文件逐字节比对。通过后，工作流将静态网页更新到独立的 `gh-pages` 分支，提交信息保留下载文件的 SHA-256 和运行记录。这个分支没有建模工程的提交历史。

本仓库在 **Settings → Pages** 里选择了 **GitHub Actions**。站点面向所有访客，仓库和 Release 附件的访问权限由仓库单独控制。部署时只上传生成的站点目录。不要把 `main` 分支根目录设为发布源。

**部署已核验的网页。** 本仓库的 `github-pages` 环境限制了标签部署。确认标签的 `publish` 和 `archive` 步骤成功后，在 **Actions → Release viewer → Run workflow** 选择 `main`，将 `milestone` 栏留空并运行。确认 `pages` 成功后，匿名打开首页和版本链接，核对左上角的版本号。

**重试附件发布。** 若需重新核验或补发附件，在同一表单的 `milestone` 栏填写已有的三段式标签，如 `v0.1.0`。工作流会先检查主分支的工程、清单、图版和网页是否仍与该标签完全一致，再从标签发布。工作流也支持 **Deploy from a branch → gh-pages → / (root)**。详见 [GitHub Pages 发布源说明](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)。

工作流从已有 `index.html` 附件的正式发行版中选择符合 `va.b.c` 格式的标签，读取各标签的网页，在临时目录生成静态站点。站点根路径跳转到按三段数字比较后版本号最大的页面。每个版本有独立的固定链接，如初始版本的 `/v0.1.0/`。点左上角的版本号可在已发布的页面之间切换。发布目录只包含网页，不包含整个仓库、Blender 工程或说明书。支持从相应的 Git 标签重新运行工作流。

## 文件位置

- `viewer/export.py` 只读打开检查点，导出安装件的 GLB 和透明缩略图。模型修改仍在原建模脚本中进行。
- `viewer/build.mjs` 把资源与浏览器代码打入模板。`viewer/snapshot.mjs` 校验版本、来源和内嵌数据。`viewer/site.mjs` 生成可选在线归档。
- `viewer/test.mjs` 通过 Chrome 检查离线交互、保存后重开、触屏布局、无 WebGL 降级及 HTTP 路径。临时文件在 `cache/viewer/`，不会加入 Git。
- `release/index.html` 是可直接交付的当前快照。页面包含 Three.js、Meshoptimizer、Barlow Condensed 与 Chakra Petch 的许可说明。
