# VINTROX Drone 外观对照

[整机展示](../renders/hero.png) · [带支柱的八方向预览](../renders/orbit-board.png) · [改模前基线](baseline/README.md) · [十五轮试作与取舍](iterations/README.md) · [复现步骤](../../docs/drone-overlay-comparison.md) · [独立重建结果](replay.json)

整圈 60 方位平均 IoU 从 **91.24054%** 升至 **91.52747%**，距 95% 还差 3.47253 个百分点。52 帧改善，第 220 至 255 帧的 8 个取样方位下降，最大降幅 0.16092 个百分点。固定相机、原始参考和评分规则不变。对照图从左到右为原参考、真实 CAD、50% 叠加与轮廓差异。评分只排除四支柱的 13 个对象，保留单侧外挂筒、侧控、格栅等全部外观件。

[三只喷管的同灯光对照](nozzles/comparison.png)使用 04、05 原图裁切。相对本次喷管改动前的 `flush`，局部 12 组从 5 组达标增至全部达标，七张静图整机平均提高 0.02553 个百分点，整圈平均降低 0.00865 个百分点。下表“改模前”统一指更早的 `4e9bba4` 基线。

| 固定参考 | 改模前 | 当前 | 对照图与逐视角报告 |
| --- | ---: | ---: | --- |
| 视频整圈 60 方位 | 91.24054% | 91.52747% | [最低分第 160 帧](dense-video-audit/orbit-160-comparison.png) · [逐帧数据](dense-video-audit/comparison-report.json) |
| 视频十方位 | 91.28074% | 91.60492% | [总图](video-comparison/comparison-board.png) · [报告](video-comparison/comparison-report.json) |
| 静态七图 | 87.45314% | 87.41474% | [总图](stills-comparison/comparison-board.png) · [报告](stills-comparison/comparison-report.json) |
| 十格接触表 | 93.18573% | 93.37547% | [总图](sheet-comparison/comparison-board.png) · [报告](sheet-comparison/comparison-report.json) |

[87 条记录](formal-87-audit.json)按记录数加权为 91.41787%。起点用四组原始记录重算为 91.16401%。十个视频视角已计入整圈，拼图也来自同一视频。整圈最高第 235 帧 94.44178%，最低第 160 帧 87.99066%。达到 92%、93%、94%、95% 的方位各有 28、17、6、0 个，整圈均值尚未达到 92%。

[逐帧像素统计](orbit-diagnostics.json)保留了原评分中的所有差异。60 帧合计有 1,433,328 个像素只在 CAD 前景中，另有 367,236 个只在参考前景中。逐帧以并集面积为分母再取均值，合计损失 8.47253 个百分点。

| 差异来源 | 占并集的平均比例 |
| --- | ---: |
| CAD 独有、位于参考前景包围的暗区内，共 895,448 像素 | 4.20208% |
| 其余 CAD 独有区域 | 2.53550% |
| 参考独有区域 | 1.73496% |

各项独立四舍五入。黑色材料、阴影和真实孔洞都可能出现在暗区。保留这部分误差，无法据此推算可达分数的上限。

