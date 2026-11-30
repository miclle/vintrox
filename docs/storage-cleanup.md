# Drone 模型与历史产物清理

当前发布快照只保留 v407 正式 FCStd、STEP、预览、转台、三组固定相机对照、颜色与可见性核验、真实参考素材、验证脚本和必要设计文档。`cad/drone-concept/comparison/v407-wing-leading-edge/` 是唯一保留的完整比较包，覆盖 10 个视频方位、7 张静态图和 10 格接触表。

历史候选 FCStd、STEP、网格和重复渲染目录已从当前工作树及发布历史清理。清理前的恢复 bundle 保留在本机 `/private/tmp/vintrox-cad-retire.yie4jy/`，仅用于回溯，不作为仓库交付依赖。

当前普通 Git 快照不使用 Git LFS。正式交付检查为 `python3 tools/verify_drone_current_delivery.py`，并应核对本地提交 SHA 与 `git ls-remote origin` 的远端 SHA 一致。
