# v477 喷口叶片凹槽窗口 variant-a

从 v455 保存模型重建 12 个叶片和 12 个凹槽衬片，沿用三组固定相机。四根支柱、实测平面屏、单侧外挂筒、屏幕侧控件和格栅的几何已在保存读回时核对。

| 参考组 | 方位数 | v455 平均 IoU | 候选平均 IoU |
| --- | ---: | ---: | ---: |
| 视频 | 10 | 86.87544% | 86.61507% |
| 静态图 | 7 | 83.03636% | 82.85878% |
| 接触表 | 10 | 90.92498% | 90.69979% |

v455 继续用作正式模型。候选的 667 个可见对象沿用 v455 的 74 种显示颜色。彩色 STEP 重新导入后，通过全部 946 个可见实体的位置、体积与颜色匹配。实体数量减少来自叶片和衬片的重建。

- [保存读回](readback-verification.json)与 [STEP 颜色检查](step-colors.json)
- [视频十方位](video-comparison/comparison-board.png)、[静态七图](stills-comparison/comparison-board.png)和[接触表十格](sheet-comparison/comparison-board.png)
- [逐组结果和文件哈希](study-report.json)

固定相机比较使用真实 CAD 投影。屏幕按 210 × 160 × 2 mm 实测平面输入建模，参考画面存在曲率和遮挡。
