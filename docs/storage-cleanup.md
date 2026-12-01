# Drone 模型与历史产物清理

当前发布快照保留 v435 正式 FCStd、STEP、预览、转台、三组固定相机对照、颜色与可见性核验、真实参考素材、验证脚本和必要设计文档。`cad/drone-concept/comparison/v435-underbody-loop-contours/` 保存当前完整比较包，覆盖 10 个视频方位、7 张静态图和 10 格接触表。

v431、v430、v429、v428、v427、v426、v425、v424、v423、v422、v421、v420、v419、v418、v417、v416、v415、v414、v413、v412、v411、v410 和 v407 基线保留三组比较总图、逐图评分和重建参数。旧基线的 FCStd、STEP 与重复逐图媒体已从当前工作树和可达 Git 历史移除。清理前的恢复 bundle 保留在本机 `/private/tmp/vintrox-cad-retire.yie4jy/`，仅用于回溯，不作为仓库交付依赖。详细记录见 [Git 历史清理](history-cleanup.md)。

当前普通 Git 快照不使用 Git LFS。正式交付检查为 `python3 tools/verify_drone_current_delivery.py`，并应核对本地提交 SHA 与 `git ls-remote origin` 的远端 SHA 一致。

v432 的参数、读回报告、逐方位得分、三组比较总图和局部试作仍在比较目录。v433 接替其 FCStd、STEP 与逐图媒体，本次从工作树移除 147 个文件，按文件字节合计 123.37 MiB。

v434 接替 v433 后，从工作树移除 147 个旧模型、导出和逐图媒体文件（123.49 MiB）。v433 的三组比较总图、逐方位评分、固定相机、原生显示记录、局部测量和参数继续保留。