[无损掩膜](orbit-masks.zip)保留 60 帧参考和 960 帧 CAD 的原尺寸像素。相对起点，选定模型修正了 204,788 个误差像素，新增 143,259 个，整圈合计减少 61,529 个。可用[任意两轮逐像素对照](../../docs/drone-overlay-comparison.md#逐像素复算与两轮对照)复查。

- [第 160 帧](dense-video-audit/orbit-160-changes.png)目前得分最低。较起点修正 4,544 个像素，新增 2,331 个误差像素，IoU 从 87.40965% 升至 87.99066%。
- [第 255 帧](dense-video-audit/orbit-255-changes.png)回退最大。较起点修正 1,523 个像素，新增 2,166 个误差像素，IoU 从 93.56826% 降至 93.40734%。

## 静图逐张对照

固定相机复测中，近景和第 02、03、05 张改善，第 01、04、06 张下降。降幅最大的是线框图，仍计入[静图均值](stills-comparison/comparison-report.json)。起点逐张数据来自 `4e9bba4` 的同名报告和[基线复测](baseline/README.md)。

| 画面 | 改模前 | 当前 | 变化（百分点） |
| --- | ---: | ---: | ---: |
| 01 | 90.17520% | 89.94070% | -0.23450 |
| 02 | 91.66890% | 91.96469% | +0.29579 |
| 03 | 87.04055% | 87.14207% | +0.10152 |
| 04 | 86.15644% | 85.85622% | -0.30023 |
| 05 | 83.70879% | 83.85604% | +0.14725 |
| 06 线框 | 81.77092% | 81.22478% | -0.54614 |
| 近景 | 91.65115% | 91.91866% | +0.26750 |

## 局部偏差与外观

| 局部测量 | 通过 5% 的观察数 | 最大偏差占投影屏宽 |
| --- | ---: | ---: |
| [前罩、翼板、喷口等原有 140 点](current-component-contours.json) | 17/17 | 4.83% |
| [侧圆环口沿 56 点](side-lip/visible-lip.json) | 4/4 | 4.69% |
| [底部回环 96 点](visible-loop-edges.json) | 6/6 | 4.63% |
| [大喷管和双侧小喷管 158 点](nozzles/README.md) | 12/12 | 4.72% |
| [补充 436 点、42 条轨迹](visible-details.json) | 40/42 | 19.09% |

[局部对照](detail-board.png)包含八个方位，11 条闭合轨迹双向计量。第 60、180 帧的[后护板亮边](shell-boundaries.png)落在实体投影内，距该组零件可见边界分别为 34.00、32.20 px，仍按 19.09% 和 19.03% 计入超差。可复查[边界归属](shell-boundaries.json)和[实体交点](shell-rays.json)。材质版[叠加图](studio-comparison/comparison-board.png)用于观察明暗和表面效果，评分沿用原渲染设置。

[展示材质对照](studio-comparison/finishes.png)采用同一套真实 CAD 和十个原相机。整幅 RGB 通道平均绝对差由 21.2528 降至 18.3728，十帧均降低。[逐帧记录](studio-comparison/finishes.json) · [布光试调](studio-comparison/light-studies.png) · [计算方法](../../docs/drone-overlay-comparison.md#材质与布光)。此项含黑色背景，只供图片比较。

[八处近景](studio-comparison/fittings.png)对比参考与喷管改版前的四次试作，保留相同的裁切窗口。铭牌上 ON–OFF 标字的可见像素从早期试作的 5 个增加到 84 个，静图 05 从 0 增加到 116 个。像素数按整张零件 ID 图统计，能辅助检查遮挡，不能判定文字可读性。[逐图记录](studio-comparison/fittings.json) · [复现步骤](../../docs/drone-overlay-comparison.md#近景)

[原生 FreeCAD](native-display/vintrox-isometric.png)重开核对了 671 个可见对象及中文名。[左后方](native-display/vintrox-rear-left.png)和[右后方](native-display/vintrox-rear-right.png)可同时查看主喷管和两只小喷管。[彩色 STEP](step-isometric.png)独立导入核对 876 个闭合实体、74 种漫反射色。[保存读回](../readback-verification.json) · [原生七视图记录](native-display/native-display-verification.json) · [STEP 颜色](step-colors.json)

实测 210 × 160 × 2 mm 平面屏和 200 × 150 mm 可视区保持不变。参考可能采用曲面屏。遮挡内部、玻璃光学、装配与制造仍未验证。

历史对照保留[原阈值 18](conservative-th18-2026-12-28/README.md)和[早期位移试验](candidate-screening-2026-12-28/README.md)。它们针对改模前几何，不能与当前结果混作同一模型的对照。改模前基线和本次十五轮试作均按起点已采用的 `max(RGB)>10` 复测。
