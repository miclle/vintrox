# v437 后侧壳底与回环

第 180 帧中，参考机身的下缘比 v436 高约 9 px。参考标注 (411, 657) 周围纹理的邻帧运动对应约 1137–1139 mm 的光轴深度。按此深度反投影，距 v436 右回环表面约 0.15–1.01 mm。旧模型中壳底、底架和腹板遮住了这里。按参考侧边下缘调整这三件的左右对称截面，保留中央支承区、两侧回环和四根支柱。[原图、旧模型与对象 ID](baseline-occlusion.png) · [截面与曲面距离](underbody-relief.json)

| 固定相机 | v436 平均 IoU | v437 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.63893% | 86.67381% |
| 静态七图 | 82.77995% | 82.82502% |
| 接触表十格 | 90.72868% | 90.74514% |

第 180 帧右回环的最大偏差从投影屏宽的 5.82% 降至 3.78%。23 组部件观测有 22 组达到 5% 目标，96 个回环采样点中只剩第 60 帧的 (651, 693) 超差，偏差为 9.56%。该点的参考纹理更接近底部小喷口，仍计入原有验收。[回环](visible-loop-edges.json) · [其余部件](visible-components.json) · [射线](loop-outlier-rays.json) · [视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

FCStd 与 STEP 独立读回得到 872 个闭合实体。FreeCAD 四个原生视角核对了 697 个可见对象和 72 种颜色。主壳在 v436 和 v437 的高级布尔检查中均报告曲面边线问题，其余两件通过该项检查。壳底为外观推定，承力与打印装配仍待实测。模型保留单侧外挂筒、屏幕侧控件、格栅和实测 210 × 160 × 2 mm 平面屏，参考屏的曲率和不可见结构仍有限制。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [读回](readback-verification.json) · [原生显示](native-display/native-display-verification.json)
