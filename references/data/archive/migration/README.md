# 迁移清单

[试点与全量验证结果](Validation.md) · [两件试点的查询回执](pilot-pass.json)

[files.jsonl](files.jsonl) 逐行记录迁移前的 437 份参考资料和 50 份官方说明书资料。每行是一个 UTF-8 JSON 对象。路径从工程根目录起算，使用正斜线。清单记录迁移时点的内容，之后新增的记录、查询程序和项目根目录文档不计入这 487 项。

| 字段 | 含义 |
| --- | --- |
| old_path、new_path | 迁移前后的位置。旧目录中的相对路径须先换算为旧工程根路径。 |
| old_sha256、new_sha256 | 两个时点文件原始字节的 SHA-256。 |
| action | moved 表示原文迁入，updated 表示迁入并调整内容或路径，sealed 表示原样封存，external_backup 表示只在工程外备份。local_only 表示仅在本地保存的第三方原帧或图册。公开版的 new_sha256 对应实际分发文件。 |
| readable_path | 当前可阅读版本。一般同 new_path。B001 的阅读副本更新了相对链接，另记 readable_sha256。 |
| backup_path | 相对于迁移前的独立备份目录 ../Backups/References-before-v1 的位置。该目录在工程之外。 |

旧索引的四份 Python 程序只保留在独立备份中，new_path、new_sha256 和 readable_path 均为 null。当前操作请参阅[资料查询与管理](../../../script/README.md)。

原批次的 38 张图可在 [B001 阅读副本](../../research/batches/Armor_26/B001.read.md) 打开。[封存清单](../../research/batches/Armor_26/B001.md)保留原始字节和旧链接。四份判读稿同样原样封存，另见[交稿后复核](../../research/reports/Armor_26/B001/Review.md)。
