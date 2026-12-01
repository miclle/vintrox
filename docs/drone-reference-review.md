# Drone 参考逐图评审

当前评审入口为 v435。模型以参考目录中的六张编号图片、补充近景、十视角接触表和 `video-cam.mp4` 进行固定相机比较。此前取消的外挂筒、屏幕侧控件和格栅已按最新要求保留，四根支柱继续保留。

## 当前证据

- [v435 正式比较包](../cad/drone-concept/comparison/v435-underbody-loop-contours/README.md)
- [视频十方位报告](../cad/drone-concept/comparison/v435-underbody-loop-contours/video-comparison/comparison-report.json)
- [静态七图报告](../cad/drone-concept/comparison/v435-underbody-loop-contours/stills-comparison/comparison-report.json)
- [接触表十格报告](../cad/drone-concept/comparison/v435-underbody-loop-contours/sheet-comparison/comparison-report.json)
- [参考输入索引](../cad/drone-concept/comparison/review-index.json)
- [复现方法](drone-overlay-comparison.md)

当前平均 IoU 为视频 86.62833%、静态图 82.78428%、接触表 90.72113%。这些数值用于外观轮廓迭代，不代表完全一致、可打印、可装配或实物验收。原有 17 组部件采样均在投影屏宽的 5% 以内。加上六组回环观测，共 21/23 组达标，视频整圈 IoU 距 90% 还差 3.37 个百分点。

参考曲面屏由实测平面屏替代，平面尺寸为 `210 × 160 × 2 mm`。原作内部和遮挡细节无法从参考资料确认，继续按外观假设记录，不把不可观察内容写成已验证结构。
