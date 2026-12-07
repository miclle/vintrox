# Drone 外观基线与历史归档

当前工作树只维护 **v508** 的 [FreeCAD 模型](../cad/vintrox.FCStd)、[彩色 STEP](../cad/vintrox.step)、预览、固定相机、评分报告和读回证据。相机、原始参考、渲染、透明叠加与交付校验所需工具继续保留。v508 是外观基线，不是制造定版。[比较包](../cad/comparison/README.md) · [复现方法](drone-overlay-comparison.md)

2026-12-05 将 `cad/` 从约 3.6 GB、5,464 个文件精简为约 113 MB、47 个文件。v508 收口时再从工作树移除 242 个退役 CAD 生成、候选与诊断脚本，以及过时的外观迭代交接。路线图与测量清单只保留当前基线和有效工作，旧研究记录不再重复维护。原始参考和硬件测绘资料不受影响。

展示素材只保留主图和八方位总览。旧展示图和转台可从 `4f1507e` 的 `cad/renders/` 查阅。交付核验汇总按需输出，原始读回报告、固定相机及对照证据仍在当前工作树。

## 查阅历史

- `6ebe78b` 保留目录精简前仍可取得的旧比较包及 v508 单轮重建资料，旧目录为 `cad/drone-concept/comparison/`。
- `a612872` 保留本次收口前的 `tools/`、`docs/current-work-handoff.md` 及逐轮文档记录。可用 `git show a612872:docs/validation.md` 或 `git show a612872:docs/roadmap.md` 查询；需要运行历史工具时使用对应历史快照，不在 v508 基线目录重放旧生成命令。
- 本次只清理工作树，不重写 Git 历史。更早已裁剪的 Git 数据及恢复边界见[历史清理记录](history-cleanup.md)。
