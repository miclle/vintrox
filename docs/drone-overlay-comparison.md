# Drone 基线渲染与参考叠加

## v508 外观基线

`v508-brow-rear-deck` 是当前外观评审入口（产物已平铺至 `cad/` 与 `cad/comparison/`）。比较过程使用保存后的真实 FreeCAD 几何，沿固定相机生成渲染、半透明叠加、差异图和轮廓 IoU。

| 参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 原始旋转视频 | 10 | 86.89937% |
| 独立静态图 | 7 | 83.00910% |
| 十格接触表 | 10 | 90.99348% |
| 原视频整圈 | 60 | 86.82083% |

前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 7.94%。复测使用历史人工标注的可观察片段。接触表均值为 90.99%，视频整圈 60 方位均值为 86.82083%，距 90% 还有 3.18 个百分点。[回环复测](../cad/comparison/visible-loop-edges.json)

## 可复现流程

1. 使用 `cad/comparison/video-comparison/cameras.json`、`stills-comparison/cameras.json` 和 `sheet-comparison/cameras.json` 固定相机与参考帧。
2. 从保存的 `cad/vintrox.FCStd` 生成真实 CAD 三角网格和渲染，不使用非刚性图像变形。四根新增支柱保留在交付模型中。为与原参考比较，轮廓评分排除支柱轴、脚垫、套座和中央支座，具体前缀见[视频评分报告](../cad/comparison/video-comparison/comparison-report.json)。
3. 将 CAD 渲染与对应参考帧生成 50% 透明叠加、边缘图、差异图和逐视角轮廓 IoU。
4. 用 `python3 tools/verify_drone_current_delivery.py` 校验 FCStd、STEP、颜色、可见性、参考输入哈希、媒体、相机和比较报告的一致性。

交付包的 `current-component-contours.json` 汇总 v508 保存模型的参考像点、最近可见边缘距离和按投影屏宽计算的容差。投影采用固定相机的滚转角。报告绑定当前 FCStd、网格、固定相机和对象 ID 图哈希。每组所有取点达标才计入达标组数，超差组保留方位、零件、坐标、偏差和容差。

完整证据位于 [v508 正式比较包](../cad/comparison/README.md)。四根支柱按既定规则从主轮廓评分中排除，但仍需检查实体和可见性。屏幕继续使用实测平面 `210 × 160 × 2 mm`，参考曲面屏和不可观察内部细节仍属于外观限制。

### 从 v508 保存模型重建 27 个视角

在仓库根目录运行以下命令。使用 FreeCAD 1.1.4 随附的 Python、Blender 5.1 和 ffmpeg，网格与图像写入临时目录。

```sh
(
  set -e
  pkg=cad/comparison
  work=$(mktemp -d)
  fc=/Applications/FreeCAD.app/Contents/Resources
  bl=/Applications/Blender.app/Contents/MacOS/Blender
  PYTHONPATH="$fc/lib" "$fc/bin/python" tools/export_candidate_drone_meshes.py \
    --model cad/vintrox.FCStd --output "$work/meshes.json"
  test "$(shasum -a 256 "$work/meshes.json" | cut -d' ' -f1)" = "$(jq -r .mesh_sha256 "$pkg/mesh-archive.json")"
  for group in video stills sheet; do
    cameras="$pkg/$group-comparison/cameras.json"
    "$bl" --background --factory-startup --python-exit-code 1 --python tools/render_drone_concept.py -- \
      --model cad/vintrox.FCStd --meshes "$work/meshes.json" --device CPU \
      --comparison "$cameras" --output "$work/$group-renders"
    "$fc/bin/python" tools/compare_drone_reference.py --renders "$work/$group-renders" \
      --cameras "$cameras" --output "$work/$group-comparison"
  done
  echo "$work"
)
```

### 复测前罩、翼板和喷口

令 `work` 指向上一步的输出目录。取点输入来自 v449 的历史标注，不需要检出旧模型。若浅克隆没有提交 `6ebe78b`，请先补齐该提交所在的历史。成功取回标注后才会生成视频和静态对象 ID 图，再复测 140 个参考点。

```sh
(
  set -e
  pkg=cad/comparison
  fc=/Applications/FreeCAD.app/Contents/Resources
  bl=/Applications/Blender.app/Contents/MacOS/Blender
  annotation_tmp=$(mktemp "${work:?请先设置复测输出目录}/.visible-components.XXXXXX")
  trap 'unlink "$annotation_tmp"' EXIT
  if ! git show 6ebe78b:cad/drone-concept/comparison/v449-utility-legend/visible-components.json \
    > "$annotation_tmp"; then
    printf '%s\n' '无法取得历史标注。请补齐包含 6ebe78b 的 Git 历史后重试。' >&2
    exit 1
  fi
  mv -- "$annotation_tmp" "$work/visible-components.json"
  trap - EXIT
  for group in video stills; do
    "$bl" --background --factory-startup --python-exit-code 1 --python tools/render_drone_object_ids.py -- \
      --model cad/vintrox.FCStd --meshes "$work/meshes.json" \
      --cameras "$pkg/$group-comparison/cameras.json" --output "$work/$group-ids"
  done
  "$fc/bin/python" tools/recompute_drone_component_contours.py \
    --package "$pkg" --model cad/vintrox.FCStd --annotations "$work/visible-components.json" \
    --work-dir "$work" --output "$work/current-component-contours.json"
)
```

### 复测整圈与侧圆环口沿

用上文的 Blender 和比较命令，将整圈相机设为正式包中的 `dense-video-audit/cameras.json`，输出到独立的 `dense-renders/` 与 `dense-comparison/`。侧圆环用同一模型网格与 `side-lip/cameras.json` 生成对象 ID 图，将相机文件、对象 ID 目录、网格、`cad/comparison/side-ring-fit.json` 和输出文件依次传给 `tools/measure_drone_visible_lip.py`。

### 历史底部回环复测

v508 的[底部回环逐点结果](../cad/comparison/visible-loop-edges.json)仍在当前比较包里。若要复查当时的遮挡归因，从提交 `6ebe78b` 查阅 v507 的 `left-loop-frame60/` 和 v508 当时的比较包。旧试作脚本和输入见[历史查阅入口](storage-cleanup.md#查阅历史)，不纳入当前复现流程。
