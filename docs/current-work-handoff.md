# VINTROX Drone 外观迭代交接

当前正式模型为 v407，两侧翼板轮心各有六块浅色标记，并保留四根支柱、外挂筒、屏幕侧控件和格栅。视频十方位、静态七图和拼图十格平均 IoU 分别为 86.21960%、82.67596% 和 90.07413%。FreeCAD 与 STEP 读回共 872 个有效闭合实体，原生窗口核对 697 个可见对象和 72 种颜色。[v407 正式记录](../cad/drone-concept/comparison/v407-wing-leading-edge/README.md)

下一轮工作应沿用 `cad/drone-concept/comparison/v407-wing-leading-edge/` 的固定相机、真实 CAD 渲染、透明叠加和差异图流程。临时回环候选的 4.4 mm 与 3.8 mm 中段半径均低于 v407，喷口叶片 ±3° 刚性角度候选和第 7 号叶片末段全量/半量和第 8 号叶片末段和 v395 六片镜像姿态及其四片/两片子集候选也未通过整组指标，均未写回正式模型。主要部件轮廓偏差 5% 与视频整圈 90% 目标仍待达成，物理验证仍未完成。

正式检查命令为 `python3 tools/verify_drone_current_delivery.py`。历史大 CAD 和重复比较目录已从发布快照清理，当前交付使用普通 Git，不依赖 GitHub LFS。
