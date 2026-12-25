# RX-78-2 Blender 工程约定

- 先阅读 README.md 和 references/README.md。以 Official_Manual 中的清单及装配图为编号和装配依据，保留原图。
- 建模、工程与预览文件使用英文名称。外甲为 Armor，内构为 Frame，核心战机驾驶舱为 Cockpit，合体为 Combined。
- checkpoints 和 manifests 内只使用装配名，不加阶段号或版本前缀。版本号仅用于 previews 下的里程碑目录。每个里程碑用 scripts/preview.py 生成四张多视图，避免覆盖历史预览。零件总览为 references/Parts_Index.png。
- 以说明书编号分别建模。每个独立实例保留独立网格对象和稳定的 part_id，同号件用后缀区分。更新模型时同步维护装配位置属性、分册清单和预览。
- 坐标系采用 Z 向上、负 Y 向前。说明书没有零件实测尺寸，几何与清单沿用相对单位。区分图中可见结构与推定结构。
- 四种装配共用 configs/dimensions.json 的固定比例基准，详见 references/Dimensions.md。不要根据各装配的外包尺寸分别缩放。工艺间隙、补偿和公差使用 configs/manufacturing.json 的毫米参数。null 表示未标定，不能当作零。优先复用同号件的几何，活动部位按实际运动关系设计。
- 修改共享零件时检查独立装配与合体装配。独立场景保持本套形态。用 scripts/verify.py 检查编号、对象、网格、装配复位和接触情况。
- Git 备份和跟踪小文件。本项目的压缩检查点和预览均已纳入跟踪。里程碑才使用 ModelScope，以整个项目目录为镜像范围。不要在代码、仓库或日志里保存凭据或临时签名链接，完整镜像前检查 Git 忽略的本地文件。
- 本机与 SLAI-frp-p8-8 互传批量数据时，通过 ModelScope 私有数据集 yiwenhao/myTMP 的独立任务目录中转，按清单下载缺失项并校验哈希。SSH 仅用于控制命令、脚本和小型回执。除非用户另有指定，不使用 SSH、SCP 或 rsync over SSH 传输批量文件。
