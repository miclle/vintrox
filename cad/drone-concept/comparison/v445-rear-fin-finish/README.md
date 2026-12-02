# v445 后部散热鳍片

后部十五片散热鳍片的 FreeCAD 表面颜色为 RGB (34, 31, 28)，采用粗糙金属渲染。以每个可见鳍片边缘内缩一像素后的区域为样本，同一位置比较参考图与保存模型的渲染。视频第 90、120、150 帧的平均 RGB 绝对误差从 56.78 降到 44.23，静态图 04、05 从 53.54 降到 46.74。各视角等权，通道值范围为 0–255。原图的局部磨痕仍可见差异。[五视角对照](fin-comparison.jpg) · [参数与逐视角测量](fin-finish.json)

FCStd 与彩色 STEP 各读回 874 个闭合实体。STEP 导入后有 11,206 个面和 74 种颜色，FreeCAD 四视角核对了 667 个可见对象。[实体核验](readback-verification.json) · [STEP 颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [STEP 读回截图](step-isometric.png)

27 个固定视角重新渲染后，视频十方位、静态七图、接触表十格的平均轮廓 IoU 分别为 86.78365%、82.94761%、90.85911%。模型保留四根支柱、外挂筒、屏幕侧控件、格栅及 210 × 160 × 2 mm 平面屏。参考曲面屏与受遮挡结构仍限制还原精度。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [预览与转台](../../renders/render-manifest.json) · [复现方法](../../../../docs/drone-overlay-comparison.md)

主要部件 235/236 个点、22/23 组满足 5% 屏宽容差。第 60 帧左回环的原标注 (651, 693) 到可见边缘为 17.03 px，容差为 8.91 px。相邻 17 帧的纹理跟踪支持该点属于小喷口。[分组测量](visible-components.json) · [超差点](loop-outlier-rays.json) · [参考视频跟踪](../v444-right-knob-finish/loop-source-track.png)

## 左回环下缘的独立复测

第 60 帧原标注来自 `tools/fit_drone_loop_boundaries.py` 的手工边缘取点。另在第 52、56、60、64、68 帧的可见底弧各取 21 列，按原图最大 RGB 通道超过 8 的最低像素定位外缘，并记录阈值 4、12、18 的读数。v445 在这 105 列的平均竖直偏差为 2.43 px。将左回环最低点再下移 1 mm 后，保存模型的平均竖直偏差降至 0.90 px。第 60 帧原有超差点 (651, 693) 仍距回环可见边缘 17.03 px。

试作的整机平均轮廓 IoU 分别为视频 86.78744%、静态图 82.92966%、接触表 90.86411%。六张有轮廓变化的静态图评分均下降。静态图 01 改变的 78 个像素在阈值 8 下全部偏离参考，静态图 05 改善 19 个、偏离 68 个。正式版保留 v445 的底弧高度。图中每行依次为原图、v445 和试作，青点标示原图下缘，橙点标示 CAD 下缘。[五帧局部对照](lower-arc-trial.png) · [各列像点、阈值与评分](lower-arc-trial.json)

发布 v446 后，本目录保留 v445 的比较总图、相机、评分、原生显示和局部试作记录。最新 CAD、STEP、逐视角叠加及转台见 [v446 比较包](../v446-antenna-tip/README.md)。
