# v446 天线上端

静态图 02 和补充近景中的天线都穿出画面上沿，v445 在第 11 行出现端面。v446 从原天线末端延续截面并弯向后方。静态图 02 第 0 行的参考边界为 x = 217–236 px，直线延长试作为 231–243 px，弯曲端段为 215–239 px。近景的对应范围分别为 182–200、195–207、179–203 px。这两张图取景相近。完整杆长和末端形状超出画面，模型的终点为外观推定。[上排静态图 02、下排补充近景；各行从左到右为参考、v445、v446](antenna-tip.png) · [截面参数与逐行测量](antenna-tip.json)

视频十方位、静态七图和接触表十格均用原相机重新渲染。静态七图的平均轮廓 IoU 从 82.94761% 升至 82.95483%。视频为 86.78365%，接触表为 90.85911%。235/236 个点、22/23 组满足 5% 投影屏宽容差。第 60 帧的回环原标注误差 17.03 px，当帧容差 8.91 px。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [逐组评分](visible-components.json) · [回环取点](visible-loop-edges.json)

FCStd 与彩色 STEP 各读回 874 个闭合实体，STEP 导入后有 11,207 个面和 74 种颜色。FreeCAD 四视角读回核对了 667 个可见对象。保留四根支柱、外挂筒、侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [实体核验](readback-verification.json) · [STEP 颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [STEP 读回截图](step-isometric.png) · [预览与转台](../../renders/render-manifest.json)
