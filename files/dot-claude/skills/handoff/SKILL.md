---
name: handoff
description: 准备换会话：整理未提交改动，更新状态卡和 docs/status.md
disable-model-invocation: true
---

准备换会话，只做这些：

1. 看 `git status`。已完成的改动，检查通过后按 `CLAUDE.md` 的约定提交；没做完的，写进切片状态卡的「未提交改动」。来历不明的文件不提交，告诉用户。
2. 更新进行中切片的状态卡和 `docs/spec.md` 路线表。
3. 更新 `docs/status.md`：删掉处理完的条目，核对部署位置、正在用的会话和 worktree。worktree 要逐个跑 `git status`，不照抄旧内容。
4. 这次对话里定下的事：按 `docs/workflow.md` §5 写进对应文档，不往 `CLAUDE.md` 里堆；用户个人偏好写进记忆。
5. 跑 `python3 scripts/check_process.py`，处理它报的问题。

还有子会话在运行就先告诉用户。最后用 3 行说明：最新提交、CI 结果、可不可以换。
