# v411 喷口叶片与根部接合

以 v410 为基线，按镜像约束调整喷口叶片及其附属件的位置，共 99 件。第 0、4、8 号叶片保留原来的根部接合面，在喷口局部轴向 95、95、95.25 mm 处与移动后的上段连接。三处实体闭合，和口环的搭接体积分别为 6.55、6.55、15.14 mm³。相邻主叶片相交体积合计从 113.38 降至 33.70 mm³，制造与运动间隙仍待验证。[逐件位移](petal-translations.json) · [根部读数](root-transitions.json) · [相邻叶片](neighbour-clearance.json)

| 固定参考组 | v410 平均 IoU | v411 平均 IoU |
| --- | ---: | ---: |
| 视频十方位 | 86.23077% | 86.20072% |
| 静态七图 | 82.67023% | 82.64520% |
| 接触表十格 | 90.07519% | 90.06087% |

第 60 帧喷口的最大偏差从投影屏宽的 6.18% 降至 4.53%，静态图 05 从 6.55% 降至 4.63%。既有 17 组部件采样均在 5% 以内。该测量从参考标注点单向量至可见 CAD 边缘，覆盖前罩、内衬、翼板和喷口的指定视角。第 48 至 72 帧的 47 个跟踪点平均误差从 4.51 增至 5.40 px。发布此版依据为两组喷口误差下降且根部恢复搭接。三组整机平均 IoU 均略降。[部件采样](visible-components.json) · [相邻帧跟踪](tracked-edges.json)

从保存的 v411 FCStd 和 concept-manifest.json 用 export_saved_drone_meshes.py 重建网格，再用各组 cameras.json、render_drone_concept.py 和 compare_drone_reference.py 复现叠加与轮廓评分。沿用四支柱排除规则，实测平面屏为 210 × 160 × 2 mm，可视区 200 × 150 mm。参考曲面和遮挡后的细节仍属于外观近似。原生四方位核对 697 个可见对象、72 种颜色，独立读回 v411 STEP 得到 872 个闭合实体。[网格校验](mesh-archive.json) · [原生显示](native-display/native-display-verification.json) · [读回](readback-verification.json)

十方位中，第 150 帧整机 IoU 最低，为 81.91%。按全部帧汇总，落在填洞参考轮廓外且归属主喷口叶片的 CAD 像素有 32,371 个，前罩内衬 12,032 个，下喷口肋 11,843 个。黑色材料与背景在部分方位难以区分，保留原掩膜和正式评分。差异总图以粉色标出外侧多出部分，橙色标出封闭暗区内多出部分，青色标出参考中有而 CAD 缺少的部分。[逐方位归因](boundary-regions.json) · [差异总图](boundary-regions-board.png) · [视频](video-comparison/comparison-board.png) · [静态](stills-comparison/comparison-board.png) · [接触表](sheet-comparison/comparison-board.png)

## 第 150 帧前部侧壳试作

两侧前壳及两块连接板沿 X 轴向中心收窄 1.5% 后，第 150 帧 IoU 仍为 81.90728%。视频均值降至 86.19705%，静态七图均值相同，接触表均值升至 90.06244%。保留 v411，后续复核该视角的下部回环、喷口边缘及相邻结构遮挡。[逐方位结果](cheek-contraction.json)

v412 发布后，v411 基线保留原始标注、逐件位移、模型哈希、原生显示记录、逐方位评分和三组总图。
