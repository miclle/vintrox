# Drone 参考叠加与迭代

## 当前正式版本 v436

`v436-rear-beacon-lenses` 是当前外观评审入口。模型按五个视频方位校正了左右后部指示灯的端透镜，并保留四根支柱、单侧外挂筒、屏幕侧控件、格栅和轮心标记。比较过程使用保存后的真实 FreeCAD 几何，沿固定相机生成渲染、半透明叠加、差异图和轮廓 IoU。

| 参考组 | 方位数 | 平均轮廓 IoU |
| --- | ---: | ---: |
| 原始旋转视频 | 10 | 86.63893% |
| 独立静态图 | 7 | 82.77995% |
| 十格接触表 | 10 | 90.72868% |

原有 17 组部件采样均在投影屏宽的 5% 以内。加上六组回环观测，共 21/23 组达标，视频整圈 IoU 距 90% 还差 3.36 个百分点。接触表达到 90% 只表示该参考组的平均分，不替代视频整圈目标。

## 可复现流程

1. 使用 `cad/drone-concept/comparison/cameras.json`、`still-cameras.json` 和 `contact-sheet-cameras.json` 固定相机与参考帧。
2. 从保存的 `cad/drone-concept/vintrox-drone-concept.FCStd` 生成真实 CAD 三角网格和渲染，不使用非刚性图像变形，也不省略参与评分的部件。
3. 将 CAD 渲染与对应参考帧生成 50% 透明叠加、边缘图、差异图和逐视角轮廓 IoU。
4. 用 `python3 tools/verify_drone_current_delivery.py` 校验 FCStd、STEP、颜色、可见性、参考输入哈希、媒体、相机和比较报告的一致性。

回环候选脚本 `tools/experiment_drone_loop_path.py` 使用 `--cameras` 指定复测相机，默认读取当前仓库的 `cad/drone-concept/comparison/cameras.json`。候选报告会记录相机文件 SHA-256，避免依赖已清理的历史候选目录。候选必须再经过完整视频、静态图和接触表比较后才可进入正式模型。

完整证据位于 [v436 正式比较包](../cad/drone-concept/comparison/v436-rear-beacon-lenses/README.md)。四根支柱按既定规则从主轮廓评分中排除，但仍需检查实体和可见性。屏幕继续使用实测平面 `210 × 160 × 2 mm`，参考曲面屏和不可观察内部细节仍属于外观限制。

### 从 v436 模型重建 27 个视角

在仓库根目录运行以下命令。示例使用 macOS 上 FreeCAD 1.1.4 的 Python、Blender 5.1，以及安装了 NumPy、SciPy、Pillow 的 Python 3.13。视频取帧需要 ffmpeg。网格和图像写入临时目录。

```sh
pkg=cad/drone-concept/comparison/v436-rear-beacon-lenses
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

从正式 FCStd 独立导出的网格 SHA-256 与包内 `mesh-archive.json` 一致。27 个视角逐图核对后，前景掩膜、边缘图、轮廓差异图和各项轮廓测量均与归档一致。解码后的原始渲染共 1,077 个像素有差异，50% 叠加图共 563 个像素有差异。复查成绩时使用逐图测量值。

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

第 60 帧左回环和第 180 帧右回环的超差点各有一个。在两点的 5% 容差圆内，分别有 18/241 和 105/221 条射线命中回环，均先遇到其他实体。[逐像素射线复核](../cad/drone-concept/comparison/v436-rear-beacon-lenses/loop-occlusion-neighborhoods.json)

```sh
"$bl/MacOS/blender" -b --factory-startup --python-exit-code 2 -P tools/measure_drone_loop_occlusion.py -- \
  --package "$pkg" --meshes "$work/meshes.json" --output "$work/loop-occlusion-neighborhoods.json"
cmp "$pkg/loop-occlusion-neighborhoods.json" "$work/loop-occlusion-neighborhoods.json"
```
