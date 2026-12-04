# Drone 参考逐图评审

当前评审入口为 v507。模型以参考目录中的六张编号图片、补充近景、十视角接触表和 `video-cam.mp4` 进行固定相机比较。此前取消的外挂筒、屏幕侧控件和格栅已按最新要求保留，四根支柱继续保留。

## 当前证据

- [v507 正式比较包](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/README.md)
- [视频十方位报告](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/video-comparison/comparison-report.json)
- [静态七图报告](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/stills-comparison/comparison-report.json)
- [接触表十格报告](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/sheet-comparison/comparison-report.json)
- [参考输入索引](../cad/drone-concept/comparison/review-index.json)
- [复现方法](drone-overlay-comparison.md)

视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 86.88696%、83.00680% 和 90.97338%。前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 7.94%。取点覆盖已标注的可见边缘。视频整圈 60 方位均值为 86.80342%，距 90% 还有 3.20 个百分点。[逐点偏差](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/current-component-contours.json) [回环复测](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/visible-loop-edges.json)

用接触表的相机和 470 × 400 px 分辨率对照相应的原视频帧。接触表与视频参考掩膜平均 IoU 为 96.71%，v491 的同一 CAD 渲染对接触表为 90.92%、对视频帧为 89.33%。独立视频十方位的正式成绩按原相机和分辨率计算。[逐视角来源对照](../cad/drone-concept/comparison/v491-right-loop-refinement/matched-source-masks.json)

静态图 05 的纹理复核使用 18 个拟合点及 12 个留出点。留出点重投影误差中位数从 13.99 降至 0.99 px，v501 的该图诊断 IoU 为 82.52%，v491 为 82.55%。正式评分沿用已发布的固定相机。[相机复核](../cad/drone-concept/comparison/v491-right-loop-refinement/still-05-camera-audit/README.md) · [v501 对照](../cad/drone-concept/comparison/v501-small-pod-terminal/still-05-camera-audit/still-05-comparison.png)

参考曲面屏由实测平面屏替代，平面尺寸为 `210 × 160 × 2 mm`。原作内部和遮挡细节无法从参考资料确认，继续按外观假设记录，不把不可观察内容写成已验证结构。
