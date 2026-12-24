---
name: new-project
description: 给新项目装上规则包（CLAUDE.md、流程文档、agent、指令、检查脚本），再访谈需求、写规格
argument-hint: <项目描述>
disable-model-invocation: true
---

项目描述：$ARGUMENTS

1. 确认当前目录就是要用的项目目录。如果是用户主目录，或者明显是别的东西，停下来问。不是 git 仓库就先 `git init -b main`。
2. 运行 `bash "${CLAUDE_SKILL_DIR}/install.sh" .`。已有的文件不会被覆盖。
3. 有被跳过的文件，就拿 `${CLAUDE_SKILL_DIR}/files/` 里的对应版本和现有的比较，列出建议合并的内容，用户同意后再合并。不要直接替换。
4. 读 `.claude/skills/kickoff/SKILL.md`，把上面的项目描述当作它的参数，按它的步骤继续。

安装完这一步，新装的指令和会话开始时的检查要重新启动 Claude 才生效，最后提醒用户。
