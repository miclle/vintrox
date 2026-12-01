# v416 底部回环前段

第 60 帧的原标注 (622, 739) 落在 v415 轮廓外，与可见左环相距 19.80 px。再往上两个外缘点分别投到下部小喷口的口环与壳体。沿固定相机射线检查保存网格，将这段误差定位到回环前半段。调整其中四个路径控制点，用 40 个法向圆截面放样，并将左侧实体镜像到右侧。保留两端定位、原有截面半径函数和全部历史标注。[逐点射线、控制点与筛选结果](local-loop-study.json)

首版改善了第 120 帧的两组读数，但第 180 帧右环的偏差增至 13.08%。随后用固定部件的深度和回环的可见边界筛选控制点组合，再从保存的 FCStd 完整渲染。第 120 帧右环从 8.14% 降至 4.38%，左环从 7.25% 降至 4.70%。第 150 帧右环从 2.95% 降至 2.26%。第 60、90、180 帧仍超差，分别为 13.94%、6.81%、8.94%。四个端头与腹板搭接 164.98 至 233.90 mm³，两环与 13 件支撑的 26 项相交体积均为零。[CAD 接合](loop-joints.json) · [逐帧边缘](visible-loop-edges.json) · [回环对照](visible-loop-edges.png)

| 固定参考组 | v415 平均 IoU | v416 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.34409% | 86.34261% |
| 静态七图 | 82.75543% | 82.76000% |
| 接触表十格 | 90.26678% | 90.27470% |

采用 v416 是因为新增两组部件轮廓达标，视频平均 IoU 下降了 0.00148 个百分点。原有 17 组前罩、内衬、翼板和喷口观测均在 5% 以内，加上回环共 20/23 组达标。第 48 至 72 帧的 47 个喷口跟踪点平均误差为 5.23 px。[部件观测](visible-components.json) · [喷口跟踪](tracked-edges.json)

实测平面屏、四根支柱、单侧外挂筒、侧控件和格栅均保留。参考屏曲率和不可见结构仍限制对照。用 export_saved_drone_meshes.py 读入 FCStd 和 concept-manifest.json，再按各组 cameras.json 运行 render_drone_concept.py 和 compare_drone_reference.py，可重建渲染、50% 透明叠加和轮廓差异。主评分采用既定支柱排除规则。独立读回 872 个闭合 STEP 实体，FreeCAD 四个原生方位核验 697 个可见对象和 72 种颜色，承力和装配仍待实物验证。v416 FCStd · v416 STEP · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

v417 发布后，v416 保留读回报告、模型哈希、相机、三组总图、逐方位评分和局部试作记录。
