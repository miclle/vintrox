# v447 翼板内侧纵脊

左右翼板纵脊沿各自朝向机身的端面法向延伸 2 mm。左侧新增部分依红白条纹裁切。裁切后逐件复核，大于 0.01 mm³ 的交叠与 v446 相同。第 120 帧画面左右翼缘的平均偏差由 5.81、7.08 px 降至 2.03、3.04 px。第 124 帧左翼缘由 1.58 增至 2.71 px。[两版与参考图同尺度对照](../v446-antenna-tip/wing-spine-depth.jpg) · [几何改动与逐行取点](../v446-antenna-tip/wing-spine-depth.json)

沿既有相机轨道每 5 帧比较一次，并逐帧检查第 114–138 帧。两版合计完成 160 张真实 CAD 渲染。60 个等间隔视角中 21 个 IoU 提高、28 个持平、11 个下降，等权平均从 86.70646% 升至 86.71751%。第 124–126 帧连续下降，第 127–128 帧升高，第 129–138 帧均下降。加密取样只用于检查这段过渡。[80 个方位逐帧读数](wing-orbit.json)

| 固定参考组 | v446 平均轮廓 IoU | v447 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.78365% | 86.80953% |
| 静态七图 | 82.95483% | 82.95495% |
| 接触表十格 | 90.85911% | 90.90388% |

模型保留四根支柱、外挂筒、侧控件、格栅、210 × 160 × 2 mm 实测平面屏及 200 × 150 mm 可视区。235/236 个点、22/23 组满足 5% 投影屏宽容差。第 60 帧回环原标注误差为 17.03 px，当帧容差 8.91 px。曲面参考屏和受遮挡部件仍有还原限制。[视频](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png) · [部件](visible-components.json) · [回环](visible-loop-edges.json)

FCStd 与 STEP 独立读回各有 874 个闭合实体。彩色 STEP 读回核对了 11,227 个面、74 种颜色，FreeCAD 四个原生视角核对了 667 个可见对象。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [几何读回](readback-verification.json) · [颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [预览与转台](../../renders/render-manifest.json)
