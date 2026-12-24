---
name: kickoff
description: 新项目第一次启动：访谈用户，写出规格和第一个切片，填好 CLAUDE.md
argument-hint: [一段项目描述]
disable-model-invocation: true
---

项目描述：$ARGUMENTS

这一步只写文档，不写代码。

1. 读 `CLAUDE.md`、`docs/workflow.md`。仓库里已有代码的话，先看清现状。
2. 问用户（描述里已经写明的不再问），每次最多 4 个问题，每个问题给推荐选项。只问会改变做法的事：给谁用、最重要的一条流程、明确不做什么、怎样算成功、有没有钱或个人资料、部署在哪里、哪些事必须先问。
3. 写 `docs/spec.md`：目标、不做的事、主流程、需求、路线。切片按"用户能用到什么"来切，每个切片一个会话能做完。
4. 技术选型给出推荐和理由，用户同意后写进 `docs/adr/0001-<主题>.md`。
5. 填完 `CLAUDE.md` 里的占位。硬性规则只留本项目真正需要的，不超过 10 条，能自动检查的写明检查方式。
6. 按需从 `.claude/skills/kickoff/optional/` 复制文档，用不到的不复制：
   - 有界面：`ui.md` → `docs/ui.md`。路线里要安排定风格和画设计稿，排在对应的前端之前。
   - 要部署到服务器或发布给别人用：`release.md` → `docs/release.md`，已知的先填，其余第一次部署前填完。路线里把"部署到测试环境"排在前两个切片，让用户尽早用到，不要留到最后。
   - 有多个模块或多个运行部分：`architecture.md` → `docs/architecture.md`。
7. 写 `docs/slices/S1.md`：一条命令启动、CI、一条最简单的端到端流程。另外：
   - CI 要包含 `python3 scripts/check_process.py` 和密钥扫描。
   - `CLAUDE.md` 里写着"S1 接上"的检查，每条都列成一个任务和一条验收用例：**故意违反一次，确认真的会被拦下**，再撤掉违规内容。接好后把"S1 接上："去掉。
8. 检查 `.gitignore` 是否包含 `.env`、`.claude/settings.local.json`、`.claude/worktrees/`，没有就补上。
9. 更新 `docs/status.md`，跑 `python3 scripts/check_process.py`。

很小的项目（一两天能做完、只有自己用）可以更省：`docs/spec.md` 写半页；不分切片时，把 `docs/templates/slice.md` 和 `.claude/skills/slice/` 一起删掉；没有远程仓库可以先不配 CI，在 `CLAUDE.md` 写明以本机检查为准。告诉用户删了哪些。

最后告诉用户：定了什么、还有什么没定、S1 做完能看到什么。等用户同意后再写代码。
