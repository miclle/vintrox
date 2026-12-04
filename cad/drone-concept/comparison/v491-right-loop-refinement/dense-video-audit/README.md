# v491 视频整圈 60 方位复核

从原视频每隔 5 帧取一个方位，共 60 个方位。保留原十个标定相机及十个中间方位，其余视角按原轨道每帧 −1.2° 插值。按 v491 的保存几何、正式遮罩和评分规则重建。复算的 20 个既有方位逐图指标与归档一致。[固定相机](cameras.json) · [60 个方位逐图结果](comparison-report.json)

整圈平均 IoU 为 86.74111%。最低七个视角集中在第 140 至 170 帧，第 160 帧最低，为 82.12353%。该帧 CAD 独有前景 58,941 像素，其中 35,414 像素位于参考掩膜的封闭暗区。六个后侧方位中，右回环均为参考外部差异像素最多的单一 CAD 对象。封闭暗区中贡献最大的可见对象随方位从扬声器轴颈移到侧插座底座和状态面板。连续暗面、真实开口与遮挡需由参考近景共同判定。[第 160 帧叠加](orbit-160-comparison.png) · [后侧六方位归因图](rear-boundary-regions-board.png) · [归因计数](rear-boundary-regions.json)

复现方式沿用[保存模型渲染流程](../../../../../docs/drone-overlay-comparison.md)。将相机参数换成本目录的 `cameras.json` 即可生成 60 方位，对后侧六方位使用 `rear-cameras.json`。后侧归因使用同组相机渲染对象 ID，再运行 `tools/analyze_drone_boundary_regions.py`。
