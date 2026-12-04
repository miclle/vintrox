# Drone 参考叠加与迭代

## 当前正式版本 v455

`v455-lower-pod-rib-tangent` 是当前外观评审入口。模型将 28 件 `LowerPodRib` 局部切向比例设为 0.98，并保留四根支柱、单侧外挂筒、屏幕侧控件、格栅和轮心标记。比较过程使用保存后的真实 FreeCAD 几何，沿固定相机生成渲染、半透明叠加、差异图和轮廓 IoU。

v450 的底部回环半径筛选保留为独立候选证据。两个候选都使用同一组固定相机和真实 CAD 网格，保存读回显示 667 个可见对象、1045 个闭合 STEP 实体，视频 IoU 均低于 v449，因此正式入口已切换至 v452。候选的哈希、逐视角指标和淘汰原因见 [v450 筛选包](../cad/drone-concept/comparison/v450-underbody-loop-radius-study/README.md)。

v451 的喷口中段深度筛选显示视频与静态参考存在相反趋势。2–4 mm 候选的视频平均 IoU 提升约 0.0046–0.0067 个百分点，静态平均 IoU 下降约 0.0047–0.0082 个百分点，正式入口已切换至 v452。[v451 筛选包](../cad/drone-concept/comparison/v451-nozzle-depth-study/README.md)

v453 的喷口切向比例 `0.88` 研究候选使视频和静态平均 IoU 小幅上升，但接触表十格回退至 90.87112%，因此正式入口继续采用 v452。[v453 研究包](../cad/drone-concept/comparison/v453-petal-tangential-0p88-study/README.md)

v454 的喷口切向比例 `0.86` 研究候选继续改善视频和静态平均 IoU，但接触表十格回退至 90.86130%，因此正式入口继续采用 v452。[v454 研究包](../cad/drone-concept/comparison/v454-petal-tangential-0p86-study/README.md)

| 参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 原始旋转视频 | 10 | 86.87399% |
| 独立静态图 | 7 | 83.03301% |
| 十格接触表 | 10 | 90.92213% |

v455 沿用 17 组主要部件观测和 140 个参考取点。13/17 组的最大取点偏差在投影屏幕宽度 5% 内，喷口叶片的部分视频方位和静态图 05 超出该阈值。该复测覆盖历史人工标注的可观察片段，不等同于完整部件轮廓验收。当前三组整机评分仍未达到视频 90% 目标，接触表达到 90% 只表示该参考组的平均分，不替代视频整圈目标。

v456 前罩横向比例 `0.98` 研究候选只改善静态七图，视频十方位和接触表十格回退，因此正式入口继续采用 v455。[v456 研究包](../cad/drone-concept/comparison/v456-front-brow-x0p98-study/README.md)

## 可复现流程

1. 使用 `cad/drone-concept/comparison/cameras.json`、`still-cameras.json` 和 `contact-sheet-cameras.json` 固定相机与参考帧。
2. 从保存的 `cad/drone-concept/vintrox-drone-concept.FCStd` 生成真实 CAD 三角网格和渲染，不使用非刚性图像变形，也不省略参与评分的部件。
3. 将 CAD 渲染与对应参考帧生成 50% 透明叠加、边缘图、差异图和逐视角轮廓 IoU。
4. 用 `python3 tools/verify_drone_current_delivery.py` 校验 FCStd、STEP、颜色、可见性、参考输入哈希、媒体、相机和比较报告的一致性。

回环候选脚本 `tools/experiment_drone_loop_path.py` 使用 `--cameras` 指定复测相机，默认读取当前仓库的 `cad/drone-concept/comparison/cameras.json`。候选报告会记录相机文件 SHA-256，避免依赖已清理的历史候选目录。候选必须再经过完整视频、静态图和接触表比较后才可进入正式模型。

v476 和 v477 从 v455 的保存模型与网格运行 `tools/experiment_drone_petal_inner_edge_v455.py`，分别选择 `--variant b` 和 `--variant a`。在临时目录中使用 `tools/finalize_drone_petal_axial.py`，将 v455 同时作为 `--base` 和 `--appearance-source`，恢复候选的原生显示资源并从重新打开的 FCStd 重新网格化变更零件。彩色 STEP 使用 `tools/export_drone_colored_step.FCMacro` 导出和逐实体读回。逐组比较复用正式包的 `cameras.json`。候选包保留对应的渲染清单、比较总图和逐视角评分，临时网格和原始渲染可按上述步骤重建。

当前部件轮廓报告的可复现入口如下，命令中的 `work` 需要包含由 `tools/render_drone_object_ids.py` 生成的 `meshes.json`、`video-ids/` 和 `stills-ids/`。

```sh
python3 tools/recompute_drone_component_contours.py \
  --package cad/drone-concept/comparison/v455-lower-pod-rib-tangent \
  --annotations cad/drone-concept/comparison/v449-utility-legend/visible-components.json \
  --work-dir "$work" \
  --output /tmp/v455-current-component-contours.json
```

交付包的 `current-component-contours.json` 汇总 v455 保存模型的参考像点、最近可见边缘距离和按投影屏宽计算的容差。投影采用固定相机的滚转角。报告绑定当前 FCStd、网格、固定相机和对象 ID 图哈希。每组所有取点达标才计入达标组数，超差组保留方位、零件、坐标、偏差和容差。

