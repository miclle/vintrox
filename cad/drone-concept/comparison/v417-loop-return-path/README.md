# v417 底部回环回转路径

在 v416 的保存网格和固定相机上计算周边零件的可见深度，筛选两条镜像回环九个中间控制点的位置。原始拟合在放样曲面产生自相交，按 70% 位移重建后，两侧均通过 FreeCAD 实体检查。控制点、端头、40 个法向圆截面及半径函数可在清单中复查。四个端头与腹板搭接 163.81 至 262.43 mm³，两环与 13 件支撑的 26 项相交体积均为零。[位移与筛选](local-loop-study.json) · [实体接合](loop-joints.json)

第 90 帧左环的最大偏差从 6.81% 降至 4.91%，第 120 帧左右两环和第 150 帧右环继续达标。第 60 帧左环和第 180 帧右环分别为 13.90% 和 8.46%。前罩、内衬、翼板和喷口的 17 组测量仍达标，共 21/23 组在投影屏宽的 5% 以内。保留了所有历史标注。相邻帧喷口 47 点均值为 5.23 px。[回环读数](visible-loop-edges.json) · [叠加](visible-loop-edges.png) · [其他部件](visible-components.json) · [跟踪点](tracked-edges.json)

| 固定参考组 | v416 平均 IoU | v417 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.34261% | 86.34120% |
| 静态七图 | 82.76000% | 82.76290% |
| 接触表十格 | 90.27470% | 90.27635% |

采用该路径后多一组回环达标，视频平均 IoU 下降约 0.0014 个百分点。用 export_saved_drone_meshes.py 从 FCStd 和 concept-manifest.json 重建网格，再按各组 cameras.json 调用 render_drone_concept.py 和 compare_drone_reference.py，可还原完整渲染、半透明叠加与差异。评分沿用既定四支柱排除规则。实测平面屏、外挂筒、侧控件、格栅和四根支柱均保留。参考屏曲率、暗部与遮挡仍限制对照。独立读回 872 个闭合 STEP 实体，四个原生方位确认 697 个可见对象和 72 种颜色，实物承力待测。v417 FCStd · v417 STEP · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v418 发布后，v417 保留读回报告、模型哈希、相机、三组总图、逐方位评分和局部试作记录。
