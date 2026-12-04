# VINTROX Drone 外观迭代交接

当前正式模型为 v507。红翼后缘中段内收最多 0.75 mm。四个方位的 56 个口沿取点均在屏宽 5% 以内。视频十方位、静态七图和接触表十格的平均轮廓 IoU 分别为 86.88696%、83.00680% 和 90.97338%。前罩、翼板和大喷口叶片 17 组取点的最大偏差为投影屏宽的 4.83%。第 60 帧左回环仍有一处 7.94% 超差，其像点落在左小喷口外罩边缘。v507 的 18 条穿过回环的邻域射线全部先遇到外罩。第 60 帧其余 17 个原取点的最大偏差为 4.80%。[正式比较包](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/README.md) · [第 60 帧归属复核](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/left-loop-frame60/README.md)

整圈 60 方位均值为 86.80342%，第 160 帧最低，为 82.21810%。第 150、160 帧的提手端部横向边缘偏差分别降至 8.58 px 和 8.25 px。第 110、140 帧对大喷口端缘的邻帧复测中，11 个稳定取点的最近实体均属于大喷口叶片或其附件，轴向偏差方向随取点变化。按现有前景面积计算，60 个方位的平均 IoU 上限为 89.70%。[60 方位评分](../cad/drone-concept/comparison/v507-red-wing-trailing-edge/dense-video-audit/comparison-report.json) · [后侧端缘复核](../cad/drone-concept/comparison/v502-handle-end-profile/dense-video-audit/nozzle-parallax/README.md)

v486 右回环沿 X 缩至 92% 后，第 150 帧右回环最大偏差为 1.55%，第 120 帧为 4.00%。独立重建已复现 27 个正式比较视角，另十个视频中间方位的均值从 86.68578% 升至 86.69489%。前罩 R5 圆角、提手内收 1° 和四组叶片缩窄 2% 的试作已归档，后一项使部件达标组数跌至 13/17。[复现](../cad/drone-concept/comparison/v486-right-loop-width/reproduction-check.json) · [叶片试作](../cad/drone-concept/comparison/v489-petal-width-study/README.md)

第 135、150、165 帧近景确认侧圆环和格栅有可见暗面。左回环缩窄与抬高试作均未改善第 60 帧超差。后侧五方位已保存同位置裁图、对象 ID 归因及候选对照。[v490 试作](../cad/drone-concept/comparison/v490-left-loop-width-study/README.md)

v456 前罩横向比例 0.98 候选已完成三组固定相机复测。静态七图升至 83.05612%，视频十方位降至 86.83884%，接触表十格降至 90.86666%，保留为拒绝研究包，正式模型保持 v455。[v456 研究包](../cad/drone-concept/comparison/v456-front-brow-x0p98-study/README.md)

v457 内衬后移 1 mm 候选以及 v458/v459 喷口叶片组合比例 0.88、0.89 候选均已保存读回并完成三组固定相机复测。v458 和 v459 改善视频、静态图但接触表回退，正式模型继续保持 v455。[v457](../cad/drone-concept/comparison/v457-liner-setback1mm-study/README.md) · [v458](../cad/drone-concept/comparison/v458-combined-petal088-study/README.md) · [v459](../cad/drone-concept/comparison/v459-combined-petal089-study/README.md)

最新叶片复测保存了三组固定相机对照。完整恢复 v449 叶片后，17 组既定取点的最大偏差降到 4.83%。第 8 号叶片的高级自交检查和第 2 号叶片的导向件间隙限制了该方案的采用。[v483 研究包](../cad/drone-concept/comparison/v483-petal-profile-study/README.md)

## v407 迭代记录

历史基线 v407，两侧翼板轮心各有六块浅色标记，并保留四根支柱、外挂筒、屏幕侧控件和格栅。视频十方位、静态七图和拼图十格平均 IoU 分别为 86.21960%、82.67596% 和 90.07413%。FreeCAD 与 STEP 读回共 872 个有效闭合实体，原生窗口核对 697 个可见对象和 72 种颜色。[v407 正式记录](../cad/drone-concept/comparison/v407-wing-leading-edge/README.md)

