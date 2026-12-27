# 尺寸基准与打印工艺

四种装配共用一个换算比例。几何脚本继续使用 Blender 坐标单位 BU，零件位置、装配变换和清单中的尺寸仍以 BU 记录。新建场景通过 Blender 的单位设置显示毫米，模型顶点、对象缩放、相机、灯光保持原值。

## 原版尺寸

[万代扭蛋官方商品页](https://gashapon.jp/products/detail.php?jan_code=4570118196217000)给出的三套合体高度约为 20 厘米。当前以 200 mm 做名义基准。该数字没有给出零件实测尺寸、卡合公差或高度的精确测量端点。

在提交 `d1b446d` 的 Combined 静止姿态下，取 98 个已装零件的世界坐标 Z 极差，包含底座和天线，得到 9.694975047 BU。用 200 除以这个固定参考值，得到 20.62924 mm/BU。后续调整天线、头部姿势时只报告外包高度变化，绝不自动重设整套比例。

| 装配 | 宽 X（mm） | 深 Y（mm） | 高 Z（mm） |
| --- | ---: | ---: | ---: |
| Armor | 93.6 | 107.2 | 116.2 |
| Frame | 89.8 | 73.8 | 119.7 |
| Cockpit | 99.1 | 161.1 | 86.7 |
| Combined | 93.6 | 107.0 | 200.0 |

上表是按模型估算的外包尺寸，忽略隐藏备件和摄影棚地面。v0.3.0 的四个检查点以毫米显示，审计报告继续按 BU 和 BU³ 解读。当前 Combined 高 9.69497442 BU，按原基准约为 200.000 mm。最小装配净距约 0.0125 mm，来自几何避让，未经任何工艺标定。

## 换尺寸与后续实测

[dimensions.json](../../../../configs/dimensions.json) 里的 `sizes` 表示相对于原版的倍率。预设 `compact`、`original` 和 `large` 分别使用 0.75、1.0 和 1.5 倍。默认使用 `original`。也可以直接指定合体名义高度。所有零件及装配距离共用同一个比例，单独打开 Cockpit 时也遵循这个规则。

日后用卡尺测量时，可在 `references.plinth_diameter.physical_mm` 填入 `Cockpit_01` 的蓝色底座圆柱直径，避开黄黑条纹、饰圈和倒角，然后将 `anchor` 改为 `plinth_diameter`。基准圆柱直径是 4.500 BU，包含饰件的整个零件包围盒略大。单独量 `Cockpit_19` 底板两条平直侧面之间的宽度，与 1.820 BU 的换算值复核。若两处比例差异明显，先检查测量位置及局部造型。保持一个主基准，其他测量用于复核。

```text
每 BU 毫米数 = 基准实物尺寸 mm ÷ 基准设计尺寸 BU × 尺寸倍率
目标高度模式下每 BU 毫米数 = 指定高度 mm ÷ 固定参考高度 BU
建模用间隙 BU = 设定间隙 mm ÷ 每 BU 毫米数
```

## 工艺与装配接口

[manufacturing.json](../../../../configs/manufacturing.json) 预留 `design`、`fdm`、`resin`、`sls`、`mjf`，可以另加按设备和材料区分的配置。默认 `design` 只处理造型。所有工艺值都以毫米表示，放大模型时不随整机倍率变化。读取优先级由低到高为 `defaults_mm`、`processes.<工艺名>` 和 `interfaces.<接口名>.overrides_mm.<工艺名>`。未填项继承上一级，显式 `null` 表示未标定，明确填写 `0` 才代表零。

| 配置项 | 定义 |
| --- | --- |
| `min_wall`、`min_feature` | 最小壁厚与最小细节尺寸，供未来制造检查使用 |
| `radial_clearance`、`axial_clearance` | 半径方向的单边间隙与轴向间隙 |
| `diameter_tolerance` | 直径允许偏差的绝对值，表达为 ±t，不自动加到设计尺寸上 |
| `hole_diameter_offset`、`shaft_diameter_offset` | 对孔径和轴径的有符号补偿量，正数增大直径 |

接口清单按 `modes` 限定适用姿态，覆盖 86 类配合、四种姿态共 289 处指定件对，包括肩销、舱盖铰链、起落架轮轴、颈座、活塞杆和胸门。相同零件换装后配对会变化。例子是 `Frame_16_L` 在独立内构配 `Frame_18_L`，在合体配 `Frame_21_L`。[79 处指定配合](../../engineering/assembly/Interfaces.csv)按首次合入同一组件的步骤列出。将来同一对配合件应使用一个名义直径和接口名。构建时将同一份 `Dimensions` 参数传给两侧建模函数，使用 `fit_diameters_bu` 同时计算轴径和孔径。孔径按名义轴径加两倍单边间隙和孔径补偿计算，轴径按名义轴径加轴径补偿计算。未标定的必要参数会触发错误。该函数目前只提供设计接口，尚未接管现有网格。

[机构参数](../../../../configs/mechanisms.json)中的设计半径、槽深、导向间隙与行程用 BU，角度用度。分叉销的 `press` 是几何试验时的位移上限。制造参数的单位是毫米，尚未校准的项目仍保留 `null`。详见[机构与拆装](Mechanisms.md)。

同一零件在各模式中引用同一份母件几何，通过刚体变换装配。需要相对运动的子件独立建模。母件哈希、开口和实体干涉的检查方法见[打印与装配检查](../../engineering/print/README.md)。导出时应核对目标文件的单位处理，避免重复换算。

## 使用方式

在仓库根目录运行。以下命令只读取当前检查点并打印按选定比例估算的外包尺寸。

```powershell
$blender = 'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe'
$flags = @('--background','--factory-startup','--python-exit-code','1','--python','scripts/main.py','--')
& $blender @flags --measure
& $blender @flags --measure --size large
& $blender @flags --measure --height-mm 240 --mode Cockpit
```

显式指定 `--size`、`--height-mm` 或 `--process` 后执行构建，结果写入 `build/sizes/<尺寸>/<工艺>/`。同名试构建会替换该临时目录中的对应文件。正式工程和里程碑不受影响。省略这三个选项时沿用原有正式重建流程。`--size` 与 `--height-mm` 互斥。

```powershell
& $blender @flags --size original --process design
& $blender @flags --mode Cockpit --height-mm 240 --process resin
python scripts/test_dimensions.py
```
