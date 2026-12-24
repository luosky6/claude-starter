#!/usr/bin/env bash
# 把规则包装进一个项目。已存在的文件不覆盖，只提示。
# 用法：bash install.sh <项目目录>
set -euo pipefail
src="$(cd "$(dirname "${BASH_SOURCE[0]}")/files" && pwd)"
[ $# -eq 1 ] && [ -d "$1" ] || { echo "用法：bash install.sh <已存在的项目目录>" >&2; exit 2; }
dest="$(cd "$1" && pwd)"
skipped=0
while IFS= read -r -d '' f; do
  rel="${f#"$src"/}"
  out="${rel/#dot-claude/.claude}"
  out="${out%.tmpl}"
  if [ -e "$dest/$out" ]; then
    echo "跳过（已存在）：$out"; skipped=$((skipped + 1)); continue
  fi
  mkdir -p "$dest/$(dirname "$out")"
  cp -p "$f" "$dest/$out"
  echo "写入：$out"
done < <(find "$src" -type f -not -path '*/__pycache__/*' -print0)
[ "$skipped" -eq 0 ] || echo "有 $skipped 个文件已存在，没有覆盖，请手工合并。"
echo "下一步：在 $dest 里启动 claude，输入 /kickoff <项目描述>（用 /new-project 安装的会自动继续）"
