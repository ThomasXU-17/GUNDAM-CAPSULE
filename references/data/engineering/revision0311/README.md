# v0.3.11 · 内外天线叠合

[并排或滑动对照](Review.html)　·　[合体装入](../../../../release/index.html#install/M35/1)　·　[逆拆](../../../../release/index.html#remove/M35/1)　·　[重开网格测量](Fit.json)　·　[改动清单](Scope.csv)

![左列为旧版，右列为修正后的斜前方和正前方](Compare.png)

正常合体时，机右 F10 沿 A15 背面收尖，机左 F11 沿 A16 背面收尖。从正面看只有一对翼尖。大角度斜看仍能看到贴在白色边缘的黑色齿列。抽出整组白翼后，可以看到留在头架上的完整黑翼。

## 看图顺序

1. [内构册第 6 页](../../originals/manuals/原图/02_内构/02_img_04.webp)与[合体册第 29 页](../../originals/manuals/原图/04_合体方法/00_img_19.webp)给出了双翼装入 09 的方向。右上角斜视图中的近翼较平，下方正视图则能看到两翼基本对称。
2. [合体册第 36–37 页](../../originals/manuals/原图/04_合体方法/00_img_22.jpg)先装白翼和额心，再接眉檐与定位键。第 37 页明确要求外天线叠着内天线插入，键插入深处的孔。下方完成图可检查收尖和层次。
3. [V4_00489](../../observations/video/Timecodes.md#v4_00489)、[V4_00584](../../observations/video/Timecodes.md#v4_00584)、[V4_00633](../../observations/video/Timecodes.md#v4_00633)、[V4_00677](../../observations/video/Timecodes.md#v4_00677)及[V3_05770](../../observations/video/Timecodes.md#v3_05770)显示白翼随额心向前分离，黑翼留在原位。画面中的分叉随前移量和视角变化。仅凭手扶和松手状态无法确定独立转轴或展开止点。

## 修正范围

基线为 v0.3.10 的 `d1483bb`。旧版把斜视下的角度用在了整片黑翼上，所以白翼完全装入后仍露出两支黑尖。按[用户纠正单](../../research/corrections/issues/Frame_10-01-inner-fins/Issue.md)，以合体就位状态校正两片母件。原评估、回执和旧版预览保留。

- [aerial.py](../../../../scripts/aerial.py) 以底托双销外侧的 0.165 BU 截面为界，保留插入段。原 22°、19° 仅用于两只底托的局部作图。由白翼长刃截面中心确定方向，在套块末端、背面转折和尖端设站。内翼保留单侧八齿、纵槽与渐薄截面。黑翼尖端略收在白翼以内，给实体厚度留出净距。
- [placements.py](../../../../scripts/placements.py) 把原有的内天线整组定位变换提取为公共函数。独立内构和合体使用同一套实体。09 座、12 定位键、白翼、额心、眉檐及其他母件均未改形。两片内翼的物体原点随包围尺寸更新，根部插装位置保持不变。
- [guide_plan.py](../../../../scripts/guide_plan.py) 的 M35 中英提示加入了叠放、入孔、正视检查。M34 仍预装外天线，M35 仍只移动 A12–16。安装时按键的方向推入，逆拆时将五件一起向前抽出。

## 测量与验收

坐标采用合体头部局部坐标，已去除整体俯仰。表中 Z 为各翼的最高点。投影检查只取黑翼外段（距中线至少 0.46 BU），与同侧白翼单独比较，不借助红色额心或头盔遮挡。所有间隙为无工艺补偿的数模值，原尺寸 1 BU 约为 20.62924 mm。

| 同侧配对 | 黑翼 Z 改前 → 改后（BU） | 白翼 Z（BU） | 正视露出面积占比 | 两件最小净距（mm） | 外段最小净距（mm） |
| --- | ---: | ---: | ---: | ---: | ---: |
| 机右 F10 / A15 | 3.37148 → 3.99375 | 4.04407 | 56.88% → 0% | 0.01341 | 0.04035 |
| 机左 F11 / A16 | 3.25286 → 3.99381 | 4.04407 | 62.48% → 0% | 0.01341 | 0.04029 |

同视角截图使用正交相机，按来图估计方位 62.33°、仰角 2.76°。两版使用同一视角、裁切与光照，另查反向斜视、世界正前和头部正前。两种正前视角中黑翼外段都完全在白翼投影内。斜前方的黑边保留了前后层距。相机只用于复现观察条件，未由单幅照片换算零件尺寸。

### 装入、抽出与复位

- F07 / M28 左右各推入 0.48 BU，F08 / M29 整组从额前接入，行程 1.25 BU。分别对照独立内构与合体中的 F09 座。F10、F11 对 F09 在两套装配中的最近距离均约 0.000647 BU。两翼底托至 0.153 BU 处的前后差集均小于 3.6 × 10⁻⁸ BU³。
- M35 预装路径检查五个移动件与 35 个当步固定件。另从装好的合体状态出发，保留全部 109 个其余件，沿头部局部 −Y 向前抽出 A12–16 再原路复位。全程 1.50 BU，共 545 对、2,075 个自适应区间，判定余量 10⁻⁶ BU。未检出首碰，逆向还原的坐标残差为 0 BU。
- T16 复查 A12 的位置。装到底时，A12 到 F09 和 F12 的最小距离为 0.000650、0.000641 BU。前移 0.06 BU 后仍与两件相邻。前移 0.15 BU 后，到 F12 的距离增至 0.04346 BU。审核页的 0.62 BU 图为拆装示例，此时距 F09 和 F12 已有 0.16338、0.45485 BU，键已离座。没有把这一位置设为成品展开止点。

### 工程检查

四套工程重开后共查 9,008 对、303 个指定接口，零体积重叠、零表面交叉。114 份母件中只有两份网格指纹变化。[逐件差异](../logic/Delta.csv)与[装配状态](../logic/States.csv)分别记录了改形与留件情况。

[78 步装配](../assembly/Steps.csv)的 51,488 个采样位置均无阻挡。[435 条连续运动路径](../assembly/Travel.csv)覆盖 403,411 个区间。两片内翼在 Frame 各有 3 条移动路径、8 条作为固定邻件的路径，在 Combined 各为 3 条、35 条。M36 额窗前翻、传感器升降、两侧外甲及颊板转动均通过。[颈部俯仰](../assembly/PitchTravel.csv)另验 12,281 个区间，两端卡销与连杆保持在位。

Blender 核对 126 个实例和 114 个共享网格，检查了装拆滑块与反向回放。全册 410 个动作的 6,970 个采样姿态均通过。另从[离线网页](../../../../release/index.html)解码网格并[对照 Blender 三角面](Viewer.json)。四套静置装配和三个展开姿态共查 22,971 对，未检出相交。M35 安装与逆拆入口均已在离线浏览器中复测。工程测试 106 项、资料库测试 26 项均通过。

原尺寸内构 3 件、合体 9 件按组导出试切。另将全部 114 份 STL 分别按原尺寸、紧凑和放大规格复装，三套尺度各查 9,008 对。整机最近间距依次约为 0.01250、0.00937、0.01875 mm。未实物打印，未测材料变形、装卸力、磨损或保持力。

## 复算

先按[工程重建](../../../../README.md#使用-powershell-重建)与[打印复核](../print/README.md#重跑)生成当前扫描、路径、安装与预装数据。旧快照需保留母件库、四份工程、清单、预装数据及对应的 `cache/print_audit`。检查仅从重新打开的三角网格取数。版本冻结后运行以下命令可只读复测。

~~~powershell
$old = 'cache/review_v0311/old'
python -B scripts/logic_delta.py --old $old --new .
python -B scripts/crest_check.py --baseline $old
python -B scripts/logic_review.py
python -B scripts/appearance_review.py --assembled --check
python -B -m unittest discover -s scripts -p 'test_*.py'
python -B references/script/ref.py check
npm run verify --prefix viewer -- v0.3.11
~~~

## English

In the assembled model, check for a single V from the front. The inner blades stay on the carrier while the white fins, red hub, brow and key slide forward together. [Compare the two versions](Review.html) or open [step M35](../../../../release/index.html#install/M35/1). The separated view shows removal in progress. The key has already cleared its seat at the illustrated offset. Physical fit has not been tested.
