# v505 侧圆环口沿径向截面

两侧口沿的外半径增加 1.5 mm，内缘半径和轴向包络沿用 v502。将原口沿截面改为椭圆后绕原轴旋转成闭合实体。保存读回核对了 28 对原有接合，全部保持接触。四根支柱、实测平面屏、外挂筒、侧控件和格栅继续保留。[构建与接合](candidate-check.json)

四个视频方位的 56 个历史口沿取点全部位于投影屏宽 5% 以内。第 30 帧最大偏差从 8.05% 降到 4.69%。同一组邻帧估深点到保存口沿表面的平均距离，第 30 帧左侧八点从 3.20 降至 2.76 mm，第 240 帧右侧六点从 0.654 降至 0.648 mm。局部量测受遮挡与暗材质限制。[可见边缘](side-lip/visible-lip.json) · [邻帧与原标注](../v504-side-lip-depth-study/README.md)

| 固定参考 | v502 | v505 |
| --- | ---: | ---: |
| 视频十方位 | 86.87527% | 86.87438% |
| 静态七图 | 83.00168% | 83.00168% |
| 接触表十格 | 90.96241% | 90.96222% |
| 视频整圈 60 方位 | 86.79053% | 86.79022% |

本轮采用 v505 以满足侧圆环原取点的 5% 容差，整圈平均 IoU 减少 0.00031 个百分点。前罩、翼板和大喷口的 140 个取点最大偏差为 4.83%。第 60 帧左回环的原始取点仍为 7.94%，v502 的邻帧和像素射线证据指向小喷口外罩。参考曲面屏、遮挡部分与实际装配仍有限制。[主要部件](current-component-contours.json) · [回环](visible-loop-edges.json) · [遮挡证据](../v502-handle-end-profile/loop-point-attribution.json) · [整圈 60 方位](dense-video-audit/comparison-report.json)

FreeCAD 原生读回核对了 667 个可见对象。彩色 STEP 逐实体核对了 888 个有效闭合实体和 74 种漫反射颜色。重建时按 v504 口沿研究包的流程使用本包 `rebuild.py`，输入 v502 保存 FCStd 和新输出目录。网格和固定相机使用现行重建流程。[原生显示](native-display/v505-isometric.png) · [几何读回](readback-verification.json) · [STEP 颜色](step-colors.json) · [渲染流程](../../../../docs/drone-overlay-comparison.md)

从 v502 独立重建 v505 后，保存的 BRep、形状映射、原生显示 XML 和 667 条网格对象记录一致。27 个固定视角的逐图评分和解码后的 RGBA 像素一致。[独立重建](reproduction-check.json)

第 155、160、165、170 帧按 v496 的原取点复测右回环。最大偏差为投影屏宽的 2.73%，逐点距离与 v491 一致。[后侧回环](dense-video-audit/rear-loop-v505.json) · [复测相机](dense-video-audit/rear-loop-cameras.json)
