# v501 后侧五方位外缘复核

从 v501 保存模型复现第 110、140、150、160、170 帧的渲染与对象 ID。五帧的前景计数、边缘距离和 IoU 与整圈报告逐帧一致。[固定相机](cameras.json) · [比较报告](comparison-report.json) · [差异归因图](boundary-regions-board.png)

第 160 帧有 58,788 个 CAD 独有前景像素，其中 35,414 个在参考掩膜包围的暗区。将原图最大 RGB 通道大于 4 的位置作为弱包络，并检查包络外 4 px 以远的差异，剩余 993 个像素，最大连续区域 415 px，主要位于提手端部。第 110、140 帧最大的同类差异区域各有 2,218、2,268 px，位于大喷口叶片和相邻底部结构的投影接缝处。正式 IoU 仍按原遮罩计分。弱包络和对象 ID 用于定位复核区域，参考暗面与开口的实际边界仍需要结合邻帧判读。[对象归因](boundary-regions.json) · [弱包络复测](boundary-sensitivity.json)

将本目录相机用于[保存模型重建流程](../../../../../../docs/drone-overlay-comparison.md)。使用 `tools/render_drone_object_ids.py` 生成对象 ID。将渲染放在 `video-renders/`，将对象 ID 放在 `region-ids/`，将本目录相机复制为 `region-cameras.json`。用 `tools/analyze_drone_boundary_regions.py` 计算两类差异，再用 v491 包内的 `measure-boundary-sensitivity.py` 复算弱包络。其两个位置参数依次为临时目录和包含 `video-comparison/` 的目录。
