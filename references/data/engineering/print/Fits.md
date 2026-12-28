# 接口对照与试装

点动作号打开三维对位，点「剖切」直接看该接口的动态截面。拖动单段进度或反向播放即可观察退出过程。「看剖面」另有解锁和未解锁时的同位置对照。左列如 M36.1 代表合体第 36 步的第 1 个动作。同一动作可以同时带动两个锁点。表中的两列零件按剖面的蓝、金两色排列。合体 M07、M08 准备时的舱盖复用 C01 的两处轴座。

[小样试装](Samples.md) · [带 STL 文件名的表格](Fits.csv) · [锁止对照](../assembly/Retention.csv) · [机构说明](../../archive/docs/Mechanisms.md) · [实测记录](Trial.md)

下列数据来自默认尺寸下的设计几何。静止净距取装好后这两件全表面的最小值，可能发生在别处。不能将它直接当成孔轴间隙或打印补偿。数值仅用于定位和比较，实物验证均待完成。

- 卡销、球窝和锁舌列出剖面演示使用的单侧名义让位量。它不预测受力、实际变形或回弹能力。
- 扁轴的转角从本模式的静止位算起。机腹小门在独立驾驶舱已开 90°，再转 20° 才到 110°。合体的小门从闭合位算起。
- 机首先抬起双销，再依次滚转。中座两臂向外拉开，给横销让路。先退出进气模块的横销，再取下底板。座舱滑轨列出完整行程。
- 表格 retention_records 从 1 开始数，跳过 Retention.csv 的表头。监视器列出正常升程，红区对照试探超过上限的强拉。其余红区为略过解锁的对照。

## Armor

