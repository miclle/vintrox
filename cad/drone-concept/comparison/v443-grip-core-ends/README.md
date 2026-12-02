# v443 提手握把芯的两端

视频第 30、60、180 和 210 帧能看到提手支臂的斜向嵌面。v442 的握把芯穿过左右嵌面，每侧相交约 165 mm³，在条纹上方露出横向凸块。v443 沿两个嵌面各自的斜面裁切握把芯，保存读回后，芯体与每侧嵌面的最近距离为 1 mm，与每根支臂仍有约 6,811 mm³ 搭接。裁切深度依据嵌面位置确定，参考图片看不到内部连接。[四方位原图、v442 与 v443](trimmed-core.png) · [接合与图像测量](grip-end-checks.json)

按 v442 的可见握把芯像素比较同一位置的参考颜色，第 30、180、210 帧平均 RGB 通道绝对差分别从 62.54、76.45、75.87 降至 59.90、60.10、61.54。第 60 帧从 84.22 增至 84.67。两侧支臂表面横向凸块已消除，端箍形状、表面质感和包带仍与参考有差异。比较使用范围为 0–255 的通道值。

| 固定相机 | v442 平均轮廓 IoU | v443 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.78393% | 86.78365% |
| 静态七图 | 82.94786% | 82.94761% |
| 接触表十格 | 90.85922% | 90.85911% |

此次采用 v443 的依据是支臂表面的形状与实体接合。三组平均整机 IoU 均微降，最大降幅约 0.00028 个百分点。沿用原相机、参考掩膜和全部采样，主要部件仍有 22/23 组达到投影屏宽 5% 的目标。第 60 帧左回环标注 (651, 693) 的偏差为 17.03 px，占屏宽 9.56%。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [部件](visible-components.json) · [回环射线](loop-outlier-rays.json)

两种格式分别读回 874 个闭合实体，逐实体体积和的相对差为 0.0000415%。FreeCAD 四视角复核 667 个可见对象和 73 种颜色。模型保留四根支柱、外挂筒、侧控件、格栅和实测 210 × 160 × 2 mm 平面屏。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [预览与转台](../../renders/render-manifest.json) · [复现流程](../../../../docs/drone-overlay-comparison.md)
