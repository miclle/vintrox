# v445 后部散热鳍片

后部十五片散热鳍片的 FreeCAD 表面颜色为 RGB (34, 31, 28)，采用粗糙金属渲染。以每个可见鳍片边缘内缩一像素后的区域为样本，同一位置比较参考图与保存模型的渲染。视频第 90、120、150 帧的平均 RGB 绝对误差从 56.78 降到 44.23，静态图 04、05 从 53.54 降到 46.74。各视角等权，通道值范围为 0–255。原图的局部磨痕仍可见差异。[五视角对照](fin-comparison.jpg) · [参数与逐视角测量](fin-finish.json)

FCStd 与彩色 STEP 各读回 874 个闭合实体。STEP 导入后有 11,206 个面和 74 种颜色，FreeCAD 四视角核对了 667 个可见对象。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [实体核验](readback-verification.json) · [STEP 颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [STEP 读回截图](step-isometric.png)

27 个固定视角重新渲染后，视频十方位、静态七图、接触表十格的平均轮廓 IoU 分别为 86.78365%、82.94761%、90.85911%。模型保留四根支柱、外挂筒、屏幕侧控件、格栅及 210 × 160 × 2 mm 平面屏。参考曲面屏与受遮挡结构仍限制还原精度。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [预览与转台](../../renders/render-manifest.json) · [复现方法](../../../../docs/drone-overlay-comparison.md)

主要部件 235/236 个点、22/23 组满足 5% 屏宽容差。第 60 帧左回环的原标注 (651, 693) 到可见边缘为 17.03 px，容差为 8.91 px。相邻 17 帧的纹理跟踪支持该点属于小喷口。[分组测量](visible-components.json) · [超差点](loop-outlier-rays.json) · [参考视频跟踪](../v444-right-knob-finish/loop-source-track.png)
