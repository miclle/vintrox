# v500 左侧方向盘内收试作

静态图 05 的留出纹理点在四个方位均首先命中左侧方向盘，v491 的深度残差中位数为 −5.32 mm。试作将左侧方向盘、红色按钮和四个箭头向内移动 1 mm，切除底座伸过原安装面的部分。底座厚度由 4 mm 减至 3 mm，与护壳的接触面积为 763.45 mm²，按钮及箭头与盘面间隙为零。六个对象均通过保存读回、高级几何和闭合实体检查。[拟合点射线](../v491-right-loop-refinement/still-05-camera-audit/texture-surface-hits.json) · [几何读回](candidate-check.json) · [安装面检查](seat-areas.json)

| 固定参考 | v491 | v500 |
| --- | ---: | ---: |
| 视频十方位 | 86.82730% | 86.82861% |
| 静态七图 | 82.97915% | 82.97980% |
| 接触表十格 | 90.92383% | 90.92761% |

第 90 帧减少 64 个 CAD 前景像素，静态图 05 复核相机下的整机 IoU 同为 82.54743%。第 55 帧的留出点在试作中首先命中屏框。其余三个方位仍命中方向盘，深度残差绝对值下降约 1.16–1.26 mm。结合局部可见性与整机分数的变化，正式版采用 v491。[试作射线](trimmed-surface-hits.json) · [视频](video/comparison-board.png) · [静态图 05 复核](diagnostic/comparison-board.png)

用 FreeCAD 随附 Python 运行本包的 `rebuild.py`，将仓库的 `tools` 和 FreeCAD 库加入 `PYTHONPATH`。依次传入 v491 保存模型、对应网格、新输出目录和位移 `1`。采用 v491 的三组固定相机和静态图 05 复核相机生成对照。

试作位移减为 `0.5` mm 后，视频十方位、静态七图和接触表十格的 IoU 分别为 86.82803%、82.97957% 和 90.92638%。六个零件通过保存实体与接合检查。第 55 帧的留出点仍首先命中屏框，其余三个观测首先命中方向盘。正式评审采用 v491。[几何读回](half-mm/candidate-check.json) · [逐点射线](half-mm/surface-hits.json) · [视频](half-mm/video/comparison-report.json) · [静态图](half-mm/stills/comparison-report.json) · [接触表](half-mm/sheet/comparison-report.json)
