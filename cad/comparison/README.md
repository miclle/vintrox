# VINTROX Drone 外观对照

[整机展示](../renders/hero.png) · [带支柱的八方向预览](../renders/orbit-board.png) · [改模前基线](baseline/README.md) · [八轮试作与取舍](iterations/README.md) · [复现步骤](../../docs/drone-overlay-comparison.md) · [独立重建结果](replay.json)

整圈 60 方位平均 IoU 从 **91.24054%** 升至 **91.53863%**，距 95% 还差 3.46137 个百分点。55 帧改善，230、235、240、250、255 帧下降，最大降幅 0.09514 个百分点。固定相机、原始参考和评分规则不变。对照图从左到右为原参考、真实 CAD、50% 叠加与轮廓差异。评分只排除四支柱的 13 个对象，保留单侧外挂筒、侧控、格栅等全部外观件。

| 固定参考 | 改模前 | 当前 | 对照图与逐视角报告 |
| --- | ---: | ---: | --- |
| 视频整圈 60 方位 | 91.24054% | 91.53863% | [最低分第 160 帧](dense-video-audit/orbit-160-comparison.png) · [逐帧数据](dense-video-audit/comparison-report.json) |
| 视频十方位 | 91.28074% | 91.61494% | [总图](video-comparison/comparison-board.png) · [报告](video-comparison/comparison-report.json) |
| 静态七图 | 87.45314% | 87.40200% | [总图](stills-comparison/comparison-board.png) · [报告](stills-comparison/comparison-report.json) |
| 十格接触表 | 93.18573% | 93.42608% | [总图](sheet-comparison/comparison-board.png) · [报告](sheet-comparison/comparison-report.json) |

[87 条记录](formal-87-audit.json)按记录数加权为 91.43152%。起点用四组原始记录重算为 91.16401%。十个视频视角已计入整圈，拼图也来自同一视频。静图包含线框视图。整圈最高第 235 帧 94.51591%，最低第 160 帧 87.86873%，没有单帧达到 95%。[逐帧像素统计](orbit-diagnostics.json)区分两种多出区域。CAD 独有的 1,439,092 像素中，893,945 落在参考前景包围的暗区。深色实体、阴影和真孔洞难以分离，全部计入误差。

| 局部测量 | 通过 5% 的观察数 | 最大偏差占投影屏宽 |
| --- | ---: | ---: |
| [前罩、翼板、喷口等原有 140 点](current-component-contours.json) | 17/17 | 4.83% |
| [侧圆环口沿 56 点](side-lip/visible-lip.json) | 4/4 | 4.69% |
| [底部回环 96 点](visible-loop-edges.json) | 6/6 | 4.63% |
| [新增 436 点、42 条轨迹](visible-details.json) | 40/42 | 19.09% |

[局部对照](detail-board.png)包含八个方位，11 条闭合轨迹双向计量。第 60、180 帧的[后护板亮边](shell-boundaries.png)落在实体投影内，距该组零件可见边界分别为 34.00、32.20 px，仍按 19.09% 和 19.03% 计入超差。可复查[边界归属](shell-boundaries.json)和[实体交点](shell-rays.json)。材质版[叠加图](studio-comparison/comparison-board.png)用于观察明暗和表面效果，评分沿用原渲染设置。

[展示材质对照](studio-comparison/finishes.png)采用同一套真实 CAD 和十个原相机。整幅 RGB 通道平均绝对差由 21.3474 降至 18.4750，十帧均降低。[逐帧记录](studio-comparison/finishes.json) · [布光试调](studio-comparison/light-studies.png) · [计算方法](../../docs/drone-overlay-comparison.md#材质与布光)。此项含黑色背景，只供图片比较。

[原生 FreeCAD](native-display/vintrox-isometric.png)重开核对了 669 个可见对象及中文名。[彩色 STEP](step-isometric.png)独立导入核对 895 个闭合实体、74 种漫反射色。[保存读回](../readback-verification.json) · [原生五视图记录](native-display/native-display-verification.json) · [STEP 颜色](step-colors.json)

实测 210 × 160 × 2 mm 平面屏和 200 × 150 mm 可视区保持不变。参考可能采用曲面屏。遮挡内部、玻璃光学、装配与制造仍未验证。

历史对照保留[原阈值 18](conservative-th18-2026-12-28/README.md)和[早期位移试验](candidate-screening-2026-12-28/README.md)。它们针对改模前几何，不能与当前结果混作同一模型的对照。改模前基线和本次八轮试作均按起点已采用的 `max(RGB)>10` 复测。
