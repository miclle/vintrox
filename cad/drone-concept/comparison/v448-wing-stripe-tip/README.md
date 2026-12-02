# v448 红色翼板宽白纹

视频第 0、30、60 帧和静态图 01、02、05 中，红色翼板外侧的宽白纹一直延伸到面板边缘。v448 沿原白纹两条长边的方向延伸，在现有面板外表面裁切。保存读回后白纹与面板的间隙为 0 mm。窄白纹已到达面板边缘。

在固定相机下，比较两版由红色转为浅色、且绿色通道增加超过 45 的像素。第 30 帧的 320 个像素中，318 个在参考图中呈浅色；这些像素的 RGB 平均绝对误差从 163.40 降至 47.31。第 60 帧对应的 312 个像素中有 307 个在参考图中呈浅色，但渲染偏亮，色差从 58.72 升至 75.43。静态图 05 的同项色差由 86.67 降至 15.08。静态图 06 为线框图，九个变化像素的色差增大。静态图 02 与补充近景取景相近。[参考、v447、v448 原尺寸裁切](stripe-tip.jpg) · [逐视角颜色与几何测量](stripe-tip.json)

| 固定参考组 | v447 平均轮廓 IoU | v448 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.80953% | 86.80995% |
| 静态七图 | 82.95495% | 82.95537% |
| 接触表十格 | 90.90388% | 90.90438% |

235/236 个取点、22/23 组达到投影屏宽的 5% 容差。视频第 60 帧的回环标注偏差为 17.03 px，容差为 8.91 px。保留四根支柱、外挂筒、屏幕侧控件和格栅，实测平面屏为 210 × 160 × 2 mm，可视区为 200 × 150 mm。参考曲面屏和遮挡部位仍限制外观还原精度。[视频叠加](video-comparison/comparison-board.png) · [静态图叠加](stills-comparison/comparison-board.png) · [接触表叠加](sheet-comparison/comparison-board.png) · [主要部件](visible-components.json) · [回环](visible-loop-edges.json)

FCStd 和 STEP 各读回 874 个闭合实体。STEP 核对了 11,228 个面和 74 种颜色，FreeCAD 四个原生视角核对了 667 个可见对象。[几何读回](readback-verification.json) · [颜色](step-colors.json) · [原生显示](native-display/native-display-verification.json) · [v448 预览与转台](https://github.com/miclle/vintrox/tree/6478d930/cad/drone-concept/renders)

## 静态图 06 的线框暗面

在参考线框图上，手工沿两块翼板、后护甲、喷口罩和竖框的可辨认表面内侧取五个区域。沿用正式的参考前景掩膜和 CAD 透明度计算，整幅图共有 103,433 个像素落在 CAD 前景、参考掩膜背景。其中 18,068 个落在上述区域内，占 17.47%；红色翼板内占 12,391 个。图中青线为人工选区，橙红色标出区域内的差异像素。选区位置和面积影响这项计数，正式 IoU 继续按完整原图计算。[线框取区与暗面差异](wireframe-regions.jpg) · [取区坐标与逐区计数](wireframe-regions.json)

## 静态图 03 的提手与翼尖

在正式相机中，静态图 03 的提手上缘在 11 条固定竖线上平均低 24.18 px，两侧翼尖分别低 30、31 px。视频第 240、270 帧的同类边缘竖向偏差为 0–1 px。为判断能否据此升高提手和翼板，用静态图原图上的纹理特征匹配视频第 221–259 帧的 20 个视角，通过既有视频相机三角测量得到 97 个参考点。按图像区域分开，其中 57 个点用于估算静态相机位姿和焦距，其余 40 个点的重投影距离中位数由 6.94 px 降至 0.51 px，第 90 百分位由 26.21 px 降至 6.35 px。

同一保存模型在诊断相机下重新渲染后，这 11 列的提手上缘平均偏差为 0.18 px。参考屏幕四角使用曲面屏的平面近似，诊断相机下四角仍有约 4–11 px 竖向残差。此次结果支持保留现有提手和翼尖高度。正式评分沿用原有固定相机，诊断视角另行归档。[参考、正式相机与诊断相机](still-03-registration.jpg) · [纹理点、分区、相机与逐列测量](still-03-registration.json)

静态图 04 用同样的纹理法取得 19 个点，10 个用于拟合，9 个独立复核。九点重投影距离的中位数由 14.70 px 降至 0.99 px，第 90 百分位由 90.78 px 升至 91.72 px。后框右外缘 12 条扫描线上，正式相机下 CAD 边缘比参考向右 4–5 px，诊断相机下向左 5–6 px。这张图对圆角加厚方向的判断依赖相机配准，少量错误纹理匹配也会影响复核结果。[相机、匹配点及后框逐行坐标](still-04-registration.json)

在安装 OpenCV、NumPy、SciPy 和 Pillow 的 Python 环境中可以复现这两个相机诊断。记录使用 OpenCV 5.1.0。从仓库根目录运行以下命令，输出含纹理点、留出分区、逐点误差和 Blender 比较渲染器可读取的相机配置。

```sh
work=$(mktemp -d)
python3 tools/fit_drone_still_texture.py --view still-03 --output "$work/still-03"
python3 tools/fit_drone_still_texture.py --view still-04 --output "$work/still-04"
```

## 静态图 03 的纹理落点

从 40 个独立复核点中，取静态重投影误差 ≤ 2 px、视频重投影 RMS ≤ 1 px 的 32 个点。沿照片及每条轨迹首、中、末三个视频观察位置，对 v448 全部可见网格投射射线。29 个点的四条射线首先击中同一个零件。深度差为 CAD 首个交点到相机的距离减去参考纹理点沿射线的投影距离，负值表示 CAD 表面更靠近相机。这是按外观模型标定得到的相对量。[原图与点编号](still-03-surfaces.jpg) · [逐点射线记录](still-03-surfaces.json)

- 8 个点击中屏幕曲面罩，原图上这些纹理来自显示内容。罩面与显示内容处在不同深度，保留实测平面屏输入。
- 46、59 号落在右侧文字牌，四视角深度差的逐点中位数为 −2.63、−2.39 mm。60、81 号落在格栅衬底，对应 −2.63、−3.27 mm，原图上靠近格栅条边缘。后续几何试作需要区分孔边、衬底和标签表面。
- 69、82 号击中提手带，深度差约 −26、−25 mm，第 43 号同属提手区域，差值约 −0.88 mm。重复的缠带纹理会引入匹配歧义，现有点对整体平移提手的支持不足。

在 v448 提交 `6478d930` 的检出目录可复现射线记录。令 `MESH` 指向由本版 FCStd 导出的可见网格 JSON，其 SHA-256 见 [网格记录](mesh-archive.json)。

```sh
version=cad/drone-concept/comparison/v448-wing-stripe-tip
blender -b -noaudio --python-exit-code 1 -P tools/trace_drone_texture.py -- \
  --registration "$version/still-03-registration.json" \
  --orbit cad/drone-concept/comparison/cameras.json \
  --model "$version/candidate.FCStd" --meshes "$MESH" --output /tmp/still-03-surfaces.json
```
