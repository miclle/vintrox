# v506 右侧护壳下缘

将右侧护壳与桥接板的下缘从 Z = 61.8 mm 抬到 64.8 mm。第 160 帧七个参考点到两件可见轮廓的平均距离由 1.96 px 降至 1.14 px。第 180 帧七点均值为 1.89 px，两版一致。两件通过保存实体检查，12 条接合记录的最小间隙均为零。桥接板与主壳的搭接体积由约 2,269 降至 2,229 mm³。参考估深受遮挡影响，三毫米裁切是对照试作尺寸。[局部近景](right-cheek/lower-edge.png) · [逐点偏差](right-cheek/edge-measurements.json) · [保存实体及接合](candidate-check.json)

| 固定参考 | v505 | v506 |
| --- | ---: | ---: |
| 视频十方位 | 86.87438% | 86.87595% |
| 静态七图 | 83.00168% | 83.00168% |
| 接触表十格 | 90.96222% | 90.96425% |
| 视频整圈 60 方位 | 86.79022% | 86.79212% |

前罩、翼板和大喷口 140 点的最大偏差为投影屏宽的 4.83%，侧圆环口沿 56 点的最大偏差为 4.69%。历史左回环标注仍按 7.94% 计分，邻帧和遮挡证据指向小喷口外罩。四根支柱、屏幕侧控件、格栅、外挂筒和 210 × 160 × 2 mm 实测平面屏继续保留。参考曲面屏和遮挡部分仍限制比对。[部件轮廓](current-component-contours.json) · [口沿轮廓](side-lip/visible-lip.json) · [回环轮廓](visible-loop-edges.json) · [整圈](dense-video-audit/comparison-report.json)

FreeCAD 原生显示核对了 667 个可见对象。彩色 STEP 核对了 888 个有效闭合实体与 74 种漫反射颜色。从 v505 的保存 FCStd 运行本包的 `rebuild.py`，将仓库的 `tools` 与 FreeCAD 库加入 `PYTHONPATH`，传入 FCStd 和新输出目录。保存模型的网格独立导出两次，哈希一致。使用本包的 `verify.py` 核对独立 STEP 读回，传入基线、候选 FCStd、候选 STEP 和报告路径。[保存读回](readback-verification.json) · [原生显示](native-display/v506-isometric.png) · [STEP 颜色](step-colors.json) · [渲染流程](../../../../docs/drone-overlay-comparison.md)

独立从 v505 重建 v506 后，保存的几何、形状映射、原生显示 XML 和 667 条网格记录一致。27 个固定参考视角的逐图评分与解码后的 RGBA 像素一致。[独立重建核对](reproduction-check.json)

v507 发布后保留本版 FCStd、原始参考帧、相机、对照总图、评分及重建记录。旧 STEP 和重复逐视角图可从 v506 发布提交 `7c8392c` 取回。
