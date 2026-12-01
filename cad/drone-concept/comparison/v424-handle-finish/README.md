# v424 提手两臂的金属反光

参考视频中的提手臂在侧视时呈灰色。v423 在第 30 帧投影过暗，第 60 帧同一区域则偏亮。v424 为两侧臂板和外侧嵌面采用已有的铸造金属渲染材质，金属度从 0.75 调至 0.60，粗糙度从 0.30 调至 0.48。四件使用原有 FreeCAD 显示色。材质参数用于匹配参考外观，实物表面处理待定。[参考与两版模型同位置对照](handle-comparison.jpg)

在提手臂和嵌面的可见投影内向内收缩 3 px，逐像素比较渲染与参考的 RGB 三通道绝对差，再对各方位取算术平均。视频十方位均值由 47.15 降至 39.54（通道范围 0 至 255）。七个方位改善，第 90、150、270 帧误差增大。六张非线框静态图各自的误差均降低。光照与相机配准仍影响读数。[逐视角测量](handle-finish.json)

| 固定参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频 | 10 | 86.57339% |
| 静态图 | 7 | 82.87043% |
| 接触表 | 10 | 90.58018% |

用保存后的 FCStd 重新渲染所有方位。23 组部件观测中有 21 组达到投影屏宽 5% 的要求。第 60 帧左回环为 13.58%，第 180 帧右回环为 6.92%。保留全部历史观测及固定相机。四根支柱、实测平面屏、屏幕侧控件、格栅及左侧外挂筒均保留。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [回环复测](visible-loop-edges.json) · [其余部件](visible-components.json) · [v423 回环试作](../v423-utility-barrel/README.md)

FCStd 中四个对象的渲染材质属性发生变化。几何数据与上一版逐字节一致，继续使用同一 STEP。独立读回得到 872 个闭合实体，原生 FreeCAD 四个视角核对 697 个可见对象和 72 种颜色。[原生显示](native-display/native-display-verification.json) · [独立读回](readback-verification.json) · [复现命令](../../../../docs/drone-overlay-comparison.md)

v425 发布后，本目录保留三组总图、固定相机和提手对比。v424 的完整快照见 Git 提交 `2faefa1`。
