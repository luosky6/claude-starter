---
name: takeover
description: 新会话接手：读状态文件，核对仓库实际状态，5 行内汇报
disable-model-invocation: true
---

接手这个项目。

1. 只读 `docs/status.md`、`docs/spec.md` 的路线一节、进行中切片的状态卡。不通读 `docs/`，不读旧会话的对话。
2. 和仓库实际状态核对：`git log -3`、`git status`、`git worktree list`、最近一次 CI 结果。对不上的指出来。

用 5 行以内告诉用户：进度、CI 结果、等用户决定的事、下一步建议。然后等指示。
