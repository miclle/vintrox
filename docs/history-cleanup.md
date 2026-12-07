# Git 历史大文件清理

## 早期交付归档

v407 工作树收口、v432 普通 Git 发布和当时的核对命令，见 `git show 1dbb03a:docs/git-delivery.md`。这些记录用于追溯历史，不作为当前交付入口。

## v432

v432 清理针对 `cad/` 目录历史中的已退役产物。当时的 v432 发布树保留完整模型、比较包、预览和验证输入，历史候选中的 CAD 模型、STEP、网格、预览和重复报告从提交树移除。

本次重写覆盖 83 个提交和 12,390 条历史 `cad/` 路径，移除 3,406 个旧 blob，按 Git blob 大小合计约 3.74 GB。`main` 与 `migration/no-github-lfs` 两个远端分支同步到清理后的提交图，当时的发布树保持一致。

清理过程逐提交重写父提交和树对象，保留提交数量、当前发布树和当前文件 blob 集合。提交消息、作者和时间保留。清理前的本地提交图只作为操作输入，不作为仓库交付依赖。

清理结果记录在本文件的提交中，并用以下命令复核可达历史。

```sh
git rev-list --objects --all | \
  git cat-file --batch-check='%(objectname) %(objecttype) %(objectsize) %(rest)' | \
  awk '$2 == "blob" && $4 ~ /^cad\// {print}'
git rev-parse HEAD
git ls-remote origin refs/heads/main refs/heads/migration/no-github-lfs
```

当时的清理只改变 Git 提交图。若要复核对应发布文件，应在 v432 的历史快照上检查。普通 Git 交付不使用 Git LFS。

## v449

2026-12-03，GitHub 的 main 通过带租约保护的推送更新至 `d34dc4c9`。重写前后文件树均为 `582f107b9360e82b5a713c7902fd7f3c8e02cfec`。182 个提交中有 102 个获得新提交号。1,909 个已退役文件对象从可达历史中移除，未压缩大小合计 2,348,364,825 字节。

从 GitHub 全新克隆，核对两个远端分支的可达对象与退役清单的交集为零。迁移分支仍指向 `94c122b8`。在检出的 v449 上运行交付验证通过。旧版局部对照、测量和比较总图可从各版本目录查阅。