| 动作 | 机构 | 蓝色件 | 金色件 | 剖面动作 | 静止净距 mm |
| --- | --- | --- | --- | --- | ---: |
| [A01.3](../../../../release/index.html#align/A01/3/1) · [剖切](../../../../release/index.html#slice/A01/3/1) | 扁轴铰链 | Armor_02_B | Armor_02_A | 转动 90.00° | 0.0134 |
| [A01.3](../../../../release/index.html#align/A01/3/2) · [剖切](../../../../release/index.html#slice/A01/3/2) | 扁轴铰链 | Armor_02_B | Armor_02_A_R | 转动 90.00° | 0.0134 |
| [A02.2](../../../../release/index.html#align/A02/2/1) · [剖切](../../../../release/index.html#slice/A02/2/1) | 扁轴铰链 | Armor_01_D | Armor_01_Frame | 转动 90.00° | 0.0131 |
| [A03.4](../../../../release/index.html#align/A03/4/1) · [剖切](../../../../release/index.html#slice/A03/4/1) | 扁轴铰链 | Armor_18 | Armor_26 | 转动 90.00° | 0.0289 |
| [A04.2](../../../../release/index.html#align/A04/2/1) · [剖切](../../../../release/index.html#slice/A04/2/1) | 分叉卡销 | Armor_17 | Armor_26 | 让位 0.197 mm | 0.0336 |
| [A06.1](../../../../release/index.html#align/A06/1/1) · [剖切](../../../../release/index.html#slice/A06/1/1) | 分叉卡销 | Armor_01_Arm_L | Armor_01_L | 让位 0.171 mm | 0.0175 |
| [A06.2](../../../../release/index.html#align/A06/2/1) · [剖切](../../../../release/index.html#slice/A06/2/1) | 扁轴铰链 | Armor_01_Arm_L | Armor_01_Frame | 转动 68.00° | 0.0307 |
| [A06.6](../../../../release/index.html#align/A06/6/1) · [剖切](../../../../release/index.html#slice/A06/6/1) | 分叉卡销 | Armor_01_Arm_R | Armor_01_R | 让位 0.171 mm | 0.0175 |
| [A06.7](../../../../release/index.html#align/A06/7/1) · [剖切](../../../../release/index.html#slice/A06/7/1) | 扁轴铰链 | Armor_01_Arm_R | Armor_01_Frame | 转动 68.00° | 0.0307 |
| [A10.1](../../../../release/index.html#align/A10/1/1) · [剖切](../../../../release/index.html#slice/A10/1/1) | 扁轴铰链 | Armor_11_Ram | Armor_11 | 转动 152.00° | 0.0299 |
| [A10.3](../../../../release/index.html#align/A10/3/1) · [剖切](../../../../release/index.html#slice/A10/3/1) | 分叉卡销 | Armor_11 | Armor_05 | 让位 0.162 mm | 0.0132 |
| [A12.3](../../../../release/index.html#align/A12/3/1) · [剖切](../../../../release/index.html#slice/A12/3/1) | 分叉卡销 | Armor_08_L | Armor_25 | 让位 0.179 mm | 0.0317 |
| [A12.4](../../../../release/index.html#align/A12/4/1) · [剖切](../../../../release/index.html#slice/A12/4/1) | 分叉卡销 | Armor_08_R | Armor_24 | 让位 0.179 mm | 0.0317 |
| [A13.1](../../../../release/index.html#align/A13/1/1) · [剖切](../../../../release/index.html#slice/A13/1/1) | 分叉卡销 | Armor_34 | Armor_28 | 让位 0.104 mm | 0.0128 |
| [A14.1](../../../../release/index.html#align/A14/1/1) · [剖切](../../../../release/index.html#slice/A14/1/1) | 分叉卡销 | Armor_07_L | Armor_11 | 让位 0.224 mm | 0.0196 |
| [A14.2](../../../../release/index.html#align/A14/2/1) · [剖切](../../../../release/index.html#slice/A14/2/1) | 分叉卡销 | Armor_07_R | Armor_11 | 让位 0.224 mm | 0.0196 |
| [A15.1](../../../../release/index.html#align/A15/1/1) · [剖切](../../../../release/index.html#slice/A15/1/1) | 分叉卡销 | Armor_33 | Armor_30 | 让位 0.151 mm | 0.0128 |
| [A15.2](../../../../release/index.html#align/A15/2/1) · [剖切](../../../../release/index.html#slice/A15/2/1) | 分叉卡销 | Armor_32 | Armor_29 | 让位 0.151 mm | 0.0126 |
| [A16.3](../../../../release/index.html#align/A16/3/1) · [剖切](../../../../release/index.html#slice/A16/3/1) | 分叉卡销 | Armor_07_R | Armor_32 | 让位 0.188 mm | 0.0134 |
| [A16.4](../../../../release/index.html#align/A16/4/1) · [剖切](../../../../release/index.html#slice/A16/4/1) | 分叉卡销 | Armor_07_L | Armor_33 | 让位 0.188 mm | 0.0134 |
| [A16.5](../../../../release/index.html#align/A16/5/1) · [剖切](../../../../release/index.html#slice/A16/5/1) | 分叉卡销 | Armor_31 | Armor_32 | 让位 0.154 mm | 0.0133 |
| [A16.5](../../../../release/index.html#align/A16/5/2) · [剖切](../../../../release/index.html#slice/A16/5/2) | 分叉卡销 | Armor_31 | Armor_33 | 让位 0.154 mm | 0.0134 |
| [A17.1](../../../../release/index.html#align/A17/1/1) · [剖切](../../../../release/index.html#slice/A17/1/1) | 分叉卡销 | Armor_11_Ram | Armor_01_Frame | 让位 0.171 mm | 0.0131 |

## Frame

| 动作 | 机构 | 蓝色件 | 金色件 | 剖面动作 | 静止净距 mm |
| --- | --- | --- | --- | --- | ---: |
| [F03.2](../../../../release/index.html#align/F03/2/1) · [剖切](../../../../release/index.html#slice/F03/2/1) | 分叉卡销 | Frame_16_L | Frame_03_Neck | 让位 0.194 mm | 0.0319 |
| [F03.4](../../../../release/index.html#align/F03/4/1) · [剖切](../../../../release/index.html#slice/F03/4/1) | 分叉卡销 | Frame_16_R | Frame_03_Neck | 让位 0.194 mm | 0.0319 |
| [F04.1](../../../../release/index.html#align/F04/1/1) · [剖切](../../../../release/index.html#slice/F04/1/1) | 分瓣球窝 | Frame_15 | Frame_17_Front_L | 让位 0.183 mm | 0.0266 |
| [F04.2](../../../../release/index.html#align/F04/2/1) · [剖切](../../../../release/index.html#slice/F04/2/1) | 分瓣球窝 | Frame_15 | Frame_17_Rear_L | 让位 0.183 mm | 0.0264 |
| [F04.3](../../../../release/index.html#align/F04/3/1) · [剖切](../../../../release/index.html#slice/F04/3/1) | 分瓣球窝 | Frame_15 | Frame_17_Front_R | 让位 0.183 mm | 0.0266 |
| [F04.4](../../../../release/index.html#align/F04/4/1) · [剖切](../../../../release/index.html#slice/F04/4/1) | 分瓣球窝 | Frame_15 | Frame_17_Rear_R | 让位 0.183 mm | 0.0264 |
| [F05.1](../../../../release/index.html#align/F05/1/1) · [剖切](../../../../release/index.html#slice/F05/1/1) | 扁轴铰链 | Frame_21_Foot_L | Frame_21_L | 转动 29.81° | 0.0317 |
| [F05.3](../../../../release/index.html#align/F05/3/1) · [剖切](../../../../release/index.html#slice/F05/3/1) | 分叉卡销 | Frame_21_Foot_L | Frame_01_L | 让位 0.158 mm | 0.0133 |
| [F05.5](../../../../release/index.html#align/F05/5/1) · [剖切](../../../../release/index.html#slice/F05/5/1) | 扁轴铰链 | Frame_21_Foot_R | Frame_21_R | 转动 29.81° | 0.0317 |
| [F05.7](../../../../release/index.html#align/F05/7/1) · [剖切](../../../../release/index.html#slice/F05/7/1) | 分叉卡销 | Frame_21_Foot_R | Frame_01_R | 让位 0.158 mm | 0.0133 |
| [F06.3](../../../../release/index.html#align/F06/3/1) · [剖切](../../../../release/index.html#slice/F06/3/1) | 分瓣球窝 | Frame_15 | Frame_03_Neck | 让位 0.278 mm | 0.0233 |
| [F11.2](../../../../release/index.html#align/F11/2/2) · [剖切](../../../../release/index.html#slice/F11/2/2) | 顶置监视器限位 | Frame_13 | Frame_08 | 提升 12.38 mm | 0.0134 |
| [F12.1](../../../../release/index.html#align/F12/1/1) · [剖切](../../../../release/index.html#slice/F12/1/1) | 分叉卡销 | Frame_15 | Frame_07 | 让位 0.156 mm | 0.0133 |
| [F12.1](../../../../release/index.html#align/F12/1/2) · [剖切](../../../../release/index.html#slice/F12/1/2) | 分叉卡销 | Frame_15 | Frame_08 | 让位 0.156 mm | 0.0134 |

## Cockpit

| 动作 | 机构 | 蓝色件 | 金色件 | 剖面动作 | 静止净距 mm |
| --- | --- | --- | --- | --- | ---: |
| [C01.1](../../../../release/index.html#align/C01/1/1) · [剖切](../../../../release/index.html#slice/C01/1/1) | 扁轴铰链 | Cockpit_02_E | Cockpit_02_C | 转动 90.00° | 0.0133 |
| [C01.1](../../../../release/index.html#align/C01/1/2) · [剖切](../../../../release/index.html#slice/C01/1/2) | 扁轴铰链 | Cockpit_02_E | Cockpit_02_D | 转动 90.00° | 0.0131 |
| [C03.5](../../../../release/index.html#align/C03/5/1) · [剖切](../../../../release/index.html#slice/C03/5/1) | 机首挂钩 | Cockpit_02_C | Cockpit_22_R | 提销 2.39 mm，分两次各转 5.43° | 0.0134 |
| [C03.6](../../../../release/index.html#align/C03/6/1) · [剖切](../../../../release/index.html#slice/C03/6/1) | 机首挂钩 | Cockpit_02_D | Cockpit_22_L | 提销 2.39 mm，分两次各转 5.43° | 0.0134 |
| [C03.7](../../../../release/index.html#align/C03/7/1) · [剖切](../../../../release/index.html#slice/C03/7/1) | 分叉卡销 | Cockpit_02_C | Cockpit_22_R | 让位 0.117 mm | 0.0134 |
| [C03.7](../../../../release/index.html#align/C03/7/2) · [剖切](../../../../release/index.html#slice/C03/7/2) | 分叉卡销 | Cockpit_02_D | Cockpit_22_L | 让位 0.117 mm | 0.0134 |
| [C03.8](../../../../release/index.html#align/C03/8/1) · [剖切](../../../../release/index.html#slice/C03/8/1) | 分叉卡销 | Cockpit_02_E | Cockpit_18 | 让位 0.175 mm | 0.0132 |
| [C06.1](../../../../release/index.html#align/C06/1/1) · [剖切](../../../../release/index.html#slice/C06/1/1) | 扁轴铰链 | Cockpit_17_Door_L | Cockpit_17 | 转动 20.00° | 0.0137 |
| [C06.3](../../../../release/index.html#align/C06/3/1) · [剖切](../../../../release/index.html#slice/C06/3/1) | 扁轴铰链 | Cockpit_17_Door_R | Cockpit_17 | 转动 20.00° | 0.0138 |
| [C07.4](../../../../release/index.html#align/C07/4/1) · [剖切](../../../../release/index.html#slice/C07/4/1) | 分叉卡销 | Cockpit_06 | Cockpit_21 | 让位 0.153 mm | 0.0133 |
| [C08.4](../../../../release/index.html#align/C08/4/1) · [剖切](../../../../release/index.html#slice/C08/4/1) | 分叉卡销 | Cockpit_05 | Cockpit_20 | 让位 0.153 mm | 0.0133 |
| [C09.1](../../../../release/index.html#align/C09/1/1) · [剖切](../../../../release/index.html#slice/C09/1/1) | 分叉卡销 | Cockpit_16 | Cockpit_08 | 让位 0.215 mm | 0.0126 |
| [C09.1](../../../../release/index.html#align/C09/1/2) · [剖切](../../../../release/index.html#slice/C09/1/2) | 底板横销 | Cockpit_16 | Cockpit_17 | 横销外移 5.69 mm | 0.0319 |
| [C09.2](../../../../release/index.html#align/C09/2/1) · [剖切](../../../../release/index.html#slice/C09/2/1) | 分叉卡销 | Cockpit_15 | Cockpit_07 | 让位 0.215 mm | 0.0125 |
| [C09.2](../../../../release/index.html#align/C09/2/2) · [剖切](../../../../release/index.html#slice/C09/2/2) | 底板横销 | Cockpit_15 | Cockpit_17 | 横销外移 5.69 mm | 0.0319 |
| [C11.1](../../../../release/index.html#align/C11/1/1) · [剖切](../../../../release/index.html#slice/C11/1/1) | 分叉卡销 | Cockpit_23 | Cockpit_24_L | 让位 0.162 mm | 0.0134 |
| [C11.2](../../../../release/index.html#align/C11/2/1) · [剖切](../../../../release/index.html#slice/C11/2/1) | 分叉卡销 | Cockpit_23 | Cockpit_24_R | 让位 0.162 mm | 0.0134 |
| [C13.5](../../../../release/index.html#align/C13/5/1) · [剖切](../../../../release/index.html#slice/C13/5/1) | 靠背方舌 | Cockpit_02_H | Cockpit_02_A | 转动 29.00° | 0.0134 |

## Combined

| 动作 | 机构 | 蓝色件 | 金色件 | 剖面动作 | 静止净距 mm |
| --- | --- | --- | --- | --- | ---: |
| [M02.1](../../../../release/index.html#align/M02/1/1) · [剖切](../../../../release/index.html#slice/M02/1/1) | 扁轴铰链 | Armor_11_Ram | Armor_11 | 转动 113.12° | 0.0299 |
| [M02.3](../../../../release/index.html#align/M02/3/1) · [剖切](../../../../release/index.html#slice/M02/3/1) | 分叉卡销 | Armor_11 | Armor_05 | 让位 0.162 mm | 0.0132 |
| [M03.8](../../../../release/index.html#align/M03/8/1) · [剖切](../../../../release/index.html#slice/M03/8/1) | 中座横销 | Frame_03_C | Armor_11_Ram | 单臂外移 4.95 mm | 0.0134 |
| [M03.11](../../../../release/index.html#align/M03/11/1) · [剖切](../../../../release/index.html#slice/M03/11/1) | 中座横销 | Frame_03_B | Armor_11_Ram | 单臂外移 4.95 mm | 0.0134 |
| [M04.3](../../../../release/index.html#align/M04/3/1) · [剖切](../../../../release/index.html#slice/M04/3/1) | 分叉卡销 | Armor_08_L | Armor_25 | 让位 0.179 mm | 0.0298 |
| [M04.4](../../../../release/index.html#align/M04/4/1) · [剖切](../../../../release/index.html#slice/M04/4/1) | 分叉卡销 | Armor_08_R | Armor_24 | 让位 0.179 mm | 0.0298 |
| [M06.1](../../../../release/index.html#align/M06/1/1) · [剖切](../../../../release/index.html#slice/M06/1/1) | 分叉卡销 | Cockpit_01 | Armor_05 | 让位 0.162 mm | 0.0132 |
| [M07.4](../../../../release/index.html#align/M07/4/1) · [剖切](../../../../release/index.html#slice/M07/4/1) | 靠背方舌 | Cockpit_02_H | Cockpit_02_A | 转动 29.00° | 0.0134 |
| [M08.9](../../../../release/index.html#align/M08/9/1) · [剖切](../../../../release/index.html#slice/M08/9/1) | 滑轨锁舌与端挡 | Cockpit_02_A | Cockpit_02_D | 让位 0.480 mm，行程 12.38 mm | 0.0155 |
| [M08.9](../../../../release/index.html#align/M08/9/2) · [剖切](../../../../release/index.html#slice/M08/9/2) | 滑轨锁舌与端挡 | Cockpit_02_A | Cockpit_02_C | 让位 0.480 mm，行程 12.38 mm | 0.0155 |
| [M13.3](../../../../release/index.html#align/M13/3/1) · [剖切](../../../../release/index.html#slice/M13/3/1) | 分叉卡销 | Armor_34 | Armor_28 | 让位 0.104 mm | 0.0128 |
| [M13.4](../../../../release/index.html#align/M13/4/1) · [剖切](../../../../release/index.html#slice/M13/4/1) | 扁轴铰链 | Cockpit_17_Door_L | Cockpit_17 | 转动 110.00° | 0.0137 |
| [M13.6](../../../../release/index.html#align/M13/6/1) · [剖切](../../../../release/index.html#slice/M13/6/1) | 扁轴铰链 | Cockpit_17_Door_R | Cockpit_17 | 转动 110.00° | 0.0137 |
| [M13.8](../../../../release/index.html#align/M13/8/1) · [剖切](../../../../release/index.html#slice/M13/8/1) | 扁轴铰链 | Cockpit_17 | Armor_28 | 转动 90.00° | 0.0152 |
| [M13.9](../../../../release/index.html#align/M13/9/1) · [剖切](../../../../release/index.html#slice/M13/9/1) | 扁轴铰链 | Cockpit_04 | Armor_28 | 转动 90.00° | 0.0328 |
| [M13.10](../../../../release/index.html#align/M13/10/1) · [剖切](../../../../release/index.html#slice/M13/10/1) | 扁轴铰链 | Cockpit_03 | Armor_28 | 转动 90.00° | 0.0330 |
| [M16.2](../../../../release/index.html#align/M16/2/1) · [剖切](../../../../release/index.html#slice/M16/2/1) | 扁轴铰链 | Frame_21_Foot_L | Frame_21_L | 转动 47.04° | 0.0317 |
| [M16.6](../../../../release/index.html#align/M16/6/1) · [剖切](../../../../release/index.html#slice/M16/6/1) | 分叉卡销 | Frame_21_Foot_L | Cockpit_01 | 让位 0.158 mm | 0.0319 |
| [M16.8](../../../../release/index.html#align/M16/8/1) · [剖切](../../../../release/index.html#slice/M16/8/1) | 扁轴铰链 | Frame_21_Foot_R | Frame_21_R | 转动 47.04° | 0.0317 |
| [M16.12](../../../../release/index.html#align/M16/12/1) · [剖切](../../../../release/index.html#slice/M16/12/1) | 分叉卡销 | Frame_21_Foot_R | Cockpit_01 | 让位 0.158 mm | 0.0319 |
| [M17.1](../../../../release/index.html#align/M17/1/1) · [剖切](../../../../release/index.html#slice/M17/1/1) | 分瓣球窝 | Frame_15 | Frame_17_Front_L | 让位 0.183 mm | 0.0268 |
| [M17.2](../../../../release/index.html#align/M17/2/1) · [剖切](../../../../release/index.html#slice/M17/2/1) | 分瓣球窝 | Frame_15 | Frame_17_Rear_L | 让位 0.183 mm | 0.0263 |
| [M17.3](../../../../release/index.html#align/M17/3/1) · [剖切](../../../../release/index.html#slice/M17/3/1) | 分瓣球窝 | Frame_15 | Frame_17_Front_R | 让位 0.183 mm | 0.0268 |
| [M17.4](../../../../release/index.html#align/M17/4/1) · [剖切](../../../../release/index.html#slice/M17/4/1) | 分瓣球窝 | Frame_15 | Frame_17_Rear_R | 让位 0.183 mm | 0.0263 |
| [M18.1](../../../../release/index.html#align/M18/1/1) · [剖切](../../../../release/index.html#slice/M18/1/1) | 分瓣球窝 | Frame_15 | Frame_03_Neck | 让位 0.278 mm | 0.0233 |
| [M20.1](../../../../release/index.html#align/M20/1/1) · [剖切](../../../../release/index.html#slice/M20/1/1) | 分叉卡销 | Armor_33 | Armor_30 | 让位 0.151 mm | 0.0128 |
| [M20.2](../../../../release/index.html#align/M20/2/1) · [剖切](../../../../release/index.html#slice/M20/2/1) | 分叉卡销 | Armor_32 | Armor_29 | 让位 0.151 mm | 0.0126 |
| [M21.2](../../../../release/index.html#align/M21/2/1) · [剖切](../../../../release/index.html#slice/M21/2/1) | 分叉卡销 | Cockpit_07 | Armor_32 | 让位 0.188 mm | 0.0134 |
| [M21.3](../../../../release/index.html#align/M21/3/1) · [剖切](../../../../release/index.html#slice/M21/3/1) | 分叉卡销 | Cockpit_08 | Armor_33 | 让位 0.188 mm | 0.0134 |
| [M22.1](../../../../release/index.html#align/M22/1/1) · [剖切](../../../../release/index.html#slice/M22/1/1) | 分叉卡销 | Armor_07_L | Frame_01_L | 让位 0.188 mm | 0.0132 |
| [M22.2](../../../../release/index.html#align/M22/2/1) · [剖切](../../../../release/index.html#slice/M22/2/1) | 分叉卡销 | Armor_07_R | Frame_01_R | 让位 0.188 mm | 0.0132 |
| [M23.1](../../../../release/index.html#align/M23/1/1) · [剖切](../../../../release/index.html#slice/M23/1/1) | 分叉卡销 | Armor_07_L | Cockpit_08 | 让位 0.224 mm | 0.0134 |
| [M23.2](../../../../release/index.html#align/M23/2/1) · [剖切](../../../../release/index.html#slice/M23/2/1) | 分叉卡销 | Armor_07_R | Cockpit_07 | 让位 0.224 mm | 0.0134 |
| [M24.3](../../../../release/index.html#align/M24/3/1) · [剖切](../../../../release/index.html#slice/M24/3/1) | 扁轴铰链 | Armor_02_B | Armor_02_A | 转动 90.00° | 0.0134 |
| [M24.3](../../../../release/index.html#align/M24/3/2) · [剖切](../../../../release/index.html#slice/M24/3/2) | 扁轴铰链 | Armor_02_B | Armor_02_A_R | 转动 90.00° | 0.0134 |
| [M24.8](../../../../release/index.html#align/M24/8/1) · [剖切](../../../../release/index.html#slice/M24/8/1) | 顶置监视器限位 | Frame_13 | Armor_02_A | 提升 12.38 mm | 0.0309 |
| [M25.4](../../../../release/index.html#align/M25/4/1) · [剖切](../../../../release/index.html#slice/M25/4/1) | 分叉卡销 | Armor_01_Arm_L | Armor_01_L | 让位 0.171 mm | 0.0175 |
| [M25.5](../../../../release/index.html#align/M25/5/1) · [剖切](../../../../release/index.html#slice/M25/5/1) | 分叉卡销 | Armor_01_Arm_R | Armor_01_R | 让位 0.171 mm | 0.0175 |
| [M25.6](../../../../release/index.html#align/M25/6/1) · [剖切](../../../../release/index.html#slice/M25/6/1) | 扁轴铰链 | Armor_01_D | Armor_01_Frame | 转动 90.00° | 0.0131 |
| [M25.8](../../../../release/index.html#align/M25/8/1) · [剖切](../../../../release/index.html#slice/M25/8/1) | 扁轴铰链 | Armor_01_Arm_L | Armor_01_Frame | 转动 68.00° | 0.0307 |
| [M25.10](../../../../release/index.html#align/M25/10/1) · [剖切](../../../../release/index.html#slice/M25/10/1) | 扁轴铰链 | Armor_01_Arm_R | Armor_01_Frame | 转动 68.00° | 0.0307 |
| [M25.13](../../../../release/index.html#align/M25/13/1) · [剖切](../../../../release/index.html#slice/M25/13/1) | 扁轴铰链 | Armor_18 | Armor_26 | 转动 90.00° | 0.0289 |
| [M27.2](../../../../release/index.html#align/M27/2/1) · [剖切](../../../../release/index.html#slice/M27/2/1) | 分叉卡销 | Armor_17 | Armor_26 | 让位 0.197 mm | 0.0336 |
| [M36.1](../../../../release/index.html#align/M36/1/1) · [剖切](../../../../release/index.html#slice/M36/1/1) | 分叉卡销 | Frame_15 | Frame_07 | 让位 0.156 mm | 0.0133 |
| [M36.1](../../../../release/index.html#align/M36/1/2) · [剖切](../../../../release/index.html#slice/M36/1/2) | 分叉卡销 | Frame_15 | Frame_08 | 让位 0.156 mm | 0.0134 |
