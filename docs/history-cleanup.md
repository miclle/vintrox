# Git 历史大文件清理

本次清理针对 `cad/` 目录历史中的 FreeCAD、STEP、STL 和 3MF 文件。当前 v432 发布树保留完整模型、比较包、预览和验证输入，历史候选中的同类大文件从提交树移除。

清理过程逐提交重写父提交和树对象，保留提交数量、当前发布树和当前文件 blob 集合。提交消息、作者和时间保留。清理前的本地提交图只作为操作输入，不作为仓库交付依赖。

清理结果记录在本文件的提交中，并用以下命令复核可达历史。

```sh
git rev-list --objects --all | \
  git cat-file --batch-check='%(objectname) %(objecttype) %(objectsize) %(rest)' | \
  awk '$2 == "blob" && $4 ~ /^cad\/.*\.(FCStd|STEP|STL|3MF)$/ {print}'
git rev-parse HEAD
git ls-remote origin refs/heads/main refs/heads/migration/no-github-lfs
```

历史清理只改变 Git 提交图。当前 v432 文件仍需通过 `python3 tools/verify_drone_current_delivery.py` 检查。普通 Git 交付不使用 GitHub LFS。
