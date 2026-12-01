# v415 提手安装位置

提手双臂、握把、端箍、装饰和十道包带共 23 件，沿世界 Y 轴平移 −2 mm。两臂与侧壳的搭接体积各从 48.20 降至 46.38 mm³。两臂投影与既有轮廓标注之间的最大距离，在第 180 帧从 7.00 降至 3.75 px，在第 60 帧从 3.70 增至 6.34 px。两处均低于该帧投影屏宽的 5%。提手臂的数据来自凸轮廓投影，单独列出，不并入已有的 23 组可见边缘测量。[18 个总成姿态的预筛结果](pose-screen.json) · [提手臂测量](arm-profiles.json) · [变换和接合体积](handle-mount.json)

| 固定参考组 | v414 平均 IoU | v415 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.26141% | 86.34409% |
| 静态七图 | 82.72417% | 82.75543% |
| 接触表十格 | 90.16787% | 90.26678% |

视频整圈距 90% 还差 3.66 个百分点。前罩、内衬、喷口和翼板的 17 组既有观测均在 5% 以内，六组回环中第 150 帧达标，共 18/23 组。回环最大偏差为第 60 帧的 14.60%。实测平面屏、四根支柱、外挂筒、侧控件与格栅均保留。参考屏曲率、暗部和不可见结构仍限制对照解读。[部件边缘](visible-components.json) · [回环](visible-loop-edges.png) · [喷口跟踪点](tracked-edges.json)

用 export_saved_drone_meshes.py 从 FCStd 和 concept-manifest.json 生成网格，再用 render_drone_concept.py 与 compare_drone_reference.py 读取各组 cameras.json，可复现渲染、50% 透明叠加和差异图。评分沿用支柱排除规则。独立读回 872 个闭合 STEP 实体，FreeCAD 四个原生方位显示 697 个可见对象与 72 种颜色。提手承力仍待实物验证。v415 FCStd · v415 STEP · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v416 发布后，v415 保留读回报告、模型哈希、相机、三组总图、逐方位评分和局部试作记录。
