# 第一次试装

在仓库根目录用 `python scripts/bundle.py --trials` 打包。解压 `exports/FitSamples.zip` 可取得 10 份 STL，合计 11 件。试一种配合时，按清单只取所需件。若尚无完整试件，请先运行[整套几何检查与导出](Build.md#按母件导出整套试件)。

这组小样只检查部分接口。没有整机的定位件和底座，需要手持相邻件。先在切片器里用毫米检查孔槽和薄壁。全部 STL 来自默认 200 mm 合体比例的同一套母件，未施加工艺补偿。名义间隙很小，直接试打可能卡住或损伤卡扣。先标定材料与尺寸，有明显阻力就停止并复测。

Inventory.csv 里的 quantity 是小样所需数量。C24 左右轮共用一份文件，需要两只。F17 四根球头杆共用一份，文件名是 Frame_17_Front_L.trial.stl，小样只取一根当作左后杆。同一件会先后换装，用过的零件请留好。

Actions.csv 列出使用的动作、反向提示和对位入口。网页中的其他零件提供方位参考。请在 Log.csv 逐轮记录工艺、实测值、装入、保持、活动、退出和损伤，未测的项目留作未测。小样通过也需要复核其他相邻件和整机顺序。

## 依次试装

点动作号对照模型上的蓝点与金环。有锁止结构时可点「看剖面」。转动和拉出时沿用说明书的动作方向。

| 顺序 | 试装 | 对位 | 看哪里 |
| ---: | --- | --- | --- |
| 1 | 直插缸套 | [F03.1](../../release/index.html#align/F03/1/1) | 用 F16 和 F18 试直插和原路抽出。观察孔口和杆身有无蹭痕，先把这两件分开。 |
| 2 | 分叉轮轴 | [C11.1](../../release/index.html#align/C11/1/1) · [C11.2](../../release/index.html#align/C11/2/1) | 用 C23 和两个 C24。对准轴线分别装轮，检查销端回弹。手持轮架，轻转双轮，再沿原轴向逐个退出。 |
| 3 | 分瓣球窝 | [F04.2](../../release/index.html#align/F04/2/1) | 把一根 F17 装入 F15 左后孔。记录杯口能否复位，球头能否保持。暂时保留该组合。 |
| 4 | 底脚铰链和卡销 | [F05.1](../../release/index.html#align/F05/1/1) · [F05.2](../../release/index.html#align/F05/2/1) · [F05.3](../../release/index.html#align/F05/3/1) | F21_Foot 对正 F21 的扁轴，滑入后回转约 29.81° 至内构姿态，再把底脚扣入 F01。检查销是否回弹。 |
| 5 | 后杆缸 | [F05.4](../../release/index.html#align/F05/4/1) | 用上两组的 F17 和 F21 试套合。手持支撑，检查是否能轴向伸缩。按 F05、F04 反向依次退出，收回圆盘和缸套。 |
| 6 | 侧缸换装 | [M16.1](../../release/index.html#align/M16/1/1) · [M16.2](../../release/index.html#align/M16/2/1) · [M16.3](../../release/index.html#align/M16/3/1) | 把同一根 F16 改接 F21。按合体位置接回同一底脚，回转约 47.04°。核对两模式都能沿扁面退出。 |
| 7 | 肩盘换装 | [M22.1](../../release/index.html#align/M22/1/1) | 取回 F01，改接 A07 短端。手持长端检查圆盘是否能转动、轴向保持和原路退出。 |

## 加上周围件复测

- [C12 双轮](../../release/index.html#install/C12/3)和[C13 起落架](../../release/index.html#install/C13/3)需要补底座和支座。
- [M16 底脚](../../release/index.html#install/M16/6)要装上躯干，检验大缸伸缩时底脚能否保持水平并落锁。
- [M23 肩盘](../../release/index.html#install/M23/1)装好长轴后，按[M36](../../release/index.html#play/rotor)复核旋转净空。
- [M08 座舱](../../release/index.html#play/rail)与[C03 机首](../../release/index.html#play/hooks)另取完整试件包中的相关零件，先照步骤核对方向。小样包未包含这两组。

[接口表](Fits.md) · [试验记录](Trial.md) · [机构与拆装](../Mechanisms.md)
