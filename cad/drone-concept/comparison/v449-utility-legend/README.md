# v449 右侧铭牌字距

第 180、210、240 帧中，参考铭牌首行黑色字母的末端更接近浅色底片的右端。按三行分别排列 v448 的 17 个黑色字母，在相邻字母间增加 1.05 mm，保留每行首字母、各字形和红色栏。首行末端与底片端面的距离由 6.44 mm 减至 1.19 mm。1.05 mm 为根据参考图选择的模型参数。对照图每行取同一固定相机、同一裁切区域，自左向右为视频、v448 和候选模型。[三个角度的铭牌对照](legend-comparison.png)

27 个固定视角重新渲染后，视频十方位、静态七图和接触表十格平均轮廓 IoU 为 86.80995%、82.95537% 和 90.90438%。FCStd 与彩色 STEP 各读回 874 个闭合实体。STEP 共有 11,228 个面、74 种颜色，重新导入后对应实体质心最大偏差为 0.00631 mm。

四个 FreeCAD 原生视角均读回 667 个可见对象。正式部件测量中，235/236 个点、22/23 组满足投影屏宽的 5% 容差。第 60 帧左回环标注偏差 17.03 px，容差 8.91 px。保留实测平面屏、四根支柱、外挂筒、格栅和侧控件。

[视频叠加](video-comparison/comparison-board.png) · [静态图叠加](stills-comparison/comparison-board.png) · [接触表叠加](sheet-comparison/comparison-board.png) · [部件测量](visible-components.json) · [回环](visible-loop-edges.json) · [FCStd](candidate.FCStd) · [STEP](candidate.step) · [颜色](step-colors.json) · [预览与转台](../../renders/render-manifest.json)
