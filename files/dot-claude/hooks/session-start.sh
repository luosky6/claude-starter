#!/usr/bin/env bash
# 会话开始时，把仓库的真实状态告诉 Claude，避免只相信文档里写的进度。
# 只读；任何一步失败都不影响会话启动。
cd "${CLAUDE_PROJECT_DIR:-.}" 2>/dev/null || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

limit() { if command -v timeout >/dev/null 2>&1; then timeout 8 "$@"; else "$@"; fi; }

branch=$(git branch --show-current)
echo "## 仓库实际状态（自动生成）"
echo "- 分支：${branch:-（未在分支上）}，最新提交：$(git log -1 --format='%h %s' 2>/dev/null || echo 无)"
echo "- 未提交文件：$(git status --porcelain | wc -l | tr -d ' ') 个"

if command -v gh >/dev/null 2>&1 && git remote get-url origin >/dev/null 2>&1; then
  # 看主分支：每个工作流取最近一次有结论的结果，有一个失败就是红。
  main=$(git symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null); main=${main#origin/}; main=${main:-main}
  ci=$(limit gh run list --branch "$main" --limit 30 --json conclusion,headSha,workflowName --jq '
    [.[] | select(.conclusion | IN("success","failure","timed_out","startup_failure"))]
    | group_by(.workflowName) | map(.[0])
    | if length == 0 then "" else
        (map(select(.conclusion != "success"))) as $bad
        | if ($bad | length) > 0 then "red " + ($bad | map(.workflowName + "@" + .headSha[0:7]) | join("、"))
          else "green " + .[0].headSha[0:7] end
      end' 2>/dev/null)
  case "$ci" in
    green*) echo "- $main 的 CI：绿（${ci#green }）" ;;
    red*) echo "- $main 的 CI：**红**（${ci#red }）。先修 CI，不开新切片。" ;;
    *) echo "- $main 的 CI：没查到结果" ;;
  esac
fi

[ -f scripts/check_process.py ] && python3 scripts/check_process.py --brief 2>/dev/null
exit 0