完整证据位于 [v455 正式比较包](../cad/drone-concept/comparison/v455-lower-pod-rib-tangent/README.md)。四根支柱按既定规则从主轮廓评分中排除，但仍需检查实体和可见性。屏幕继续使用实测平面 `210 × 160 × 2 mm`，参考曲面屏和不可观察内部细节仍属于外观限制。

### 从 v449 模型重建 27 个视角

在仓库根目录运行以下命令。示例使用 macOS 上 FreeCAD 1.1.4 的 Python、Blender 5.1，以及安装了 NumPy、SciPy、Pillow 的 Python 3.13。视频取帧需要 ffmpeg。网格和图像写入临时目录。

```sh
pkg=cad/drone-concept/comparison/v452-petal-tangential-0p90
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
bl=/Applications/Blender.app/Contents
PYTHONPATH="$fc/lib" "$fc/bin/python" tools/export_saved_drone_meshes.py \
  --model "$pkg/candidate.FCStd" --manifest "$pkg/concept-manifest.json" --output "$work/meshes.json"
for group in video stills sheet; do
  cameras="$pkg/$group-comparison/cameras.json"
  "$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/render_drone_concept.py -- \
    --model "$pkg/candidate.FCStd" --meshes "$work/meshes.json" --device METAL \
    --comparison "$cameras" --output "$work/$group-render" || break
  PYTHONPATH="$HOME/.local/lib/python3.13/site-packages" "$bl/Resources/5.1/python/bin/python3.13" \
    tools/compare_drone_reference.py --renders "$work/$group-render" --cameras "$cameras" \
    --output "$work/$group-comparison" || break
  jq -e -s '.[0].views == .[1].views' "$pkg/$group-comparison/comparison-report.json" \
    "$work/$group-comparison/comparison-report.json" || break
done
```

正式模型的网格 SHA-256 见包内 `mesh-archive.json`。复查各个视角时比较前景掩膜和逐图测量。

### 复测底部回环

沿用上一步的网格和临时目录，生成十张对象 ID 图并复测六组回环观测。

```sh
"$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/render_drone_object_ids.py -- \
  --model "$pkg/candidate.FCStd" --meshes "$work/meshes.json" \
  --cameras "$pkg/video-comparison/cameras.json" --output "$work/video-ids"
PYTHONPATH="$HOME/.local/lib/python3.13/site-packages" "$bl/Resources/5.1/python/bin/python3.13" \
  tools/compare_drone_visible_loop_edges.py --candidate "$pkg" --work-dir "$work"
```

用 `jq` 对照正式报告，核对每帧的参考标注、投影屏宽、最近可见边界坐标、遮挡对象和逐点偏差。以下命令在两个文件的测量值一致时返回成功。

```sh
jq -e -s '
  def candidate_views: [.views[] | .measurements |=
    [ .[] | select(.model == "candidate") | del(.id_manifest_sha256) ]];
  (.[0] | candidate_views) == (.[1] | candidate_views)
' "$pkg/visible-loop-edges.json" "$work/visible-loop-edges.json"
```

### 复测前罩、翼板和喷口

复用视频对象 ID 图，再由同一网格和固定静态相机生成静态对象 ID 图。以下命令用当前包中保存的 140 个原始像点复测 17 组观测。前罩轮廓包含眉板与内衬，内衬另有单独观测。工具从可见对象像素求最近边界，再由保存的屏幕几何独立计算各视角的投影屏宽，逐项核对原报告。

```sh
"$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/render_drone_object_ids.py -- \
  --model "$pkg/candidate.FCStd" --meshes "$work/meshes.json" \
  --cameras "$pkg/stills-comparison/cameras.json" --output "$work/stills-ids"
PYTHONPATH="$HOME/.local/lib/python3.13/site-packages" "$bl/Resources/5.1/python/bin/python3.13" \
  tools/check_drone_component_edges.py --package "$pkg" --work-dir "$work"
```

### 复查回环遮挡

以下命令复查超差点的遮挡。射线穿过全模型，记录遇到的第一个对象、是否穿过目标回环，以及被遮挡的回环相对于首个命中点的深度。

```sh
"$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/trace_drone_loop_outliers.py -- \
  --candidate "$pkg" --work-dir "$work"
cmp "$pkg/loop-outlier-rays.json" "$work/loop-outlier-rays.json"
```

使用与比较脚本相同的 Blender Python 环境运行相邻轨道检查，确认超差点在每 5 帧采样的整圈中是否持续落在参考掩膜外。

```sh
PYTHONPATH="$HOME/.local/lib/python3.13/site-packages" \
  "$bl/Resources/5.1/python/bin/python3.13" tools/check_drone_loop_orbit_masks.py \
  --package "$pkg" --output "$work/orbit-mask-check.json"
```

保存的射线报告记录了所有超差点各自的首个命中对象及遮挡关系。相邻轨道检查按每 5 帧采样。

第 60 帧左回环在 (651, 693) 处的偏差为 9.56%。在该点的 5% 容差圆内，18/241 条射线穿过回环，均先遇到其他实体。v449 的历史逐像素射线复核保留在原正式包中

```sh
"$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/measure_drone_loop_occlusion.py -- \
  --package "$pkg" --meshes "$work/meshes.json" --output "$work/loop-occlusion-neighborhoods.json"
cmp "$pkg/loop-occlusion-neighborhoods.json" "$work/loop-occlusion-neighborhoods.json"
```
