# Drone 参考叠加与迭代

## 当前正式版本 v508

`v508-brow-rear-deck` 是当前外观评审入口（产物已平铺至 `cad/` 与 `cad/comparison/`）。比较过程使用保存后的真实 FreeCAD 几何，沿固定相机生成渲染、半透明叠加、差异图和轮廓 IoU。

> 历史迭代与淘汰研究目录（v449–v507、v509 等）已于 2026-12-05 从工作树清理，完整原始包可从提交 `6ebe78b` 追溯，以下保留关键结论。

v450 的底部回环半径筛选保留为独立候选结论。两个候选都使用同一组固定相机和真实 CAD 网格，保存读回显示 667 个可见对象、1045 个闭合 STEP 实体，视频 IoU 均低于 v449，因此未采用。

v451 的喷口中段深度筛选显示视频与静态参考存在相反趋势。2–4 mm 候选的视频平均 IoU 提升约 0.0046–0.0067 个百分点，静态平均 IoU 下降约 0.0047–0.0082 个百分点，未采用。

v453 的喷口切向比例 `0.88` 研究候选使视频和静态平均 IoU 小幅上升，但接触表十格回退至 90.87112%，未采用。

v454 的喷口切向比例 `0.86` 研究候选继续改善视频和静态平均 IoU，但接触表十格回退至 90.86130%，未采用。

| 参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 原始旋转视频 | 10 | 86.89937% |
| 独立静态图 | 7 | 83.00910% |
| 十格接触表 | 10 | 90.99348% |
| 原视频整圈 | 60 | 86.82083% |

前罩、翼板和喷口叶片的 17 组观测共 140 个取点，全部在投影屏宽 5% 内，最大偏差为 4.83%。另测底部回环 6 组，其中第 60 帧左回环有一处偏差达 7.94%。复测使用历史人工标注的可观察片段。接触表均值为 90.99%，视频整圈 60 方位均值为 86.82083%，距 90% 还有 3.18 个百分点。[回环复测](../cad/comparison/visible-loop-edges.json)

v456 前罩横向比例 `0.98` 研究候选只改善静态七图，视频十方位和接触表十格回退，未采用。

## 可复现流程

1. 使用 `cad/comparison/video-comparison/cameras.json`、`stills-comparison/cameras.json` 和 `sheet-comparison/cameras.json` 固定相机与参考帧。
2. 从保存的 `cad/vintrox.FCStd` 生成真实 CAD 三角网格和渲染，不使用非刚性图像变形。四根新增支柱保留在交付模型中。为与原参考比较，轮廓评分排除支柱轴、脚垫、套座和中央支座，具体前缀见[视频评分报告](../cad/comparison/video-comparison/comparison-report.json)。
3. 将 CAD 渲染与对应参考帧生成 50% 透明叠加、边缘图、差异图和逐视角轮廓 IoU。
4. 用 `python3 tools/verify_drone_current_delivery.py` 校验 FCStd、STEP、颜色、可见性、参考输入哈希、媒体、相机和比较报告的一致性。

回环候选脚本 `tools/experiment_drone_loop_path.py` 使用 `--cameras` 指定复测相机（可传入 `cad/comparison/video-comparison/cameras.json`）。候选报告会记录相机文件 SHA-256，避免依赖已清理的历史候选目录。候选必须再经过完整视频、静态图和接触表比较后才可进入正式模型。

v476 和 v477 从 v455 的保存模型与网格运行 `tools/experiment_drone_petal_inner_edge_v455.py`，分别选择 `--variant b` 和 `--variant a`。在临时目录中使用 `tools/finalize_drone_petal_axial.py`，将 v455 同时作为 `--base` 和 `--appearance-source`，恢复候选的原生显示资源并从重新打开的 FCStd 重新网格化变更零件。彩色 STEP 使用 `tools/export_drone_colored_step.FCMacro` 导出和逐实体读回。逐组比较复用正式包的 `cameras.json`。

当前部件轮廓报告的可复现入口如下，命令中的 `work` 需要包含由保存 FCStd 导出的 `meshes.json`，以及 `tools/render_drone_object_ids.py` 生成的 `video-ids/` 和 `stills-ids/`（`visible-components.json` 标注可从提交 `6ebe78b` 的历史目录检出）。

```sh
python3 tools/recompute_drone_component_contours.py \
  --package cad/comparison \
  --model cad/vintrox.FCStd \
  --annotations "$annotations/visible-components.json" \
  --work-dir "$work" \
  --output /tmp/v508-current-component-contours.json
```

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

历史 v455 的 27 个视角重渲染记录曾用于核对采样波动（可从提交 `6ebe78b` 追溯）。

### 复测前罩、翼板和喷口

令 `work` 指向上一步的输出目录，分别生成视频和静态对象 ID 图，再复测保存的 140 个参考点。

```sh
pkg=cad/comparison
fc=/Applications/FreeCAD.app/Contents/Resources
bl=/Applications/Blender.app/Contents/MacOS/Blender
for group in video stills; do
  "$bl" --background --factory-startup --python-exit-code 1 --python tools/render_drone_object_ids.py -- \
    --model cad/vintrox.FCStd --meshes "$work/meshes.json" \
    --cameras "$pkg/$group-comparison/cameras.json" --output "$work/$group-ids" || break
done
"$fc/bin/python" tools/recompute_drone_component_contours.py \
  --package "$pkg" --model cad/vintrox.FCStd --annotations "$annotations/visible-components.json" \
  --work-dir "$work" --output "$work/current-component-contours.json"
```

### 复测整圈与侧圆环口沿

用上文的 Blender 和比较命令，将整圈相机设为正式包中的 `dense-video-audit/cameras.json`，输出到独立的 `dense-renders/` 与 `dense-comparison/`。侧圆环用同一模型网格与 `side-lip/cameras.json` 生成对象 ID 图，将相机文件、对象 ID 目录、网格、`cad/comparison/side-ring-fit.json` 和输出文件依次传给 `tools/measure_drone_visible_lip.py`。

### 复测底部回环

如需用 `tools/compare_drone_visible_loop_edges.py` 复测底部回环，请从提交 `6ebe78b` 检出包含 `candidate.FCStd`、`path-fit.json` 与 `video-comparison/reference-frames/` 的完整历史比较包并传入 `--candidate`。

### 历史回环遮挡记录

v449 的 60 帧相邻轨道检查、回环取点与像素射线记录已归档至提交 `6ebe78b`。第 60 帧左回环在 (651, 693) 处的历史偏差为投影屏宽的 9.56%。在该点的 5% 容差圆内，有 18 条射线穿过回环，且都先遇到其他实体。
