# v432 底部小喷口位置与角度

参考视频第 60 帧中，金色小喷口遮住了左回环的一部分。以该帧的 9 个外缘点和六个方位的口环标注共同约束姿态，镜像移动两侧小喷口总成的 152 个对象。左侧以口环中心为支点，平移约 (−1.48, −1.73, −0.21) mm，旋转向量约 (2.86, −9.35, −3.97)°。两侧回环、四根支柱、实测平面屏和相机沿用 v431。屏幕曲率和背面不可见细节仍受参考资料限制。[参数](pose-fit.json) · [实体与配合检查](pod-check.json)

第 60 帧沿原图 9 条水平扫描线测量外缘，平均绝对偏差从 8.00 px 降至 2.22 px。六个方位的可见口环最大偏差均下降，逐点坐标见测量记录。对照裁图中青线为同一组参考标注，红线为 CAD 边缘。[裁图](pod-boundary.png) · [六方位测量](pod-measurements.json)

沿用全部历史观测后，第 60 帧左回环最大偏差由投影屏宽的 13.50% 降至 9.59%，第 180 帧右回环仍为 6.92%。这两项超出 5% 目标，其余 21 项达标。本轮改善来自小喷口位置变化后露出的回环边界。[回环](visible-loop-edges.json) · [射线归因](loop-outlier-rays.json) · [相邻轨道检查](orbit-mask-check.json) · [其他部件](visible-components.json)

| 固定参考 | v431 平均轮廓 IoU | v432 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.69885% | 86.71685% |
| 静态七图 | 82.81764% | 82.83793% |
| 接触表十格 | 90.76997% | 90.78724% |

第 150 帧的整机 IoU 为 82.37%，是十个视频方位中最低的一帧。逐图得分、固定相机、透明叠加与轮廓差异保存在相应报告目录。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

保存后独立读回得到 872 个闭合 STEP 实体。FreeCAD 原生四视角显示 697 个可见对象、72 种颜色。左右回环与小喷口、支柱之间的实体相交体积均在检查容差内。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [保存读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [回环检查](loop-clashes.json) · [复现流程](../../../../docs/drone-overlay-comparison.md)