以下 v407 试作采用该版的固定相机、真实 CAD 渲染、透明叠加和差异图。临时回环候选的 4.4 mm 与 3.8 mm 中段半径均低于 v407，喷口叶片 ±3° 刚性角度候选、第 7 号叶片末段全量/半量、第 8 号叶片末段和 v395 六片镜像姿态及其四片/两片子集候选也未通过整组指标，均未写回正式模型。第 8 号叶片末段最新评分为视频 86.21719%、静态 82.67363%、拼图 90.07660%，视频和静态均低于 v407。主要部件轮廓偏差 5% 与视频整圈 90% 目标仍待达成，物理验证仍未完成。

第 60 帧定位到第 5、6 号叶片端缘。将两片及其镜像对的末段沿轴向延长后，该帧最大误差降至 6.18%，静态图 05 的误差升至 7.47%。第 5 号叶片两视角的对应 CAD 边界相距 0.79 mm。径向外移试作在第 5、11 号本体出现曲面错误，仍需复核参考角点对应关系与端缘宽度。[逐图结果](../cad/drone-concept/comparison/v407-paired-petal-tips/screening.json)

十个视频方位共发现 407,204 个 CAD 多出的像素，其中 229,305 个落在参考掩膜的封闭暗区。其余区域按首个可见 CAD 零件归类，喷口叶片本体占 27,986 个像素、前罩内衬 12,032 个、下喷口肋 11,814 个。前罩内衬在第 0、240 帧最突出，需核对内衬与黑色背景的边界。[逐方位归因](../cad/drone-concept/comparison/v407-wing-leading-edge/boundary-regions.json)

重建脚本与输入已在当前交付包恢复。右翼两方位试作将第 180、210 帧的偏差分别降到 4.50%、5.68%，整圈 IoU 下降。下一轮需用其余方位核对翼根与翼尖，定位拟合样本以外的退步。[右翼测量](../cad/drone-concept/comparison/v407-wing-station-study/measurement.json)

翼根与叶片 −3° 的组合使视频均值升至 86.22335%，第 60 帧和静态图 05 的喷口局部偏差却增至 9.26% 和 8.85%。该组合留作比较，下一轮以相邻视频帧中可见折边的轨迹复核叶片对应关系。[组合测量](../cad/drone-concept/comparison/v407-wing-station-study/combined-measurement.json)

正式检查命令为 `python3 tools/verify_drone_current_delivery.py`。历史大 CAD 和重复比较目录已从发布快照清理，当前交付使用普通 Git，不依赖 GitHub LFS。

相邻七帧的 47 个折边观测已复核。单独旋转第 7、9 号镜像叶片使跟踪均值从 4.51 px 降至 4.23 px，静态图 05 的既有喷口最大误差升至屏宽的 11.02%。静态图 05 的 (139, 543) 在 v407 中距第 6 号边轨的可见轮廓 7.81 px。转动后该窄缝被遮挡，最近的家族轮廓移到第 6 号叶片本体，距离增至 23.77 px。[同尺度近景](../cad/drone-concept/comparison/v407-tracked-folds/still05-detail.png)[逐点结果](../cad/drone-concept/comparison/v407-tracked-folds/measurement.json)

底部小喷口壳口的六个视频方向均比 v407 更接近原图，静态图 03、05 对轴向位置提供了不同约束。右翼三方位试作在第 180、210 帧分别达到 4.76%、4.49%，第 120 帧整机 IoU 达到 84.01642%。这三组都参与拟合，整圈平均值仍低于 v407。下一轮应依据其余方位的实测轮廓确定翼板上端的横向位置与折面角度。[小喷口复测](../cad/drone-concept/comparison/v407-lower-pod-rim/joint-projection.json) · [右翼试作](../cad/drone-concept/comparison/v407-wing-station-study/three-view-wing.json)
