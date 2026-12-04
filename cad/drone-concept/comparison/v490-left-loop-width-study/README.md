# v490 左侧底部回环试作

从 v486 保存的 FCStd 重建网格，沿用第 120、135、150、165、180 帧的已标定相机。三张后侧近景中，参考侧圆环和格栅可见连续暗面与高光。第 135、150、165 帧对应的参考封闭暗区分别占 CAD 多出像素 22,729、30,003、35,062 个。暗区像素保留在原有 IoU 计算中。[同位置裁图](rear-dark-crops.png) · [对象 ID 归因](rear-dark-regions.json) · [固定相机](rear-cameras.json)

在这五帧中，回环也在参考外缘出现投影差。两种试作绕左回环根部名义位置 X = −44.5 mm、Z = 57 mm 缩窄 X 至 90%，其中一组沿 Z 缩至 54/57，使原 Z = 0 mm 的点抬高 3 mm。保存读回后两组均为单一有效闭合实体，两端与腹板搭接，小喷口和支撑件相交体积为零。初筛的 105% 宽度增加了与底部底盘的相交体积（131.31 → 137.88 mm³），未进入固定视角复测。

| 固定参考 | v486 | 缩窄至 90% | 缩窄并抬高 |
| --- | ---: | ---: | ---: |
| 视频十方位 | 86.82252% | 86.82374% | 86.77971% |
| 静态七图 | 82.97495% | 82.97438% | 83.00837% |
| 接触表十格 | 90.91713% | 90.91621% | 90.85260% |
| 后侧五方位 | 83.63761% | 83.64286% | 83.65040% |

两种试作均复测原有 140 个部件取点和 96 个回环取点。前罩、翼板和喷口叶片 17/17 组达标，最大偏差 4.83%。回环为 5/6 组达标，第 60 帧的左回环超差仍为 7.94%。只缩窄时，第 90、120 帧左回环最大偏差分别从 3.68%、2.05% 增至 3.99%、2.96%。综合整圈、静态图和局部取点，正式版继续采用 v486。[90% 试作](scale-0.90-lift-0/visible-loop-edges.json) · [缩窄并抬高试作](scale-0.90-lift-3/visible-loop-edges.json)

## 复现

v486 的保存模型可从提交 `3c62b8c` 取回。在仓库根目录执行以下命令，重建网格并运行试作。

```sh
fc=/Applications/FreeCAD.app/Contents/Resources
work=$(mktemp -d)
base=cad/drone-concept/comparison/v486-right-loop-width
study=cad/drone-concept/comparison/v490-left-loop-width-study
git show "3c62b8c:$base/candidate.FCStd" > "$work/v486.FCStd"
PYTHONPATH="$fc/lib" "$fc/bin/python" tools/export_candidate_drone_meshes.py \
  --model "$work/v486.FCStd" --output "$work/meshes.json"
PYTHONPATH="$fc/lib:$PWD/tools" "$fc/bin/python" "$study/rebuild.py" \
  "$work/v486.FCStd" "$work/meshes.json" "$work/left-loop" --scale 0.90 --lift-mm 0
```

第二组设 `--lift-mm 3` 并使用另一个新输出目录。以输出的 `candidate.FCStd` 和 `meshes.json` 渲染，三组正式相机取自 v486，后侧五方位使用本目录的相机。用 `tools/compare_drone_reference.py` 复算 IoU 与叠加图。后侧暗区归因另用 `tools/render_drone_object_ids.py` 和 `tools/analyze_drone_boundary_regions.py`。回环复测使用 v449 的 `path-fit.json`、视频对照生成的参考帧以及候选的对象 ID 图。归档保留参数、复测结果和对照总图。
