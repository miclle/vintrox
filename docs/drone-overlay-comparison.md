# Drone 参考叠加与迭代

## 当前正式版本 v433

`v433-control-rail-returns` 是当前外观评审入口。模型依据相邻视频帧补齐了下部控制条两端露出的短支承面，并保留四根支柱、单侧外挂筒、屏幕侧控件、格栅和轮心标记。比较过程使用保存后的真实 FreeCAD 几何，沿固定相机生成渲染、半透明叠加、差异图和轮廓 IoU。

| 参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 原始旋转视频 | 10 | 86.71768% |
| 独立静态图 | 7 | 82.83975% |
| 十格接触表 | 10 | 90.79109% |

原有 17 组部件采样均在投影屏宽的 5% 以内。加上六组回环观测，共 21/23 组达标，视频整圈 IoU 距 90% 还差 3.28 个百分点。接触表达到 90% 只表示该参考组的平均分，不替代视频整圈目标。

## 可复现流程

1. 使用 `cad/drone-concept/comparison/cameras.json`、`still-cameras.json` 和 `contact-sheet-cameras.json` 固定相机与参考帧。
2. 从保存的 `cad/drone-concept/vintrox-drone-concept.FCStd` 生成真实 CAD 三角网格和渲染，不使用非刚性图像变形，也不省略参与评分的部件。
3. 将 CAD 渲染与对应参考帧生成 50% 透明叠加、边缘图、差异图和逐视角轮廓 IoU。
4. 用 `python3 tools/verify_drone_current_delivery.py` 校验 FCStd、STEP、颜色、可见性、参考输入哈希、媒体、相机和比较报告的一致性。

回环候选脚本 `tools/experiment_drone_loop_path.py` 使用 `--cameras` 指定复测相机，默认读取当前仓库的 `cad/drone-concept/comparison/cameras.json`。候选报告会记录相机文件 SHA-256，避免依赖已清理的历史候选目录。候选必须再经过完整视频、静态图和接触表比较后才可进入正式模型。

完整证据位于 [v433 正式比较包](../cad/drone-concept/comparison/v433-control-rail-returns/README.md)。四根支柱按既定规则从主轮廓评分中排除，但仍需检查实体和可见性。屏幕继续使用实测平面 `210 × 160 × 2 mm`，参考曲面屏和不可观察内部细节仍属于外观限制。

### 从 v433 模型复测底部回环

在仓库根目录运行以下命令。示例使用 macOS 上 FreeCAD 1.1.4 的 Python、Blender 5.1，以及安装了 NumPy、SciPy、Pillow 的 Python 3.13。中间网格、十张对象 ID 图和六组测量输出均写入新建的临时目录。

```sh
pkg=cad/drone-concept/comparison/v433-control-rail-returns
work=$(mktemp -d)
fc=/Applications/FreeCAD.app/Contents/Resources
bl=/Applications/Blender.app/Contents
PYTHONPATH="$fc/lib" "$fc/bin/python" tools/export_saved_drone_meshes.py \
  --model "$pkg/candidate.FCStd" --manifest "$pkg/concept-manifest.json" --output "$work/meshes.json"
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

`loop-outlier-rays.json` 的 10 个超差采样中，只有 1 个射线确实穿过目标回环并被主壳遮挡。其余采样首个命中属于支柱座、主壳或下部喷口，或没有 CAD 命中，不能直接用来拉伸回环。`orbit-mask-check.json` 保存了相同固定相机、参考视频哈希、深度范围和每 5 帧的轨道复核结果。

在每个超差标注周围，按该帧投影屏宽的 5% 画圆，对圆内所有像素中心逐一投射射线。九个标注的容差圆完全错开了目标回环。第 180 帧右环 (411, 657) 的容差圆内有 221 个像素，其中 178 条射线命中目标回环，且全部先遇到底盘。中心射线依次穿过主壳、底盘和封闭腹板，再碰到回环。这些是 v433 的几何遮挡关系，参考暗部的零件身份仍有不确定性。[十个容差圆的逐项结果](../cad/drone-concept/comparison/v433-control-rail-returns/loop-occlusion-neighborhoods.json)

```sh
"$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/measure_drone_loop_occlusion.py -- \
  --package "$pkg" --meshes "$work/meshes.json" --output "$work/loop-occlusion-neighborhoods.json"
cmp "$pkg/loop-occlusion-neighborhoods.json" "$work/loop-occlusion-neighborhoods.json"
```
