# Drone 参考比较证据

当前正式版本为 `v435-underbody-loop-contours`。该目录保存可复现的真实 FreeCAD 渲染、固定相机、半透明叠加、差异图和轮廓 IoU 报告，覆盖 10 个视频方位、7 张独立静态参考图和 10 格视频接触表。四根支柱按约定从主轮廓评分中排除，屏幕仍按实测平面 `210 × 160 × 2 mm` 保存。

- [v435 正式记录](v435-underbody-loop-contours/README.md)
- [视频比较报告](v435-underbody-loop-contours/video-comparison/comparison-report.json)
- [静态图比较报告](v435-underbody-loop-contours/stills-comparison/comparison-report.json)
- [接触表比较报告](v435-underbody-loop-contours/sheet-comparison/comparison-report.json)
- [固定视频相机](cameras.json)
- [静态图相机](still-cameras.json)
- [接触表相机](contact-sheet-cameras.json)
- [参考输入索引](review-index.json)

v435 的视频、静态图和接触表平均轮廓 IoU 分别为 86.62833%、82.78428% 和 90.72113%。原有 17 组部件采样均在投影屏宽的 5% 以内。加上六组回环观测，共 21/23 组达标，视频整圈 IoU 距 90% 还差 3.37 个百分点。模型、颜色、实体读回、STEP 导出、原生 FreeCAD 显示及媒体完整性由仓库根目录的 `tools/verify_drone_current_delivery.py` 统一检查。

历史候选目录已从当前发布快照清理。历史参数和报告曾保存在本机恢复 bundle 中，当前交付保留 v435 正式包、v413 等基线对照和复现入口，避免继续依赖 GitHub LFS。
