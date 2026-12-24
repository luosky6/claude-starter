---
name: slice
description: 这个会话只做一个切片：读状态卡后接着做
argument-hint: <切片编号> [这次的要求]
disable-model-invocation: true
---

这次只做：$ARGUMENTS（第一个词是切片编号）

1. 读 `docs/status.md` 和 `docs/slices/<编号>.md`，先看状态卡。文件不存在时，路线表里有这个编号就按 `docs/templates/slice.md` 新建，没有就停下来问。
2. CI 是红的，先修 CI。
3. 按 `docs/workflow.md` §1 确认级别，按 §2 的步骤做。
4. 每次停下前更新状态卡。

完成的标准见 `CLAUDE.md`。做完后告诉用户在哪里能看到效果、哪些没有验证。
