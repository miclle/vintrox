# Drone 外观基线与历史归档

当前工作树维护正式外观的 [FreeCAD 模型](../cad/vintrox.FCStd)、[彩色 STEP](../cad/vintrox.step)、预览、固定相机、评分报告和读回证据。相机、原始参考、渲染、透明叠加与交付校验所需工具继续保留。当前外观仍用于评审。[外观对照](../cad/comparison/README.md) · [复现方法](drone-overlay-comparison.md)

## 当前保留范围

- 正式外观只保留一对 FCStd 和 STEP，展示图为主图与八方位总览。当前七张原生视图和 STEP 重导入截图与模型哈希关联。被替换的四张原生截图和旧校验模块已移出工作树。
- [内部布局研究](internal-layout.md)单独保留分组装配、局部彩色 STEP、四份输入、复算与读回记录、原生视图及六张主图。[连线检修补图](../cad/layout/connected.png)和两份记录复用同一装配。[合壳对照](internal-layout.md#合壳后与参考的差异)另存两图、一份报告和无损掩膜，复用原参考及相机，不覆盖正式外观评分。旧试放和失败试姿的输入或测量结果可追溯，不另存每轮完整模型。临时三角网格、剖面中间文件、未标注底图和独立复建目录不入库。
- 改模前基线和十六轮试作保留参数、逐帧数据、局部测量、压缩对照总图及失败原因。[无损二值图](../cad/comparison/orbit-masks.zip)约 3.39 MB，可复算 1,020 条整圈读数。重算所需的固定相机、原图标注和[真实 CAD 工具链](drone-overlay-comparison.md)仍在仓库。临时网格、逐帧中间图、GUI 配置及每轮整套模型无需再存一份。
- 原阈值 18 归档和早期位移筛选用于追溯评分方法和失败原因。两个仅供旧筛选使用的宏不再由现行流程调用，可从下方提交取回。旧工具应在独立目录使用，避免覆盖当前文件。
- 只清理过期生成物、无调用方的旧入口和本轮临时输出。保留原始参考、硬件测绘资料和 Git 历史。

## 查阅历史

- `4e9bba4` 保留本次[起点](../cad/comparison/baseline/README.md)的 FCStd、彩色 STEP、原生四视图与两套阈值报告。旧宏可用 `git show 4e9bba4:tools/apply_drone_rigid_offsets.FCMacro` 与 `git show 4e9bba4:tools/apply_drone_z_scale.FCMacro` 查阅。
- `1dbb03a` 保留完整 v508 基线、原逐图评审文档和退役的相机拟合入口。当前复测沿用已保存的固定相机，不再重新拟合。
- `6ebe78b` 保留目录精简前仍可取得的旧比较包及 v508 单轮重建资料，旧目录为 `cad/drone-concept/comparison/`。
- `a612872` 保留旧目录收口前的 `tools/`、`docs/current-work-handoff.md` 及逐轮文档记录。可用 `git show a612872:docs/validation.md` 或 `git show a612872:docs/roadmap.md` 查询；需要运行历史工具时使用对应历史快照，不在正式目录重放旧生成命令。
- 2026-12-05 曾将 `cad/` 从约 3.6 GB、5,464 个文件精简为约 113 MB、47 个文件。旧展示图和转台可从 `4f1507e` 的 `cad/renders/` 查阅。更早已裁剪的 Git 数据及恢复边界见[历史清理记录](history-cleanup.md)。
