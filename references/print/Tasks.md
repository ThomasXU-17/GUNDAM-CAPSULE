# 打印任务索引 · 110 个零件

点**零件编号**查找已有 Issue，点**步骤**查看装配方向。先与原作者分工，无人认领再[新建任务](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues/new?template=print-part.md)。接口任务的标题写全两侧 ID。进度记在 Issue，试验结果按[模板](Trial.md)留档。

每格按 **独立 / 合体** 排列。数字来自[逐件审计](Parts.csv)，依次为开放边条数、未计入实体运算的岛数和涉及的体积干涉对数。横线表示该模式未装入，备件仍列几何数据。零值不代表实物验证通过。步骤是首次引入该件的位置，后续接口见[按步骤查干涉](../assembly/PairsByStep.csv)。

[打印构建](Build.md) · [装配说明](../Assembly.md) · [贡献指南](../../CONTRIBUTING.md)

此表由 `python scripts/print_tasks.py` 根据仓库内的审计与步骤表生成。请勿手改认领状态。

## Armor · 42 件

| 编号与 Issue | 步骤 | 开放边 | 排除岛 | 干涉对 | 登记接口 |
| --- | --- | ---: | ---: | ---: | --- |
| [`Armor_01_C`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_01_C%22) | [A02](../assembly/Armor.md#A02) / [M31](../assembly/Combined.md#M31) | 1048 / 1048 | 48 / 48 | 4 / 4 | — |
| [`Armor_01_D`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_01_D%22) | [A02](../assembly/Armor.md#A02) / [M25](../assembly/Combined.md#M25) | 856 / 856 | 46 / 46 | 4 / 7 | — |
| [`Armor_01_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_01_L%22) | [A06](../assembly/Armor.md#A06) / [M32](../assembly/Combined.md#M32) | 0 / 0 | 2 / 3 | 5 / 6 | — |
| [`Armor_01_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_01_R%22) | [A06](../assembly/Armor.md#A06) / [M32](../assembly/Combined.md#M32) | 0 / 0 | 3 / 3 | 5 / 6 | — |
| [`Armor_02_A`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_02_A%22) | [A01](../assembly/Armor.md#A01) / [M24](../assembly/Combined.md#M24) | 0 / 0 | 0 / 0 | 7 / 8 | — |
| [`Armor_02_B`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_02_B%22) | [A01](../assembly/Armor.md#A01) / [M24](../assembly/Combined.md#M24) | 2528 / 2528 | 116 / 116 | 4 / 5 | — |
| [`Armor_02_C`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_02_C%22) | [A01](../assembly/Armor.md#A01) / [M24](../assembly/Combined.md#M24) | 428 / 428 | 23 / 23 | 4 / 5 | — |
| [`Armor_03`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_03%22) | [A07](../assembly/Armor.md#A07) / [M33](../assembly/Combined.md#M33) | 0 / 0 | 1 / 1 | 4 / 3 | — |
| [`Armor_04`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_04%22) | [A07](../assembly/Armor.md#A07) / [M33](../assembly/Combined.md#M33) | 0 / 0 | 1 / 1 | 4 / 3 | — |
| [`Armor_05`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_05%22) | [A10](../assembly/Armor.md#A10) / [M02](../assembly/Combined.md#M02) | 0 / 0 | 0 / 0 | 4 / 2 | — |
| [`Armor_06_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_06_L%22) | [A04](../assembly/Armor.md#A04) / [M27](../assembly/Combined.md#M27) | 0 / 0 | 0 / 0 | 1 / 1 | — |
| [`Armor_06_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_06_R%22) | [A04](../assembly/Armor.md#A04) / [M27](../assembly/Combined.md#M27) | 0 / 0 | 0 / 0 | 1 / 1 | — |
| [`Armor_07_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_07_L%22) | [A14](../assembly/Armor.md#A14) / [M22](../assembly/Combined.md#M22) | 0 / 0 | 1 / 1 | 2 / 2 | shoulder |
| [`Armor_07_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_07_R%22) | [A14](../assembly/Armor.md#A14) / [M22](../assembly/Combined.md#M22) | 0 / 0 | 1 / 1 | 2 / 2 | shoulder |
| [`Armor_08_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_08_L%22) | [A12](../assembly/Armor.md#A12) / [M04](../assembly/Combined.md#M04) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Armor_08_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_08_R%22) | [A12](../assembly/Armor.md#A12) / [M04](../assembly/Combined.md#M04) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Armor_09`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_09%22) | [A05](../assembly/Armor.md#A05) / [M30](../assembly/Combined.md#M30) | 0 / 0 | 0 / 0 | 2 / 1 | — |
| [`Armor_10`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_10%22) | [A05](../assembly/Armor.md#A05) / [M30](../assembly/Combined.md#M30) | 0 / 0 | 0 / 0 | 2 / 1 | — |
| [`Armor_11`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_11%22) | [A10](../assembly/Armor.md#A10) / [M02](../assembly/Combined.md#M02) | 0 / 0 | 0 / 0 | 9 / 8 | — |
| [`Armor_12`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_12%22) | [A09](../assembly/Armor.md#A09) / [M34](../assembly/Combined.md#M34) | 0 / 0 | 0 / 0 | 5 / 7 | — |
| [`Armor_13`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_13%22) | [A09](../assembly/Armor.md#A09) / [M34](../assembly/Combined.md#M34) | 0 / 0 | 2 / 2 | 8 / 10 | — |
| [`Armor_14`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_14%22) | [A08](../assembly/Armor.md#A08) / [M34](../assembly/Combined.md#M34) | 1264 / 1264 | 58 / 58 | 4 / 7 | — |
| [`Armor_15`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_15%22) | [A08](../assembly/Armor.md#A08) / [M34](../assembly/Combined.md#M34) | 0 / 0 | 0 / 0 | 3 / 5 | — |
| [`Armor_16`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_16%22) | [A08](../assembly/Armor.md#A08) / [M34](../assembly/Combined.md#M34) | 0 / 0 | 0 / 0 | 3 / 5 | — |
| [`Armor_17`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_17%22) | [A04](../assembly/Armor.md#A04) / [M27](../assembly/Combined.md#M27) | 0 / 0 | 0 / 0 | 5 / 7 | — |
| [`Armor_18`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_18%22) | [A03](../assembly/Armor.md#A03) / [M25](../assembly/Combined.md#M25) | 0 / 0 | 1 / 1 | 1 / 2 | — |
| [`Armor_19`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_19%22) | [A03](../assembly/Armor.md#A03) / [M26](../assembly/Combined.md#M26) | 0 / 0 | 0 / 0 | 2 / 4 | — |
| [`Armor_20`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_20%22) | [A03](../assembly/Armor.md#A03) / [M26](../assembly/Combined.md#M26) | 0 / 0 | 0 / 0 | 2 / 4 | — |
| [`Armor_21`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_21%22) | [A03](../assembly/Armor.md#A03) / [M26](../assembly/Combined.md#M26) | 0 / 0 | 0 / 0 | 3 / 4 | — |
| [`Armor_22`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_22%22) | [A05](../assembly/Armor.md#A05) / — | 0 / — | 0 / — | 10 / — | — |
| [`Armor_23`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_23%22) | [A11](../assembly/Armor.md#A11) / [M12](../assembly/Combined.md#M12) | 160 / 160 | 17 / 17 | 5 / 9 | — |
| [`Armor_24`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_24%22) | [A12](../assembly/Armor.md#A12) / [M04](../assembly/Combined.md#M04) | 0 / 0 | 0 / 0 | 4 / 5 | — |
| [`Armor_25`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_25%22) | [A12](../assembly/Armor.md#A12) / [M04](../assembly/Combined.md#M04) | 0 / 0 | 0 / 0 | 4 / 5 | — |
| [`Armor_26`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_26%22) | [A01](../assembly/Armor.md#A01) / [M24](../assembly/Combined.md#M24) | 0 / 0 | 0 / 0 | 6 / 8 | — |
| [`Armor_27`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_27%22) | [A15](../assembly/Armor.md#A15) / [M20](../assembly/Combined.md#M20) | 0 / 0 | 0 / 0 | 2 / 2 | — |
| [`Armor_28`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_28%22) | [A13](../assembly/Armor.md#A13) / [M13](../assembly/Combined.md#M13) | 0 / 0 | 0 / 0 | 2 / 9 | — |
| [`Armor_29`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_29%22) | [A15](../assembly/Armor.md#A15) / [M20](../assembly/Combined.md#M20) | 924 / 924 | 45 / 45 | 3 / 2 | — |
| [`Armor_30`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_30%22) | [A15](../assembly/Armor.md#A15) / [M20](../assembly/Combined.md#M20) | 924 / 924 | 45 / 45 | 3 / 2 | — |
| [`Armor_31`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_31%22) | [A16](../assembly/Armor.md#A16) / [M20](../assembly/Combined.md#M20) | 0 / 0 | 1 / 1 | 2 / 2 | — |
| [`Armor_32`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_32%22) | [A15](../assembly/Armor.md#A15) / [M20](../assembly/Combined.md#M20) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Armor_33`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_33%22) | [A15](../assembly/Armor.md#A15) / [M20](../assembly/Combined.md#M20) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Armor_34`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Armor_34%22) | [A13](../assembly/Armor.md#A13) / [M13](../assembly/Combined.md#M13) | 0 / 0 | 2 / 0 | 1 / 1 | — |

## Frame · 30 件

| 编号与 Issue | 步骤 | 开放边 | 排除岛 | 干涉对 | 登记接口 |
| --- | --- | ---: | ---: | ---: | --- |
| [`Frame_01_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_01_L%22) | [F05](../assembly/Frame.md#F05) / [M22](../assembly/Combined.md#M22) | 0 / 0 | 0 / 0 | 1 / 1 | shoulder |
| [`Frame_01_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_01_R%22) | [F05](../assembly/Frame.md#F05) / [M22](../assembly/Combined.md#M22) | 0 / 0 | 0 / 0 | 1 / 1 | shoulder |
| [`Frame_02`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_02%22) | [F11](../assembly/Frame.md#F11) / — | 0 / — | 0 / — | 5 / — | — |
| [`Frame_03_A`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_03_A%22) | [F01](../assembly/Frame.md#F01) / [M01](../assembly/Combined.md#M01) | 0 / 0 | 0 / 0 | 6 / 12 | — |
| [`Frame_03_B`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_03_B%22) | [F01](../assembly/Frame.md#F01) / [M01](../assembly/Combined.md#M01) | 0 / 0 | 1 / 0 | 3 / 6 | — |
| [`Frame_03_C`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_03_C%22) | [F01](../assembly/Frame.md#F01) / [M01](../assembly/Combined.md#M01) | 0 / 0 | 0 / 0 | 3 / 6 | — |
| [`Frame_04`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_04%22) | [F10](../assembly/Frame.md#F10) / [M31](../assembly/Combined.md#M31) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Frame_05`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_05%22) | [F10](../assembly/Frame.md#F10) / [M31](../assembly/Combined.md#M31) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Frame_06`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_06%22) | [F02](../assembly/Frame.md#F02) / [M12](../assembly/Combined.md#M12) | 0 / 0 | 0 / 0 | 1 / 2 | — |
| [`Frame_07`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_07%22) | [F08](../assembly/Frame.md#F08) / [M29](../assembly/Combined.md#M29) | 0 / 0 | 1 / 1 | 6 / 9 | — |
| [`Frame_08`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_08%22) | [F08](../assembly/Frame.md#F08) / [M29](../assembly/Combined.md#M29) | 0 / 0 | 1 / 1 | 6 / 9 | — |
| [`Frame_09`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_09%22) | [F07](../assembly/Frame.md#F07) / [M28](../assembly/Combined.md#M28) | 0 / 0 | 1 / 1 | 3 / 8 | — |
| [`Frame_10`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_10%22) | [F07](../assembly/Frame.md#F07) / [M28](../assembly/Combined.md#M28) | 0 / 0 | 0 / 0 | 1 / 5 | — |
| [`Frame_11`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_11%22) | [F07](../assembly/Frame.md#F07) / [M28](../assembly/Combined.md#M28) | 0 / 0 | 0 / 0 | 1 / 5 | — |
| [`Frame_12`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_12%22) | [F09](../assembly/Frame.md#F09) / [M29](../assembly/Combined.md#M29) | 0 / 0 | 0 / 0 | 4 / 5 | — |
| [`Frame_13`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_13%22) | [F08](../assembly/Frame.md#F08) / [M24](../assembly/Combined.md#M24) | 0 / 0 | 1 / 0 | 3 / 5 | — |
| [`Frame_14`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_14%22) | [F08](../assembly/Frame.md#F08) / [M26](../assembly/Combined.md#M26) | 0 / 0 | 13 / 14 | 4 / 9 | — |
| [`Frame_15`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_15%22) | [F04](../assembly/Frame.md#F04) / [M17](../assembly/Combined.md#M17) | 0 / 0 | 0 / 0 | 8 / 10 | — |
| [`Frame_16_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_16_L%22) | [F03](../assembly/Frame.md#F03) / [M16](../assembly/Combined.md#M16) | 0 / 0 | 0 / 0 | 2 / 4 | — |
| [`Frame_16_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_16_R%22) | [F03](../assembly/Frame.md#F03) / [M16](../assembly/Combined.md#M16) | 0 / 0 | 0 / 0 | 2 / 4 | — |
| [`Frame_17_Front_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_17_Front_L%22) | [F04](../assembly/Frame.md#F04) / [M17](../assembly/Combined.md#M17) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Frame_17_Front_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_17_Front_R%22) | [F04](../assembly/Frame.md#F04) / [M17](../assembly/Combined.md#M17) | 0 / 0 | 0 / 0 | 2 / 3 | — |
| [`Frame_17_Rear_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_17_Rear_L%22) | [F04](../assembly/Frame.md#F04) / [M17](../assembly/Combined.md#M17) | 0 / 0 | 0 / 0 | 2 / 6 | — |
| [`Frame_17_Rear_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_17_Rear_R%22) | [F04](../assembly/Frame.md#F04) / [M17](../assembly/Combined.md#M17) | 0 / 0 | 0 / 0 | 2 / 6 | — |
| [`Frame_18_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_18_L%22) | [F03](../assembly/Frame.md#F03) / [M19](../assembly/Combined.md#M19) | 0 / 0 | 0 / 0 | 2 / 5 | — |
| [`Frame_18_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_18_R%22) | [F03](../assembly/Frame.md#F03) / [M19](../assembly/Combined.md#M19) | 0 / 0 | 0 / 0 | 2 / 5 | — |
| [`Frame_19`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_19%22) | [F05](../assembly/Frame.md#F05) / [M19](../assembly/Combined.md#M19) | 0 / 0 | 0 / 0 | 2 / 4 | — |
| [`Frame_20`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_20%22) | [F05](../assembly/Frame.md#F05) / [M19](../assembly/Combined.md#M19) | 0 / 0 | 0 / 0 | 2 / 4 | — |
| [`Frame_21_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_21_L%22) | [F05](../assembly/Frame.md#F05) / [M16](../assembly/Combined.md#M16) | 0 / 0 | 0 / 0 | 2 / 2 | — |
| [`Frame_21_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Frame_21_R%22) | [F05](../assembly/Frame.md#F05) / [M16](../assembly/Combined.md#M16) | 0 / 0 | 0 / 0 | 2 / 2 | — |

## Cockpit · 38 件

| 编号与 Issue | 步骤 | 开放边 | 排除岛 | 干涉对 | 登记接口 |
| --- | --- | ---: | ---: | ---: | --- |
| [`Cockpit_01`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_01%22) | [C10](../assembly/Cockpit.md#C10) / [M05](../assembly/Combined.md#M05) | 0 / 0 | 3 / 3 | 8 / 6 | — |
| [`Cockpit_02_A`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_02_A%22) | [C01](../assembly/Cockpit.md#C01) / [M07](../assembly/Combined.md#M07) | 198 / 198 | 4 / 4 | 8 / 8 | — |
| [`Cockpit_02_B`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_02_B%22) | [C02](../assembly/Cockpit.md#C02) / [M07](../assembly/Combined.md#M07) | 0 / 0 | 0 / 0 | 4 / 3 | — |
| [`Cockpit_02_C`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_02_C%22) | [C01](../assembly/Cockpit.md#C01) / [M08](../assembly/Combined.md#M08) | 0 / 0 | 0 / 0 | 7 / 6 | canopy_hinge |
| [`Cockpit_02_D`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_02_D%22) | [C01](../assembly/Cockpit.md#C01) / [M08](../assembly/Combined.md#M08) | 0 / 0 | 0 / 0 | 7 / 6 | canopy_hinge |
| [`Cockpit_02_E`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_02_E%22) | [C01](../assembly/Cockpit.md#C01) / — | 316 / — | 3 / — | 6 / — | canopy_hinge |
| [`Cockpit_02_F`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_02_F%22) | — / [M07](../assembly/Combined.md#M07) | 0 / 0 | 1 / 0 | — / 2 | — |
| [`Cockpit_03`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_03%22) | [C08](../assembly/Cockpit.md#C08) / [M13](../assembly/Combined.md#M13) | 2120 / 2120 | 114 / 112 | 2 / 4 | — |
| [`Cockpit_04`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_04%22) | [C07](../assembly/Cockpit.md#C07) / [M13](../assembly/Combined.md#M13) | 2120 / 2120 | 114 / 112 | 2 / 4 | — |
| [`Cockpit_05`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_05%22) | [C08](../assembly/Cockpit.md#C08) / [M15](../assembly/Combined.md#M15) | 0 / 0 | 0 / 0 | 1 / 7 | — |
| [`Cockpit_06`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_06%22) | [C07](../assembly/Cockpit.md#C07) / [M15](../assembly/Combined.md#M15) | 0 / 0 | 0 / 0 | 1 / 7 | — |
| [`Cockpit_07`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_07%22) | [C04](../assembly/Cockpit.md#C04) / [M09](../assembly/Combined.md#M09) | 0 / 0 | 0 / 0 | 8 / 14 | — |
| [`Cockpit_08`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_08%22) | [C04](../assembly/Cockpit.md#C04) / [M09](../assembly/Combined.md#M09) | 0 / 0 | 0 / 0 | 8 / 14 | — |
| [`Cockpit_09`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_09%22) | [C02](../assembly/Cockpit.md#C02) / [M07](../assembly/Combined.md#M07) | 0 / 0 | 0 / 0 | 1 / 2 | — |
| [`Cockpit_10`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_10%22) | [C05](../assembly/Cockpit.md#C05) / — | 0 / — | 0 / — | 5 / — | — |
| [`Cockpit_11`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_11%22) | [C10](../assembly/Cockpit.md#C10) / [M13](../assembly/Combined.md#M13) | 0 / 0 | 0 / 0 | 1 / 1 | — |
| [`Cockpit_12`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_12%22) | [C10](../assembly/Cockpit.md#C10) / [M13](../assembly/Combined.md#M13) | 0 / 0 | 0 / 0 | 1 / 1 | — |
| [`Cockpit_13_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_13_L%22) | [C10](../assembly/Cockpit.md#C10) / [M05](../assembly/Combined.md#M05) | 0 / 0 | 2 / 1 | 1 / 1 | — |
| [`Cockpit_13_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_13_R%22) | [C10](../assembly/Cockpit.md#C10) / [M05](../assembly/Combined.md#M05) | 0 / 0 | 2 / 2 | 1 / 1 | — |
| [`Cockpit_14`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_14%22) | [C05](../assembly/Cockpit.md#C05) / [M08](../assembly/Combined.md#M08) | 0 / 0 | 0 / 0 | 3 / 4 | — |
| [`Cockpit_15`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_15%22) | [C08](../assembly/Cockpit.md#C08) / — | 0 / — | 0 / — | 5 / — | — |
| [`Cockpit_16`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_16%22) | [C07](../assembly/Cockpit.md#C07) / — | 0 / — | 0 / — | 5 / — | — |
| [`Cockpit_17`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_17%22) | [C06](../assembly/Cockpit.md#C06) / [M13](../assembly/Combined.md#M13) | 876 / 876 | 49 / 49 | 5 / 8 | — |
| [`Cockpit_18`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_18%22) | [C03](../assembly/Cockpit.md#C03) / — | 0 / — | 0 / — | 5 / — | — |
| [`Cockpit_19`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_19%22) | [C10](../assembly/Cockpit.md#C10) / [M05](../assembly/Combined.md#M05) | 0 / 0 | 4 / 1 | 1 / 1 | — |
| [`Cockpit_20`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_20%22) | [C08](../assembly/Cockpit.md#C08) / — | 0 / — | 0 / — | 4 / — | — |
| [`Cockpit_21`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_21%22) | [C07](../assembly/Cockpit.md#C07) / — | 0 / — | 0 / — | 4 / — | — |
| [`Cockpit_22_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_22_L%22) | [C03](../assembly/Cockpit.md#C03) / [M01](../assembly/Combined.md#M01) | 0 / 0 | 0 / 0 | 5 / 9 | — |
| [`Cockpit_22_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_22_R%22) | [C03](../assembly/Cockpit.md#C03) / [M01](../assembly/Combined.md#M01) | 0 / 0 | 0 / 0 | 5 / 9 | — |
| [`Cockpit_23`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_23%22) | [C11](../assembly/Cockpit.md#C11) / — | 0 / — | 0 / — | 4 / — | landing_axle |
| [`Cockpit_24_L`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_24_L%22) | [C11](../assembly/Cockpit.md#C11) / — | 0 / — | 0 / — | 2 / — | landing_axle |
| [`Cockpit_24_R`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_24_R%22) | [C11](../assembly/Cockpit.md#C11) / — | 0 / — | 0 / — | 2 / — | landing_axle |
| [`Cockpit_25`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_25%22) | [C04](../assembly/Cockpit.md#C04) / [M10](../assembly/Combined.md#M10) | 0 / 0 | 0 / 0 | 6 / 6 | — |
| [`Cockpit_26`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_26%22) | [C04](../assembly/Cockpit.md#C04) / [M10](../assembly/Combined.md#M10) | 0 / 0 | 0 / 0 | 6 / 6 | — |
| [`Cockpit_27`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_27%22) | [C04](../assembly/Cockpit.md#C04) / [M10](../assembly/Combined.md#M10) | 0 / 0 | 0 / 0 | 4 / 3 | — |
| [`Cockpit_28`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_28%22) | [C04](../assembly/Cockpit.md#C04) / [M10](../assembly/Combined.md#M10) | 0 / 0 | 0 / 0 | 4 / 3 | — |
| [`Cockpit_29`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_29%22) | [C08](../assembly/Cockpit.md#C08) / [M10](../assembly/Combined.md#M10) | 0 / 0 | 0 / 0 | 2 / 1 | — |
| [`Cockpit_30`](https://github.com/ThomasXU-17/GUNDAM-CAPSULE/issues?q=is%3Aissue+in%3Atitle+%22Cockpit_30%22) | [C07](../assembly/Cockpit.md#C07) / [M10](../assembly/Combined.md#M10) | 0 / 0 | 0 / 0 | 2 / 1 | — |
