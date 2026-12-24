#!/usr/bin/env python3
"""Human-readable action log for the IMYS story bot.

Two ways to get the friendly click lines:
  1. `main.py run` / `run.bat` prints them to the console and to
     `logs/<run>/readable.log` (via a MaaFramework ContextEventSink).
  2. `python readable_log.py --log <maafw.log> [--follow]` translates an
     existing MaaFramework debug log (including MFAAvalonia's
     `debug/maafw.log`) without touching the GUI.

Only successful Click/StopTask action events are shown; DoNothing and internal
framework actions are ignored. Cost is one dict lookup + one line write per
action. No screenshots are taken or saved here.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Iterable, Iterator, Optional

ROOT = Path(__file__).resolve().parent

# Node id in assets/resource/pipeline/main_story.json -> readable description.
NODE_LABELS: dict[str, str] = {
    "LOAD_ERROR_RETRY": "再読み込み（读取错误：重试）",
    "CONNECTION_ERROR_RETRY": "リトライ（连接错误：重试）",
    "DOWNLOAD_ERROR_CONFIRM": "確認（下载错误：返回标题）",
    "EXIT_CANCEL": "いいえ（取消退出游戏）",
    "FIRST_LAUNCH_CONFIRM": "確認（首次启动：保留默认音量）",
    "COMM_ERROR_CONFIRM": "確認（通信错误）",
    "TITLE_STANDBY_TAP": "轻点画面（跳过标题待机动画）",
    "TITLE_START": "ゲームスタート（进入游戏）",
    "BOND_UP_CLOSE": "閉じる（关闭関係値上昇）",
    "REWARD_CLOSE": "閉じる（关闭初回报酬）",
    "BP_RECOVERED_CLOSE": "閉じる（BP回复完成提示）",
    "BP_RECOVERY_USE": "使用（恢复BP）",
    "SHOP_LIMITED_CLOSE": "閉じる（关闭限定商店广告）",
    "LEVEL_UP_CONTINUE": "轻点画面（冥王技能等级UP）",
    "PLAYER_LEVEL_UP_CLOSE": "閉じる（冥王LvUP提示）",
    "SKILL_USES_UP_CONTINUE": "轻点画面（冥王技能使用次数UP）",
    "RESULT_NEXT": "次へ（结算继续）",
    "BATTLE_FAIL_RETRY": "再挑戦（战败重试）",
    "FORMATION_CONFIRM": "決定（确认编队）",
    "SORTIE": "出撃（开始关卡）",
    "RESULT_NEXT_QUEST": "次のクエスト（下一关）",
    "RESULT_QUEST_SELECT": "クエスト選択（返回选关）",
    "STORY_SINGLE_CHOICE": "剧情单选项",
    "STORY_DOUBLE_CHOICE": "剧情双选项（第一项）",
    "STORY_SCAN": "Scan（快进剧情）",
    "HOME_SORTIE": "出撃（主页入口）",
    "MAIN_STORY": "メインストーリー（主线入口）",
    "CHAPTER_10": "10章 果実（章节卡片）",
    "PICK_EPISODE": "选择未通关的第一话",
    "TO_HARD": "切换到困难难度（ハード）",
    "GO_EX_FROM_NORMAL": "切换到超困难难度（EXハード）",
    "TO_EX": "切换到超困难难度（EXハード）",
    "START_QUEST": "開始（进入关卡）",
    "NEXT_CHAPTER": "下一章 →",
    "STOP_DIFFICULTY_DONE": "已选难度全部完成，停止任务",
    "BATTLE_MODE_SEMI": "切换战斗模式：セミオート",
    "BATTLE_MODE_MANUAL": "切换战斗模式：手動",
    "BATTLE_MODE_COMMAND": "切换战斗模式：コマンド",
}

# MaaFramework's debug maafw.log event line:
# [2026-...][INF]...[msg=Node.Action.Succeeded] [details={...}]
_LOG_EVENT_RE = re.compile(r"\[msg=([^\]]+)\]\s+\[details=(.*)\]\s*$")
_LOG_TIME_RE = re.compile(r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}(?:\.\d+)?)\]")


def format_action_event(msg: str, details: dict) -> Optional[str]:
    """Translate one MaaFramework notification to a readable line (or None)."""
    if msg != "Node.Action.Succeeded":
        return None
    ad = details.get("action_details") or {}
    action = ad.get("action") or ""
    name = str(details.get("name") or ad.get("name") or "?")
    label = NODE_LABELS.get(name, name)
    if name == "BP_RECOVERY_USE":
        if action == "StopTask":
            label = "BP不足，不使用道具"
        elif action == "Click":
            point = (ad.get("detail") or {}).get("point")
            box = ad.get("box")
            y = None
            if isinstance(point, (list, tuple)) and len(point) >= 2:
                y = point[1]
            elif isinstance(box, (list, tuple)) and len(box) >= 4:
                y = box[1] + box[3] / 2
            if y is not None and y < 300:
                label = "使用 フレアライト（耀光石，每次100）"
            else:
                label = "使用 BP回复药（每次1）"

    if action == "DoNothing" or action == "Custom":
        return None
    if action == "Click":
        point = (ad.get("detail") or {}).get("point")
        tail = f" @ ({point[0]}, {point[1]})" if isinstance(point, (list, tuple)) and len(point) >= 2 else ""
        return f"点击了「{label}」({name}){tail}"
    if action == "StopTask":
        return f"停止任务：{label} ({name})"
    if action:
        return f"执行 {action}：{label} ({name})"
    return None


def parse_log_line(line: str) -> Optional[str]:
    """Return a formatted readable line for one maafw.log line, or None."""
    m = _LOG_EVENT_RE.search(line)
    if not m:
        return None
    msg, raw_details = m.group(1), m.group(2)
    try:
        details = json.loads(raw_details)
    except Exception:
        return None
    text = format_action_event(msg, details)
    if not text:
        return None
    tm = _LOG_TIME_RE.match(line)
    if tm:
        # Keep HH:MM:SS(.mmm) for readability.
        stamp = tm.group(1).split(" ", 1)[-1]
        return f"[{stamp}] {text}"
    return text


def iter_readable_lines(lines: Iterable[str]) -> Iterator[str]:
    for line in lines:
        out = parse_log_line(line)
        if out:
            yield out


def read_file(path: Path, from_start: bool = True) -> None:
    pos = 0
    if not from_start and path.exists():
        pos = path.stat().st_size
    with path.open("r", encoding="utf-8", errors="replace") as f:
        if pos:
            f.seek(pos)
        for out in iter_readable_lines(f):
            print(out, flush=True)


def follow_file(path: Path, from_start: bool = False, interval: float = 0.3) -> None:
    """Like tail -f: translate complete new lines as they are appended."""
    print(f"[logwatch] 等待新动作：{path}", flush=True)
    pos = 0
    if not from_start and path.exists():
        pos = path.stat().st_size
    while True:
        try:
            if path.exists():
                if path.stat().st_size < pos:
                    pos = 0  # rotated or truncated
                with path.open("r", encoding="utf-8", errors="replace") as f:
                    f.seek(pos)
                    while True:
                        line = f.readline()
                        if not line:
                            break
                        if not line.endswith("\n"):
                            # incomplete last line; rewind to before it
                            break
                        out = parse_log_line(line)
                        if out:
                            print(out, flush=True)
                    pos = f.tell()
        except OSError:
            pass
        time.sleep(interval)


def resolve_default_log() -> Optional[Path]:
    logs = sorted((ROOT / "logs").glob("*/maafw.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    return logs[0] if logs else None


def main(argv: Optional[list[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    p = argparse.ArgumentParser(description="Translate MaaFramework action logs to readable lines")
    p.add_argument("--log", "-l", default=None, help="path to maafw.log (default: newest logs/*/maafw.log)")
    p.add_argument("--follow", "-f", action="store_true", help="keep watching and print new lines (tail -f)")
    p.add_argument("--from-start", action="store_true", help="with --follow, also print existing lines")
    args = p.parse_args(argv)
    path = Path(args.log) if args.log else resolve_default_log()
    if path is None:
        print("找不到 maafw.log；用 --log 指定路径", file=sys.stderr)
        return 2
    if args.follow:
        follow_file(path, from_start=args.from_start)
        return 0
    if not path.exists():
        print(f"找不到日志：{path}", file=sys.stderr)
        return 2
    read_file(path, from_start=not args.follow)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
