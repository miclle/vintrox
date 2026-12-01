# v434 屏幕罩内衬折边

从正面看，原视频的屏框上沿是一道暗缝。v433 的对象 ID 图显示，缝中露出一条亮色顶板。v434 将一条宽 192 mm 的折边并入原有屏幕罩内衬，遮住亮带。内衬读回为单个闭合实体，折边深度和截面依据可见外观推定。使用同一套相机、灯光和材质，将 v433 露出顶板的像素位置逐点对应到原图和新渲染。[三个方位的同尺度对照](screen-hood-return.jpg) · [截面与采样方法](screen-hood-return.json)

| 原视频帧 | 采样像素 | v433 平均亮度绝对误差 | v434 平均亮度绝对误差 |
| --- | ---: | ---: | ---: |
| 0 | 137 | 57.83 | 10.95 |
| 240 | 182 | 52.67 | 11.90 |
| 270 | 952 | 217.82 | 23.75 |

亮度以 8 位灰度计。保留实测平面屏（210 × 160 × 2 mm）、200 × 150 mm 可视区、四根支柱、外挂筒、屏幕侧控件和格栅。曲面屏边沿、暗部材料和被遮挡部位仍有复原限制。

| 固定参考 | v433 平均轮廓 IoU | v434 平均轮廓 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.71768% | 86.73355% |
| 静态七图 | 82.83975% | 82.84488% |
| 接触表十格 | 90.79109% | 90.80108% |

23 组部件采样中 21 组在投影屏宽 5% 以内。第 60 帧左回环为 9.59%，第 180 帧右回环为 6.92%。[部件采样](visible-components.json) · [回环采样](visible-loop-edges.json) · [视频叠加](video-comparison/comparison-board.png) · [静态图](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

保存模型与 STEP 独立读回为 872 个闭合实体。原生 FreeCAD 四视图核对了 697 个可见对象及 72 种颜色。[当前模型与 STEP](../v435-underbody-loop-contours/README.md) · [读回报告](readback-verification.json) · [原生显示](native-display/native-display-verification.json)
