# v444 右侧旋钮

右侧锥形旋钮采用深色粗糙金属外观。FreeCAD 保存颜色为 RGB (48, 43, 40)。视频第 150、180、210、240、270 帧和静态图 03、04 的试作均比 v443 更接近参考配色。第 180、210 帧端面仍偏暗。[七视角试作](../v443-grip-core-ends/right-knob-material.png) · [参数和逐视角颜色误差](../v443-grip-core-ends/right-knob-material.json)

FCStd 与彩色 STEP 读回均有 874 个闭合实体，STEP 的 11,206 个面逐实体验证，共 74 种颜色。FreeCAD 原生四视角读回共 667 个可见对象。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [实体读回](readback-verification.json) · [颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [STEP 预览](step-isometric.png)

27 个固定视角重新渲染后，视频十方位、静态七图与接触表十格的平均轮廓 IoU 分别为 86.78365%、82.94761%、90.85911%。部件轮廓 22/23 组达标。第 60 帧的回环标注到可见边缘为 17.03 px，当帧容差 8.91 px。保留原参考、固定相机与既定的四支柱评分范围。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [部件](visible-components.json) · [超差点](loop-outlier-rays.json)

实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。曲面参考与遮挡结构仍限制外观还原精度。[预览与转台](../../renders/render-manifest.json) · [复现方法](../../../../docs/drone-overlay-comparison.md)

从保存的模型重建完整画幅后，五个视频视角的旋钮平均 RGB 绝对误差从 42.70 降至 30.24，两张静态图从 48.95 降至 34.28。各视角等权，采用相同可见旋钮像素。[逐视角复测](right-knob-readback.json)

## 后视翼板内缘

视频第 120 帧中，两侧翼板与后壳之间的透空都比 v444 窄。试作沿左右翼筋朝机身的一面增加楔形截面，Z = 171 mm 处向内加厚 7 mm，Z = 346 mm 处加厚 1 mm，中间线性过渡。两根翼筋保存读回后各为一个闭合有效实体。沿同一组水平扫描线测量，第 120 帧画面左、右翼内缘的平均偏差分别从 5.81、7.08 px 降至 4.29、2.33 px。

在原视频相邻帧复核，第 116 帧画面左侧的偏差从 9.17 降至 0.90 px，右侧从 3.33 增至 6.44 px。到第 124 帧，左侧从 1.19 增至 7.88 px，右侧从 9.00 降至 1.86 px。扫描线仅取三个亮度阈值给出相近边界、且试作改变了内缘的位置。27 个固定视角下，试作的视频、静态图和接触表平均轮廓 IoU 分别为 86.80604%、82.94510%、90.96104%。左翼筋与第一条红白条纹新增 16.80 mm³ 交叠，与第二条的交叠从 7.58 增至 15.28 mm³。依据相邻帧的边缘偏差和条纹交叠，正式版保留 v444 的翼筋。[后视五帧同尺度对照](wing-spine-trial.jpg) · [扫描线、相机、实体交叠与评分](wing-spine-trial.json)
