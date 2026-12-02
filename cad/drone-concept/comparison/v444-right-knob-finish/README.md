# v444 右侧旋钮

右侧锥形旋钮采用深色粗糙金属外观。FreeCAD 保存颜色为 RGB (48, 43, 40)。视频第 150、180、210、240、270 帧和静态图 03、04 的试作均比 v443 更接近参考配色。第 180、210 帧端面仍偏暗。[七视角试作](../v443-grip-core-ends/right-knob-material.png) · [参数和逐视角颜色误差](../v443-grip-core-ends/right-knob-material.json)

FCStd 与彩色 STEP 读回均有 874 个闭合实体，STEP 的 11,206 个面逐实体验证，共 74 种颜色。FreeCAD 原生四视角读回共 667 个可见对象。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [实体读回](readback-verification.json) · [颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [STEP 预览](step-isometric.png)

27 个固定视角重新渲染后，视频十方位、静态七图与接触表十格的平均轮廓 IoU 分别为 86.78365%、82.94761%、90.85911%。部件轮廓 22/23 组达标。第 60 帧的回环标注到可见边缘为 17.03 px，当帧容差 8.91 px。保留原参考、固定相机与既定的四支柱评分范围。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [部件](visible-components.json) · [超差点](loop-outlier-rays.json)

实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。曲面参考与遮挡结构仍限制外观还原精度。[预览与转台](../../renders/render-manifest.json) · [复现方法](../../../../docs/drone-overlay-comparison.md)

从保存的模型重建完整画幅后，五个视频视角的旋钮平均 RGB 绝对误差从 42.70 降至 30.24，两张静态图从 48.95 降至 34.28。各视角等权，采用相同可见旋钮像素。[逐视角复测](right-knob-readback.json)
