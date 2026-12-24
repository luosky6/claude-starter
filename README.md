# new-project：Claude 新项目规则包

一个 Claude Code 个人技能。在新项目里输入 `/new-project <项目描述>`，它会装好规则和模板，问清需求，写出规格和第一个切片，等你同意后才写代码。

## 安装（每台电脑一次）

```bash
git clone git@github.com:luosky6/claude-starter.git ~/.claude/skills/new-project
```

更新：

```bash
git -C ~/.claude/skills/new-project pull
```

需要 bash、git、python3。装了 `gh` 并登录后，会话开始时会显示 CI 结果。Windows 要在 WSL 里用。

更新只影响之后新开的项目，已经装过的项目不会自动变。云端会话读不到个人技能，要先在本机装好并提交到项目里。

## 装好之后

| 指令 | 用途 |
|---|---|
| `/slice S1` | 做一个切片 |
| `/handoff` | 换会话前整理 |
| `/takeover` | 新会话接手 |
| `/kickoff` | 重新做一次需求访谈（`/new-project` 已包含） |

## 会装进项目的文件

| 文件 | 作用 |
|---|---|
| `CLAUDE.md`、`AGENTS.md` | 硬性规则、什么时候停下来问、完成的标准 |
| `docs/workflow.md` | 分级、切片流程、派工、交接、并行 |
| `docs/spec.md`、`docs/status.md`、`docs/decisions.md` | 范围和路线、当前状态、待复核的默认值 |
| `docs/templates/` | 切片和 ADR 模板 |
| `docs/ui.md`、`docs/release.md`、`docs/architecture.md` | 按需生成：有界面、要部署、模块多时才有 |
| `.claude/agents/` | 实现、审查、跑检查三个角色 |
| `.claude/skills/` | 上面四条指令 |
| `.claude/settings.json`、`.claude/hooks/` | 会话开始时报告仓库和 CI 状态；拦截常见的强制推送和读 `.env` |
| `scripts/check_process.py` | 文档过长、状态矛盾、高风险切片没有审查记录、界面没定稿、S1 的检查没接上时失败；待复核、待验收积压时提醒 |

## 设计原则

- 改动多大，流程就多重。小改动不写文档。
- 重要的规则要有自动检查，只写在文档里的容易被忽略。
- 一件事只写在一处。`CLAUDE.md` 只放长期有效的规则。
- 界面先定稿，再写前端。
- CI 全绿才算做完，用户看过才算完成。
- 高风险改动（钱、权限、并发、删除数据、迁移、对外发送）必须独立审查。
- 一个会话做一个切片，交接靠文件。

## 局限

- 强制推送的拦截只覆盖常见写法，重要分支还要在 GitHub 上开分支保护。
- 审查检查只能看有没有记录，不能证明真的审过。
- `reviewer` 和 `runner` 的"只读"靠提示词约束，它们有 Bash 权限。
- "10 条""3 个"这些上限是估的，可以在 `scripts/check_process.py` 里改。
