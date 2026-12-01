# v421 后部两侧红灯

第 180 帧中，红灯外缘与 v420 投影之间有一片连续的缺口，共 386 px。左右灯体从原底座向外、向后和向上渐移，调整末端半径，重建六个环箍和两个半球透镜。两侧灯体与底座、环箍及透镜的十项间隙均为 0 mm。[几何参数与接触检查](beacon-joints.json) · [五组位移预筛](beacon-screen.json)

读回 FCStd 并按原相机重新渲染后，该缺口补回 180 px。第 180 帧全图补回 195 px，新增超出参考轮廓的像素 35 个。下图保留参考原图、两版模型的同位置裁剪，以及剩余缺口（蓝）和本轮补回区域（黄）。[红灯局部对照](beacon-crops.png) · [十帧像素计数](beacon-regions.json)

| 固定参考组 | v420 平均 IoU | v421 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.38202% | 86.40975% |
| 静态七图 | 82.76728% | 82.76785% |
| 接触表十格 | 90.36535% | 90.40175% |

23 组既有部件观测中，21 组的最大偏差在投影屏宽的 5% 以内。第 60 帧左回环为 13.58%，第 180 帧右回环为 6.92%。两组均保留全部历史标注。实测平面屏与参考曲面屏的差异、暗部和遮挡限制了外观比对。[回环](visible-loop-edges.json) · [其他部件](visible-components.json) · [相邻帧喷口跟踪](tracked-edges.json)

模型保留四根支柱、外挂筒、屏幕侧控件和格栅。FreeCAD 原生显示检查覆盖四个视角、697 个可见对象和 72 种颜色。STEP 独立读回得到 872 个闭合实体。v421 FCStd · v421 STEP · [读回验证](readback-verification.json) · [原生显示](native-display/native-display-verification.json)

从保存的 FCStd 和 concept-manifest.json 运行 export_saved_drone_meshes.py。沿三组 cameras.json 运行 render_drone_concept.py 和 compare_drone_reference.py，重建各方位的真实 CAD 渲染、半透明叠加和差异图。整机评分沿用四支柱排除规则。[视频十方位](video-comparison/comparison-board.png) · [静态七图](stills-comparison/comparison-board.png) · [接触表十格](sheet-comparison/comparison-board.png)

v422 发布后，v421 保留读回报告、模型哈希、相机、三组总图、逐方位评分和局部试作记录。
