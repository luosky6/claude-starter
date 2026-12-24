#!/usr/bin/env python3
"""流程检查：文档有没有过长、状态有没有互相矛盾。只用标准库。

用法：python3 scripts/check_process.py [--brief]
- 问题（过长、矛盾、没填完）：退出码 1，CI 会失败。
- 提醒（待复核、待验收积压）：只提示，不影响退出码，免得挡住修 bug 的提交。
--brief 只输出问题和提醒，不输出"通过"。
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIMITS = {"CLAUDE.md": 100, "AGENTS.md": 20, "docs/status.md": 60, "docs/spec.md": 300, "docs/workflow.md": 200}
CARD_LIMIT = 15
PENDING_LIMIT = 10
UNSEEN_LIMIT = 3
RECORD = re.compile(r"reviewer.*?审到\s*`?([0-9a-f]{7,40})`?.*?必须改\s*(\d+)")
STATES = {"未开始", "进行中", "待验收", "已完成", "已撤销"}


def text(rel: str) -> str:
    path = ROOT / rel
    return path.read_text(encoding="utf-8") if path.exists() else ""


def section(body: str, title: str) -> list[str]:
    """标题以 title 开头的二级小节里的非空行，不含注释。"""
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    match = re.search(rf"^## {re.escape(title)}[^\n]*\n(.*?)(?=^## |\Z)", body, re.S | re.M)
    return [line for line in match.group(1).splitlines() if line.strip()] if match else []


def commit_missing(sha: str) -> bool:
    """完整克隆里找不到这个提交时为真；浅克隆（多数 CI）里无法判断，返回假。"""

    def git(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)

    shallow = git("rev-parse", "--is-shallow-repository")
    if shallow.returncode != 0 or shallow.stdout.strip() != "false":
        return False
    return git("cat-file", "-e", f"{sha}^{{commit}}").returncode != 0


def review_problem(card: list[str]) -> str | None:
    """碰到高风险项的切片必须有审查记录（docs/workflow.md §1）。"""

    def field(name: str) -> str:
        return next((x.split("：", 1)[1].strip() for x in card if x.startswith(f"- {name}：")), "")

    risk, record = field("高风险项"), RECORD.search(field("审查"))
    if not risk or risk.startswith("（"):
        return "状态卡没填「高风险项」"
    if risk.rstrip("。") == "无":
        return None
    if not record:
        return "有高风险项，但「审查」不是「reviewer，审到 <提交号>，必须改 0」的格式"
    if int(record.group(2)) != 0:
        return f"审查还有 {record.group(2)} 条必须改"
    if commit_missing(record.group(1)):
        return f"审查记录里的提交 {record.group(1)} 不存在"
    return None


def ui_problem(card: list[str]) -> str | None:
    """有界面改动的切片必须先定稿（docs/ui.md）。"""
    ui = next((x.split("：", 1)[1].strip() for x in card if x.startswith("- 界面：")), "")
    if ui.rstrip("。") == "无" or re.match(r"已定稿\s*\d{4}-\d{2}-\d{2}", ui):
        return None
    return "「界面」没写「无」或「已定稿 YYYY-MM-DD」"


def main() -> int:
    problems: list[str] = []
    reminders: list[str] = []

    for rel, limit in LIMITS.items():
        lines = len(text(rel).splitlines())
        if lines > limit:
            problems.append(f"{rel} 有 {lines} 行，上限 {limit}：删掉过期的，或把细节移走")

    if "{{" in text("CLAUDE.md"):
        problems.append("CLAUDE.md 还有没填的 {{占位}}")

    road: dict[str, str] = {}
    for line in section(text("docs/spec.md"), "路线"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and re.match(r"^S\d+[a-z]?$", cells[0]):
            road[cells[0]] = cells[3]
            if cells[3] not in STATES:
                problems.append(f"docs/spec.md 路线表 {cells[0]} 的状态「{cells[3]}」不在约定的词里")

    for path in sorted((ROOT / "docs/slices").glob("S*.md")):
        body, sid = path.read_text(encoding="utf-8"), path.stem
        match = re.search(r"状态：\s*([^\s·]+)", body)
        state = match.group(1) if match else "没写"
        if sid not in road:
            problems.append(f"{sid} 不在 docs/spec.md 路线表里")
        elif road[sid] != state:
            problems.append(f"{sid} 状态不一致：切片文件写「{state}」，路线表写「{road[sid]}」")
        if state in {"待验收", "已完成"} and re.search(r"^\s*- \[ \]", body, re.M):
            problems.append(f"{sid} 标了「{state}」，但还有没勾的任务")
        card = section(body, "状态卡")
        if not card:
            problems.append(f"{sid} 没有状态卡")
        elif len(card) > CARD_LIMIT:
            problems.append(f"{sid} 状态卡有 {len(card)} 行，上限 {CARD_LIMIT}")
        ui = ui_problem(card)
        if ui and state in {"待验收", "已完成"}:
            problems.append(f"{sid} {ui}")
        elif ui and state == "进行中":
            reminders.append(f"{sid} 界面还没定稿：先不写前端")
        if state in {"待验收", "已完成"} and (problem := review_problem(card)):
            problems.append(f"{sid} {problem}")

    if road.get("S1") in {"待验收", "已完成"} and "S1 接上" in re.sub(r"<!--.*?-->", "", text("CLAUDE.md"), flags=re.S):
        problems.append("S1 已做完，但 CLAUDE.md 里还有写着「S1 接上」的检查没接")

    pending = len(re.findall(r"^\|\s*\d+\s*\|", text("docs/decisions.md"), re.M))
    if pending > PENDING_LIMIT:
        reminders.append(f"待复核的决定有 {pending} 条，上限 {PENDING_LIMIT}：先请用户过一遍")

    unseen = [sid for sid, state in road.items() if state == "待验收"]
    if len(unseen) > UNSEEN_LIMIT:
        reminders.append(f"待验收的切片有 {len(unseen)} 个（{'、'.join(unseen)}），上限 {UNSEEN_LIMIT}：先请用户试用")

    if reminders:
        print("流程提醒：")
        print("\n".join(f"- {r}" for r in reminders))

    if problems:
        print("流程检查发现的问题：")
        print("\n".join(f"- {p}" for p in problems))
        return 1
    if "--brief" not in sys.argv:
        print("流程检查通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
