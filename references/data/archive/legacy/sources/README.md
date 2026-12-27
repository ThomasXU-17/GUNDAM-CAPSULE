# 逐件独立判读说明

> 本页保留迁移前的资料组织说明。查询和维护请从[资料入口](../../../../script/README.md)开始。旧路径和文件指纹见[迁移清单](../../migration/README.md)。

## 批次与引用约定

编号沿用原册分册名和两位编号。同一编号的 `Candidates.md` 是组织者的备选范围，正式交接以 `references/data/research/batches/<编号>/B001.md` 等带批次的清单和实际收到的原图为准。在独立的新对话中领取与本批其他参与者相同的中性问题、清单和原图。先各自交稿，再一起复核。

- **原册**　引用原文件名、分册页码、图中编号或箭头所在区域。页码用于找图，一张原图可能跨页。
- **实拍**　引用 V1–V4、从零起算的帧号和画面区域。动作给出前后帧，间隔中的动作保留为未知。分开标注“未命中”“未查”和实际看到的“遮挡”。
- **交稿**　每条判断将直接观察、推断和未知分开。补图建议列原始路径和定位信息。收到补充批次后，注明哪些判断受影响。各参与者保留各自初稿，由复核人在交稿后汇总分歧，回到原图核对。

每次领取一个说明书编号、一份带批次号的图片清单和对应图片。请从图中重新识别该件，分别回答两个问题。

- **外观轮廓**　从哪些视角能辨认整体外形？以可重复定位的拐点、外缘和邻件为参照，描述大致比例、方向和分件边界。先记录整体形状，再看局部。标出因透视、阴影或遮挡而无法判断的部分。
- **装配关系**　在哪一步、哪种装配形态下，哪两件以什么方向和顺序接合？根据编号、箭头与前后画面区分能看到的接触、相互遮挡和推测的内部连接。分别记录说明书要求与实拍动作。

## 可以怎样帮忙

| 参与方式 | 交回的内容 |
| --- | --- |
| 补查资料 | 在[原册全图](../../../originals/manuals/原图/)和[实拍时间码](../../../observations/video/Timecodes.md)补查清单外的遗漏或反例。列文件名、位置、建议补入或移出的理由。 |
| 独立判读 | 在新对话中只看本轮清单和原图，按下方格式交稿。可专看其中一项，写明覆盖范围。 |
| 复核分歧 | 各自交稿后，再对照不同解释。指出哪张原图的哪个细节能区分它们，或还需要哪个视角、哪一步的连续画面。 |

首次判读前，暂缓打开旧分析、模型渲染、纠正单、截图图注及其他参与者的答卷。已经接触相关结论时请标记“知情复核”。清单是候选范围，图中是否确实出现目标件需要逐张核实。若只能看到文件名，请列出缺图并等待补图。

## 回传格式

直接回复 Markdown 即可。能写入项目时，将自己的稿件存到 `references/data/research/reports/<编号>/<批次>/<参与者代号>.md`，每人一份。补查发现的图片单独列出，保留各人收到的原始清单。

```text
编号 / 批次 / 参与者代号（模型名或人工） / 独立判读或知情复核
已读范围    原册文件和各路实际查看的帧。缺图、未查、可见范围受限分别注明。
外观轮廓    直接观察 → 原图位置 → 推断及其依据 → 未知
装配关系    形态与步骤 → 直接观察 → 原图位置 → 推断及其依据 → 未知
反例与缺口  哪张图与判断冲突？补看什么能区分不同解释？
清单补正    可选，列出漏图或错配的文件名和位置。
```

每项观察都引用可复查的位置。说明书用原图文件名和图中编号、区域或步骤。实拍用来源、帧号和区域，判断动作时引用前后帧。看不清处标为未知，推断写出可能推翻它的证据。

## 选图示例 · Armor_26

示例按外甲说明书 26 号查询，仅演示如何交接一组候选原图。实际任务以收到的编号、批次和清单为准。帧号链接指向完整截图。

| 来源 | 原图或帧号 |
| --- | --- |
| 外甲原图 | [01_img_02](../../../originals/manuals/原图/01_外甲/01_img_02.webp) · [01_img_03](../../../originals/manuals/原图/01_外甲/01_img_03.webp) · [01_img_04](../../../originals/manuals/原图/01_外甲/01_img_04.webp) · [01_img_06](../../../originals/manuals/原图/01_外甲/01_img_06.jpg) |
| 合体原图 | [00_img_02](../../../originals/manuals/原图/04_合体方法/00_img_02.jpg) · [00_img_17](../../../originals/manuals/原图/04_合体方法/00_img_17.webp) · [00_img_18](../../../originals/manuals/原图/04_合体方法/00_img_18.webp) · [00_img_19](../../../originals/manuals/原图/04_合体方法/00_img_19.webp) · [00_img_23](../../../originals/manuals/原图/04_合体方法/00_img_23.webp) |
| V1 · 9 张 | [06108](../../../observations/video/Timecodes.md#v1_06108) · [06126](../../../observations/video/Timecodes.md#v1_06126) · [06348](../../../observations/video/Timecodes.md#v1_06348) · [06378](../../../observations/video/Timecodes.md#v1_06378) · [06408](../../../observations/video/Timecodes.md#v1_06408) · [06430](../../../observations/video/Timecodes.md#v1_06430) · [06457](../../../observations/video/Timecodes.md#v1_06457) · [06471](../../../observations/video/Timecodes.md#v1_06471) · [06499](../../../observations/video/Timecodes.md#v1_06499) |
| V2 · 2 张 | [11340](../../../observations/video/Timecodes.md#v2_11340) · [13966](../../../observations/video/Timecodes.md#v2_13966) |
| V3 · 6 张 | [05770](../../../observations/video/Timecodes.md#v3_05770) · [05868](../../../observations/video/Timecodes.md#v3_05868) · [06048](../../../observations/video/Timecodes.md#v3_06048) · [06198](../../../observations/video/Timecodes.md#v3_06198) · [06324](../../../observations/video/Timecodes.md#v3_06324) · [06450](../../../observations/video/Timecodes.md#v3_06450) |
| V4 · 12 张 | [00677](../../../observations/video/Timecodes.md#v4_00677) · [00686](../../../observations/video/Timecodes.md#v4_00686) · [00700](../../../observations/video/Timecodes.md#v4_00700) · [00730](../../../observations/video/Timecodes.md#v4_00730) · [00758](../../../observations/video/Timecodes.md#v4_00758) · [00776](../../../observations/video/Timecodes.md#v4_00776) · [00903](../../../observations/video/Timecodes.md#v4_00903) · [00914](../../../observations/video/Timecodes.md#v4_00914) · [00921](../../../observations/video/Timecodes.md#v4_00921) · [00930](../../../observations/video/Timecodes.md#v4_00930) · [00946](../../../observations/video/Timecodes.md#v4_00946) · [00974](../../../observations/video/Timecodes.md#v4_00974) |
