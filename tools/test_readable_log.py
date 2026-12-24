#!/usr/bin/env python3
"""Small regression tests for readable_log formatting and node label coverage."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from readable_log import NODE_LABELS, format_action_event, parse_log_line  # noqa: E402


def check(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def main() -> int:
    pipeline = json.loads((ROOT / "assets" / "resource" / "pipeline" / "main_story.json").read_text(encoding="utf-8"))
    missing = []
    for name, node in pipeline.items():
        if name.startswith("$"):
            continue
        action = node.get("action", "DoNothing")
        if action in ("Click", "StopTask") and name not in NODE_LABELS:
            missing.append(name)
    check(not missing, f"nodes without readable label: {missing}")

    sample_click = {
        "action_details": {
            "action": "Click", "action_id": 500000011, "box": [831, 575, 71, 28],
            "detail": {"contact": 0, "point": [862, 591], "pressure": 1},
            "name": "STORY_SCAN", "success": True,
        },
        "action_id": 500000011, "focus": None, "name": "STORY_SCAN", "task_id": 200000003,
    }
    out = format_action_event("Node.Action.Succeeded", sample_click)
    check(out is not None and "点击了" in out and "Scan" in out and "STORY_SCAN" in out and "(862, 591)" in out,
          f"unexpected click formatting: {out!r}")

    # DoNothing and framework-internal custom actions must stay silent.
    check(format_action_event("Node.Action.Succeeded", {"action_details": {"action": "DoNothing", "name": "Main"}, "name": "Main"}) is None,
          "DoNothing should be silent")
    check(format_action_event("Node.Action.Succeeded", {"action_details": {"action": "Custom", "name": "MFAA_QueueHold"}, "name": "MFAA_QueueHold"}) is None,
          "Custom should be silent")
    check(format_action_event("Node.Action.Starting", sample_click) is None, "Starting event should be silent")

    stop = format_action_event("Node.Action.Succeeded", {
        "action_details": {"action": "StopTask", "name": "STOP_DIFFICULTY_DONE", "detail": {}},
        "name": "STOP_DIFFICULTY_DONE",
    })
    check(stop is not None and "停止任务" in stop and "已选难度全部完成" in stop, f"unexpected stop formatting: {stop!r}")

    # BP option: upper 使用 = 耀光石 (100 each), lower 使用 = BP回复药 (1 each),
    # and StopTask when the user chose not to use any item.
    bp_stone = format_action_event("Node.Action.Succeeded", {
        "action_details": {"action": "Click", "box": [930, 228, 48, 28], "detail": {"point": [950, 240]}, "name": "BP_RECOVERY_USE"},
        "name": "BP_RECOVERY_USE",
    })
    check(bp_stone is not None and "耀光石" in bp_stone and "100" in bp_stone and "BP_RECOVERY_USE" in bp_stone,
          f"unexpected BP stone formatting: {bp_stone!r}")
    bp_medicine = format_action_event("Node.Action.Succeeded", {
        "action_details": {"action": "Click", "box": [930, 368, 48, 28], "detail": {"point": [950, 380]}, "name": "BP_RECOVERY_USE"},
        "name": "BP_RECOVERY_USE",
    })
    check(bp_medicine is not None and "BP回复药" in bp_medicine and "每次1" in bp_medicine and "耀光石" not in bp_medicine,
          f"unexpected BP medicine formatting: {bp_medicine!r}")
    bp_stop = format_action_event("Node.Action.Succeeded", {
        "action_details": {"action": "StopTask", "detail": {}, "name": "BP_RECOVERY_USE"},
        "name": "BP_RECOVERY_USE",
    })
    check(bp_stop is not None and "停止任务" in bp_stop and "BP不足" in bp_stop and "不使用道具" in bp_stop,
          f"unexpected BP stop formatting: {bp_stop!r}")

    unknown = format_action_event("Node.Action.Succeeded", {
        "action_details": {"action": "Click", "detail": {"point": [1, 2]}, "name": "NEW_CLICK_NODE"},
        "name": "NEW_CLICK_NODE",
    })
    check(unknown is not None and "NEW_CLICK_NODE" in unknown, "unknown click node should fall back to its name")

    line = ('[2026-12-24 15:40:49.414][INF][Px1][Tx2][Utils/EventDispatcher.hpp][L65] '
            '!!!OnEventNotify!!! [handle=true] [msg=Node.Action.Succeeded] '
            '[details=' + json.dumps(sample_click, ensure_ascii=False) + '] ')
    parsed = parse_log_line(line)
    check(parsed is not None and "15:40:49.414" in parsed and "Scan" in parsed, f"log line parse failed: {parsed!r}")

    click_nodes = [n for n, v in pipeline.items() if not n.startswith("$") and v.get("action") == "Click"]
    print(f"[OK] readable_log: {len(click_nodes)} Click nodes covered by {len(NODE_LABELS)} labels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
