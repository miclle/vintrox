# Git 交付记录

本次发布使用普通 Git，不依赖 GitHub LFS。

## 分阶段提交

- 工作树清理与 v407 入口同步：`f081652`、`ea802c3`
- 无 LFS 发布根快照：`8f55a0b`
- 发布核对记录：当前提交及 [Git 历史清理记录](history-cleanup.md)

发布根快照保留 v432 正式 FCStd、STEP、比较包、固定相机、叠加/差异证据、参考素材、验证脚本和项目文档。已退役的历史 CAD、STEP、网格和重复比较目录已清理，历史 CAD/STEP/STL/3MF 大对象也已从可达提交图移除。清理前恢复 bundle 只保存在本机 `/private/tmp/vintrox-cad-retire.yie4jy/`。

## 推送核对

推送后分别执行以下命令，要求本地与远端 SHA 一致，并确认正式模型路径存在。

```bash
git rev-parse HEAD
git ls-remote origin refs/heads/main refs/heads/migration/no-github-lfs
git ls-tree -r --name-only HEAD | rg 'cad/drone-concept/(vintrox-drone-concept|comparison/v435-underbody-loop-contours)'
python3 tools/verify_drone_current_delivery.py
```
