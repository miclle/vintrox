# v485 底部小喷口姿态

沿用 v484 的保存模型和相机，以视频六个方位的口环标注拟合两侧小喷口姿态。右侧平移约 (−0.04, −3.00, +0.97) mm，绕小喷口根部旋转约 4.10°，左侧镜像处理。共移动 120 个保存对象。前罩、翼板、喷口叶片、底部回环、四根支柱、外挂筒、屏幕侧控件和格栅均保留。

| 固定参考 | v484 | 视频拟合 v485 | 视频与静态联合拟合 |
| --- | ---: | ---: | ---: |
| 视频十方位 | 86.81139% | 86.81433% | 86.80241% |
| 静态七图 | 82.95864% | 82.97036% | 82.94016% |
| 接触表十格 | 90.90789% | 90.90841% | 90.91073% |

前罩、翼板和喷口叶片的 17 组、140 个取点全部在投影屏宽 5% 内，最大偏差为 4.83%。底部回环 6 组中有 5 组达标。第 60 帧左回环在 (651, 693) 的偏差从 17.03 px 降至 14.14 px，即屏宽的 7.94%。v484 的邻帧深度证据提示该参考点可能属于小喷口，原标注仍计入。视频整圈 IoU 距 90% 还有 3.19 个百分点。[部件轮廓](current-component-contours.json) · [回环逐点结果](visible-loop-edges.json) · [视频叠加](video-comparison/comparison-board.png) · [静态叠加](stills-comparison/comparison-board.png) · [接触表叠加](sheet-comparison/comparison-board.png)

独立保存读回确认 667 个可见对象、888 个有效闭合实体，无新增高级几何错误。与支柱、回环的交叠体积为零。小喷口壳体与腹板原有搭接保留，单侧搭接由约 524 mm³ 增至约 730 mm³。搭接用于外观定位，仍需实物装配验证。原生 FreeCAD 和彩色 STEP 均确认 74 种颜色，STEP 逐实体配对通过。实测平面屏为 210 × 160 × 2 mm。参考曲面屏、暗部和遮挡仍限制外观判断。[原生显示](native-display/native-display-verification.json) · [彩色 STEP 预览](step-isometric.png) · [几何读回](readback-verification.json) · [回环干涉检查](loop-clashes.json)

使用 `tools/experiment_drone_small_pod_pose.py` 对 v484 保存模型施加 `candidate-check.json` 内的平移和旋转向量，使用 `tools/restore_candidate_display.py` 恢复保存显示资源，然后重新导出 CAD 网格。相机沿用 v484。联合拟合候选保留参数、保存读回和三组对照。[拟合报告](pose-fit.json) · [复现流程](../../../../docs/drone-overlay-comparison.md)

第 60 帧的 5% 容差圆内仍有 18 条射线穿过左回环，这些射线均先遇到小喷口壳体。参考点中心的首个 CAD 命中深度约为 1099.79 mm。该遮挡复测沿用 v484 的参考标注与相机。[v485 像素射线](loop-occlusion-neighborhoods.json) · [v484 邻帧深度](../v484-petal-profile-repair/loop-reference-depth.json)

使用 `tools/fit_drone_small_pod_pose.py` 计算两组姿态，输入 `--package` 为 v484 比较包，`--observations` 为 `v407-lower-pod-rim/joint-projection.json`。已复算并核对两组参数与逐点估计。

从发布的 FCStd 重新导出网格，SHA-256 与交付清单一致。使用原参考素材和固定相机重渲染 27 个视角后，逐视角的前景像素数、IoU 和边缘距离均与归档一致。[复现记录](reproduction-check.json)
