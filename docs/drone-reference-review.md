# Drone 参考逐图评审

当前评审入口为 v484。模型以参考目录中的六张编号图片、补充近景、十视角接触表和 `video-cam.mp4` 进行固定相机比较。此前取消的外挂筒、屏幕侧控件和格栅已按最新要求保留，四根支柱继续保留。

## 当前证据

- [v484 正式比较包](../cad/drone-concept/comparison/v484-petal-profile-repair/README.md)
- [视频十方位报告](../cad/drone-concept/comparison/v484-petal-profile-repair/video-comparison/comparison-report.json)
- [静态七图报告](../cad/drone-concept/comparison/v484-petal-profile-repair/stills-comparison/comparison-report.json)
- [接触表十格报告](../cad/drone-concept/comparison/v484-petal-profile-repair/sheet-comparison/comparison-report.json)
- [参考输入索引](../cad/drone-concept/comparison/review-index.json)
- [复现方法](drone-overlay-comparison.md)

视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 86.81139%、82.95864% 和 90.90789%。前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 9.56%。取点覆盖已标注的可见边缘。视频整圈平均 IoU 距离 90% 还有 3.19 个百分点。[逐点偏差](../cad/drone-concept/comparison/v484-petal-profile-repair/current-component-contours.json) [回环复测](../cad/drone-concept/comparison/v484-petal-profile-repair/visible-loop-edges.json)

参考曲面屏由实测平面屏替代，平面尺寸为 `210 × 160 × 2 mm`。原作内部和遮挡细节无法从参考资料确认，继续按外观假设记录，不把不可观察内容写成已验证结构。
