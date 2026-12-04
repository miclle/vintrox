# v502 提手端部

第 150、160 帧显示提手侧支臂的后缘伸出参考轮廓。以 v501 保存模型为基线，按同一斜面镜像裁切两侧支臂、嵌面和端箍。六个实体完成保存读回，无新增高级几何错误。支臂与握把每侧仍搭接约 6,556 mm³，原有 16 对接合的最小间隙一致。[三帧近景](handle-ends/handle-compare.png) · [取点记录](handle-ends/handle-edges.json) · [保存实体与接合](candidate-check.json)

以参考原图最大 RGB 通道大于 10 的像素定位外缘，第 150 帧的 12 条扫描线平均偏差由 11.92 px 降至 8.58 px，第 160 帧由 12.42 px 降至 8.25 px。第 170 帧有 3 条扫描线可比较，平均偏差为 12.33 px。试作保留握把芯和包带。端部圆角与参考仍有差异。[五方位对照](handle-ends/comparison-board.png)

| 固定参考 | v501 | v502 |
| --- | ---: | ---: |
| 视频十方位 | 86.85094% | 86.87527% |
| 静态七图 | 82.98762% | 83.00168% |
| 接触表十格 | 90.93034% | 90.96241% |
| 视频整圈六十方位 | 86.76078% | 86.79053% |

前罩、翼板和大喷口的 17 组、140 个取点均在投影屏宽 5% 内，最大偏差 4.83%。底部回环 6 组中 5 组达标。第 60 帧的左回环取点 (651, 693) 仍为 7.94%。v502 复算的 241 条像素射线中，穿过左回环的 18 条均先命中左小喷口外罩。该点与小喷口外罩的可见边界重合，邻帧估计的三维点距外罩 0.26–0.93 mm，距回环 53.25–55.23 mm。原取点继续纳入评分。[部件轮廓](current-component-contours.json) · [回环轮廓](visible-loop-edges.json) · [遮挡复核](loop-occlusion-neighborhoods.json) · [像点与保存实体距离](loop-point-attribution.json)

保留四根支柱、实测 210 × 160 × 2 mm 平面屏、外挂筒、屏幕侧控件和格栅。FreeCAD 核对了 667 个可见对象，彩色 STEP 核对了 888 个有效闭合实体和 74 种漫反射颜色。参考曲面屏、受遮挡细节和实际装配仍有限制。[几何读回](readback-verification.json) · [原生显示](native-display/v502-isometric.png) · [STEP 颜色](step-colors.json)

将仓库 `tools` 与 FreeCAD 库加入 `PYTHONPATH`，运行本包的 `rebuild.py`，依次传入 v501 的 `candidate.FCStd`、从该模型导出的网格和新输出目录。从保存模型独立导出的网格与试作网格哈希一致。沿用三个正式相机文件或本包整圈相机重建比较。用本包的 `verify.py` 读回实体，依次传入基线、候选 FCStd、候选 STEP 和报告路径。[视频十方位](video-comparison/comparison-board.png) · [静态七图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [整圈 60 方位](dense-video-audit/comparison-report.json) · [重建流程](../../../../docs/drone-overlay-comparison.md)

第 110、140 帧的叶片、回环和托壳投影接缝处另取 18 点复核邻帧深度。11 点通过窗口一致性筛选，最近的保存实体均属于大喷口叶片或其附件。[后侧端缘复核](dense-video-audit/nozzle-parallax/README.md)

独立从 v501 重建后，1,040 份 BRep 及形状映射、667 条网格对象记录和原生显示 XML 均一致。27 个固定参考视角的逐图指标与解码后的 RGBA 像素一致。[独立重建核对](reproduction-check.json)

按每个方位两个掩膜现有前景面积之比计算，视频整圈 60 方位的平均 IoU 上限为 89.68123%。该计算假设每个方位中较小掩膜完全落入较大掩膜。参考暗部和实际空隙仍需结合邻帧辨认。[逐方位面积](dense-video-audit/comparison-report.json)

用第 60、180 帧原有的 33 个侧视取点复核提手总成，支臂、嵌面、端箍和握把的可见边缘最大偏差均为 1.41 px，分别占投影屏宽的 0.79% 和 0.84%，两版结果一致。第 180 帧 (516, 163) 到单件右支臂的凸轮廓距离由 3.75 px 增至 15.08 px，至提手总成可见轮廓的距离仍为 1.41 px。端部裁切改变了该处的可见零件。[侧视近景](handle-ends/side-view-180.png) · [原取点复核](handle-ends/side-view-check.json)
