# v448 红色翼板宽白纹

视频第 0、30、60 帧和静态图 01、02、05 中，红色翼板外侧的宽白纹一直延伸到面板边缘。v448 沿原白纹两条长边的方向延伸，在现有面板外表面裁切。保存读回后白纹与面板的间隙为 0 mm。窄白纹已到达面板边缘。

在固定相机下，比较两版由红色转为浅色、且绿色通道增加超过 45 的像素。第 30 帧的 320 个像素中，318 个在参考图中呈浅色；这些像素的 RGB 平均绝对误差从 163.40 降至 47.31。第 60 帧对应的 312 个像素中有 307 个在参考图中呈浅色，但渲染偏亮，色差从 58.72 升至 75.43。静态图 05 的同项色差由 86.67 降至 15.08。静态图 06 为线框图，九个变化像素的色差增大。静态图 02 与补充近景取景相近。[参考、v447、v448 原尺寸裁切](stripe-tip.jpg) · [逐视角颜色与几何测量](stripe-tip.json)

| 固定参考组 | v447 平均轮廓 IoU | v448 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.80953% | 86.80995% |
| 静态七图 | 82.95495% | 82.95537% |
| 接触表十格 | 90.90388% | 90.90438% |

235/236 个取点、22/23 组达到投影屏宽的 5% 容差。视频第 60 帧的回环标注偏差为 17.03 px，容差为 8.91 px。保留四根支柱、外挂筒、屏幕侧控件和格栅，实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。参考曲面屏和遮挡部位仍限制外观还原精度。[视频叠加](video-comparison/comparison-board.png) · [静态图叠加](stills-comparison/comparison-board.png) · [接触表叠加](sheet-comparison/comparison-board.png) · [主要部件](visible-components.json) · [回环](visible-loop-edges.json)

FCStd 和 STEP 各读回 874 个闭合实体。STEP 核对了 11,228 个面和 74 种颜色，FreeCAD 四个原生视角核对了 667 个可见对象。[FCStd](candidate.FCStd) · [STEP](candidate.step) · [几何读回](readback-verification.json) · [颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [预览与转台](../../renders/render-manifest.json)
