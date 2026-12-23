"""Regression test for the story pipeline.

Every reference screenshot is run through a tiny static dispatcher:
  Main.next -> first matching node -> that node's next -> ...
Only nodes actually reachable through that chain are counted.  This matters for
PICK_EPISODE (episode_clear with inverse=true): its template is absent on story,
battle and loading screens too, but the node is only in QUEST_SELECT.next and
NORMAL_READY.next, so it must never become reachable there.

Run:
    C:\\Users\\mo127\\AppData\\Local\\Programs\\Python\\Python312\\python.exe tools\\test_pipeline_expectations.py
Exit code 0 = pass.  This is an offline template-matching check, not a live run.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_checker():
    spec = importlib.util.spec_from_file_location("check_pipeline", ROOT / "tools" / "check_pipeline.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


cp = _load_checker()
PIPE = json.loads(cp.PIPE.read_text(encoding="utf-8"))

# (subfolder under ref/, filename) -> nodes that become reachable from Main.next
# when the static screenshot is held still.
EXPECTED = {
    ("normalized", "01_main_story_card.png"): {"MAIN_STORY"},
    ("normalized", "02_chapters.png"): {"CHAPTER_10"},
    # Partial crop (439x545): does not contain 開始, so it is not dispatchable.
    ("normalized", "03_difficulty_list.png"): set(),
    ("normalized", "04_story_scan_a.png"): {"STORY_SCAN"},
    ("normalized", "05_battle.png"): {"BATTLE_MODE_AUTO"},
    ("normalized", "06_reward_popup.png"): {"REWARD_CLOSE"},
    ("normalized", "07_result_next.png"): {"RESULT_NEXT"},
    ("normalized", "08_story_scan_b.png"): {"STORY_SCAN"},
    ("normalized", "09_sortie_confirm.png"): {"SORTIE"},
    ("batch2/normalized", "battle_auto.png"): {"BATTLE_MODE_AUTO"},
    ("batch2/normalized", "battle_command.png"): {"BATTLE_MODE_COMMAND"},
    ("batch2/normalized", "battle_fail.png"): {"BATTLE_FAIL_RETRY"},
    ("batch2/normalized", "battle_manual.png"): {"BATTLE_MODE_MANUAL"},
    ("batch2/normalized", "battle_semi.png"): {"BATTLE_MODE_SEMI"},
    ("batch2/normalized", "chapters.png"): {"CHAPTER_10"},
    ("batch2/normalized", "formation.png"): {"FORMATION_CONFIRM"},
    ("batch2/normalized", "home.png"): {"HOME_SORTIE"},
    ("batch2/normalized", "loading.png"): set(),
    ("batch2/normalized", "quest_select.png"): {
        "QUEST_SELECT", "PICK_EPISODE", "START_QUEST"
    },
    ("batch2/normalized", "sortie_select.png"): {"MAIN_STORY"},
    ("batch2/normalized", "story_dialogue.png"): {"STORY_SCAN"},
    ("batch3/normalized", "result_next_quest.png"): {"RESULT_NEXT_QUEST"},
    # On 续关画面 the result screen's 次のクエスト is still visible, so several
    # templates hit; SORTIE (出撃) must win first.
    ("batch3/normalized", "next_sortie_confirm.png"): {"SORTIE"},
    ("batch4/normalized", "story_dialogue_dark.png"): {"STORY_SCAN"},
    # Batch 5: first-clear reward, level-up interstitial, limited-shop promo,
    # and quest-select on Hard difficulty.
    ("batch5/normalized", "reward_first.png"): {"REWARD_CLOSE"},
    ("batch5/normalized", "level_up.png"): {"LEVEL_UP_CONTINUE"},
    # The popup covers 開始, so QUEST_SELECT does not fire and PICK_EPISODE is
    # never reached even though its inverse template would match.
    ("batch5/normalized", "shop_popup.png"): {"SHOP_LIMITED_CLOSE"},
    ("batch5/normalized", "hard_difficulty.png"): {
        "QUEST_SELECT", "PICK_EPISODE", "START_QUEST"
    },
    ("batch6/normalized", "bp_recovery.png"): {"BP_RECOVERY_USE"},
    # Batch 7: final-result screen without 次のクエスト, three all-CLEAR
    # difficulty screens, new chapter (Normal), BP recovery over result,
    # cleared-story Skip screens.
    ("batch7/normalized", "story_cleared.png"): {"STORY_SCAN"},
    ("batch7/normalized", "story_skip_confirm.png"): {"STORY_SCAN"},
    ("batch7/normalized", "ex_hard.png"): {
        "QUEST_SELECT", "TOP_CLEARED", "NEXT_CHAPTER"
    },
    ("batch7/normalized", "bp_recovery_sortie.png"): {"BP_RECOVERY_USE"},
    ("batch7/normalized", "bp_recovery_result.png"): {"BP_RECOVERY_USE"},
    ("batch7/normalized", "result_final_no_next.png"): {"RESULT_QUEST_SELECT"},
    ("batch7/normalized", "menu.png"): set(),
    ("batch7/normalized", "new_chapter.png"): {
        "QUEST_SELECT", "PICK_EPISODE", "START_QUEST"
    },
    ("batch7/normalized", "normal_all_clear.png"): {
        "QUEST_SELECT", "TOP_CLEARED", "TO_HARD"
    },
    ("batch7/normalized", "hard_all_clear.png"): {
        "QUEST_SELECT", "TOP_CLEARED", "TO_EX"
    },
    ("batch7/normalized", "ex_all_clear.png"): {
        "QUEST_SELECT", "TOP_CLEARED", "NEXT_CHAPTER"
    },
    # Batch 8: startup / error / title recovery screens.
    ("batch8/normalized", "load_error.png"): {"LOAD_ERROR_RETRY"},
    ("batch8/normalized", "download_error.png"): {"DOWNLOAD_ERROR_CONFIRM"},
    ("batch8/normalized", "title.png"): {"TITLE_START"},
    ("batch8/normalized", "exit_confirm.png"): {"EXIT_CANCEL"},
    ("batch8/normalized", "first_launch.png"): {"FIRST_LAUNCH_CONFIRM"},
    ("batch9/normalized", "comm_error.png"): {"COMM_ERROR_CONFIRM"},
    ("batch10/normalized", "opening_animation.png"): {"TITLE_STANDBY_TAP"},
    ("batch11/normalized", "connection_error.png"): {"CONNECTION_ERROR_RETRY"},
    ("batch11/normalized", "skill_uses_up.png"): {"SKILL_USES_UP_CONTINUE"},
    ("batch11/normalized", "communicating.png"): {"COMMUNICATING_WAIT"},
    # Batch 12: 冥王LvUP popup and special-boss result without 次のクエスト.
    ("batch12/normalized", "player_level_up.png"): {"PLAYER_LEVEL_UP_CLOSE"},
    ("batch12/normalized", "special_boss_result.png"): {"RESULT_QUEST_SELECT"},
}

EXPECTED_WINNER = {
    ("batch3/normalized", "result_next_quest.png"): "RESULT_NEXT_QUEST",
    ("batch3/normalized", "next_sortie_confirm.png"): "SORTIE",
    ("batch2/normalized", "quest_select.png"): "QUEST_SELECT",
    ("batch5/normalized", "hard_difficulty.png"): "QUEST_SELECT",
    ("batch5/normalized", "shop_popup.png"): "SHOP_LIMITED_CLOSE",
    ("batch6/normalized", "bp_recovery.png"): "BP_RECOVERY_USE",
    ("batch7/normalized", "story_cleared.png"): "STORY_SCAN",
    ("batch7/normalized", "story_skip_confirm.png"): "STORY_SCAN",
    ("batch7/normalized", "bp_recovery_sortie.png"): "BP_RECOVERY_USE",
    ("batch7/normalized", "bp_recovery_result.png"): "BP_RECOVERY_USE",
    ("batch7/normalized", "result_final_no_next.png"): "RESULT_QUEST_SELECT",
    ("batch7/normalized", "new_chapter.png"): "QUEST_SELECT",
    ("batch7/normalized", "normal_all_clear.png"): "QUEST_SELECT",
    ("batch7/normalized", "hard_all_clear.png"): "QUEST_SELECT",
    ("batch7/normalized", "ex_all_clear.png"): "QUEST_SELECT",
    ("batch7/normalized", "ex_hard.png"): "QUEST_SELECT",
    ("batch8/normalized", "load_error.png"): "LOAD_ERROR_RETRY",
    ("batch8/normalized", "download_error.png"): "DOWNLOAD_ERROR_CONFIRM",
    ("batch8/normalized", "title.png"): "TITLE_START",
    ("batch8/normalized", "exit_confirm.png"): "EXIT_CANCEL",
    ("batch8/normalized", "first_launch.png"): "FIRST_LAUNCH_CONFIRM",
    ("batch9/normalized", "comm_error.png"): "COMM_ERROR_CONFIRM",
    ("batch10/normalized", "opening_animation.png"): "TITLE_STANDBY_TAP",
    ("batch11/normalized", "connection_error.png"): "CONNECTION_ERROR_RETRY",
    ("batch11/normalized", "skill_uses_up.png"): "SKILL_USES_UP_CONTINUE",
    ("batch11/normalized", "communicating.png"): "COMMUNICATING_WAIT",
    ("batch12/normalized", "player_level_up.png"): "PLAYER_LEVEL_UP_CLOSE",
    ("batch12/normalized", "special_boss_result.png"): "RESULT_QUEST_SELECT",
}


def first_hit(names: list[str], hits: set[str]) -> str | None:
    for name in names:
        if name in hits:
            return name
    return None


def check_structure() -> list[str]:
    errs: list[str] = []
    for name, node in PIPE.items():
        if name.startswith("$"):
            continue
        for key in ("next", "on_error"):
            for target in node.get(key, []):
                tname = target if isinstance(target, str) else target.get("name")
                if tname not in PIPE:
                    errs.append(f"{name}.{key} refers to missing node {tname!r}")
        tpl = node.get("template")
        if tpl:
            p = cp.IMG_ROOT / tpl
            if not p.exists():
                errs.append(f"{name}: template missing {p}")
    if "Main" not in PIPE:
        errs.append("entry node Main missing")
    master = PIPE["Main"]["next"]
    if len(master) != len(set(master)):
        errs.append("Main.next has duplicate entries")
    for guarded in ("NEXT_CHAPTER", "TOP_CLEARED", "PICK_EPISODE", "NORMAL_READY"):
        if guarded in master:
            errs.append(f"{guarded} must not be in Main.next; it is only reached through a guarded next list")
    if "PICK_EPISODE" in PIPE.get("START_QUEST", {}).get("next", []):
        errs.append("PICK_EPISODE must not be in START_QUEST.next/AFTER_START; it is only in QUEST_SELECT.next / NORMAL_READY.next")
    if PIPE.get("QUEST_SELECT", {}).get("next") != ["TOP_CLEARED", "PICK_EPISODE"]:
        errs.append("QUEST_SELECT.next should check TOP_CLEARED then PICK_EPISODE")
    if PIPE.get("TOP_CLEARED", {}).get("next") != ["TO_HARD", "TO_EX", "NEXT_CHAPTER"]:
        errs.append("TOP_CLEARED.next should route TO_HARD / TO_EX / NEXT_CHAPTER")
    pick = PIPE.get("PICK_EPISODE", {})
    top = PIPE.get("TOP_CLEARED", {})
    if pick.get("inverse") is not True or pick.get("template") != "template/episode_clear.png":
        errs.append("PICK_EPISODE must be episode_clear with inverse=true")
    if top.get("template") != "template/episode_clear.png" or pick.get("roi") != top.get("roi"):
        errs.append("PICK_EPISODE and TOP_CLEARED must share the same episode_clear template and top-row ROI")
    if PIPE.get("NORMAL_READY", {}).get("next") != ["PICK_EPISODE"]:
        errs.append("NORMAL_READY.next should be [PICK_EPISODE]")
    start_next = PIPE.get("START_QUEST", {}).get("next", [])
    if not start_next or start_next[-1] != "QUEST_SELECT":
        errs.append("START_QUEST.next/AFTER_START should end with QUEST_SELECT as the missed-click retry guard")
    for tab_node in ("TO_HARD", "TO_EX"):
        if PIPE.get(tab_node, {}).get("next") != master:
            errs.append(f"{tab_node}.next should return to MASTER")
    if "RESULT_NEXT_QUEST" in master and "RESULT_QUEST_SELECT" in master:
        if master.index("RESULT_NEXT_QUEST") > master.index("RESULT_QUEST_SELECT"):
            errs.append("RESULT_NEXT_QUEST must be checked before RESULT_QUEST_SELECT")
    if "PLAYER_LEVEL_UP_CLOSE" not in master:
        errs.append("PLAYER_LEVEL_UP_CLOSE missing from Main.next")
    if "BP_RECOVERY_USE" in PIPE and "BP_RECOVERY_USE" in PIPE["BP_RECOVERY_USE"].get("next", []):
        errs.append("BP_RECOVERY_USE must not be in its own next list (would spend multiple bottles on a lingering popup)")
    if "NEXT_CHAPTER" in PIPE:
        nxt = PIPE["NEXT_CHAPTER"].get("next", [])
        if "QUEST_SELECT" in nxt or "NEXT_CHAPTER" in nxt:
            errs.append("NEXT_CHAPTER.next must not contain QUEST_SELECT/NEXT_CHAPTER (a lagging old EX frame would click the arrow again)")
        if first_hit(nxt, {"NORMAL_READY"}) != "NORMAL_READY":
            errs.append("NEXT_CHAPTER.next should wait for NORMAL_READY")
    return errs


def check_transition_guards(
    raw_by_ref: dict[tuple[str, str], set[str]],
    fired_by_ref: dict[tuple[str, str], set[str]],
) -> list[str]:
    """Guard the CLEAR/NEW difficulty fix (user BUG.txt 2026-12-23).

    raw_by_ref contains every TemplateMatch node that would match on its own
    (inverse nodes count as matching when the template is absent).
    fired_by_ref contains only nodes reachable through Main.next / next chains.
    """
    errs: list[str] = []
    master = PIPE["Main"]["next"]
    refs = {
        "quest": ("batch2/normalized", "quest_select.png"),
        "hard": ("batch5/normalized", "hard_difficulty.png"),
        "story": ("batch2/normalized", "story_dialogue.png"),
        "normal_clear": ("batch7/normalized", "normal_all_clear.png"),
        "hard_clear": ("batch7/normalized", "hard_all_clear.png"),
        "ex_clear": ("batch7/normalized", "ex_all_clear.png"),
        "ex_hard": ("batch7/normalized", "ex_hard.png"),
        "new_chapter": ("batch7/normalized", "new_chapter.png"),
        "final": ("batch7/normalized", "result_final_no_next.png"),
        "special": ("batch12/normalized", "special_boss_result.png"),
        "player_level": ("batch12/normalized", "player_level_up.png"),
        "bp_result": ("batch7/normalized", "bp_recovery_result.png"),
        "skip_confirm": ("batch7/normalized", "story_skip_confirm.png"),
        "comm_error": ("batch9/normalized", "comm_error.png"),
        "load_error": ("batch8/normalized", "load_error.png"),
        "download_error": ("batch8/normalized", "download_error.png"),
        "title": ("batch8/normalized", "title.png"),
        "exit_confirm": ("batch8/normalized", "exit_confirm.png"),
        "first_launch": ("batch8/normalized", "first_launch.png"),
        "opening": ("batch10/normalized", "opening_animation.png"),
        "connection_error": ("batch11/normalized", "connection_error.png"),
        "skill_uses_up": ("batch11/normalized", "skill_uses_up.png"),
        "communicating": ("batch11/normalized", "communicating.png"),
    }
    raw = {key: raw_by_ref[ref] for key, ref in refs.items()}
    fired = {key: fired_by_ref[ref] for key, ref in refs.items()}

    cases = [
        ("PICK_EPISODE is episode_clear inverse on the top-row ROI",
         PIPE["PICK_EPISODE"].get("inverse") is True
         and PIPE["PICK_EPISODE"].get("template") == "template/episode_clear.png"
         and PIPE["PICK_EPISODE"].get("roi") == PIPE["TOP_CLEARED"].get("roi")),
        ("PICK_EPISODE / TOP_CLEARED / NORMAL_READY are not in Main.next",
         all(n not in master for n in ("PICK_EPISODE", "TOP_CLEARED", "NORMAL_READY"))),
        ("PICK_EPISODE is not in START_QUEST.next/AFTER_START",
         "PICK_EPISODE" not in PIPE["START_QUEST"]["next"]),
        ("START_QUEST.next/AFTER_START ends with QUEST_SELECT as the retry guard",
         PIPE["START_QUEST"]["next"][-1] == "QUEST_SELECT"),
        ("QUEST_SELECT.next checks TOP_CLEARED then PICK_EPISODE",
         PIPE["QUEST_SELECT"]["next"] == ["TOP_CLEARED", "PICK_EPISODE"]),
        ("TOP_CLEARED.next is [TO_HARD, TO_EX, NEXT_CHAPTER]",
         PIPE["TOP_CLEARED"]["next"] == ["TO_HARD", "TO_EX", "NEXT_CHAPTER"]),
        ("NORMAL_READY.next is [PICK_EPISODE]",
         PIPE["NORMAL_READY"]["next"] == ["PICK_EPISODE"]),
        ("TO_HARD/TO_EX return to MASTER",
         PIPE["TO_HARD"]["next"] == master and PIPE["TO_EX"]["next"] == master),
        ("On story dialogue, raw inverse PICK_EPISODE would match but is NOT reachable",
         "PICK_EPISODE" in raw["story"] and "PICK_EPISODE" not in fired["story"]),
        ("Story dialogue fires STORY_SCAN only",
         fired["story"] == {"STORY_SCAN"}),
        ("Normal + NEW quest_select fires QUEST_SELECT -> PICK_EPISODE -> START_QUEST only",
         fired["quest"] == {"QUEST_SELECT", "PICK_EPISODE", "START_QUEST"}),
        ("Hard + NEW quest_select picks PICK_EPISODE (not TO_EX)",
         fired["hard"] == {"QUEST_SELECT", "PICK_EPISODE", "START_QUEST"}),
        ("Fresh new chapter (Normal + NEW) picks PICK_EPISODE",
         fired["new_chapter"] == {"QUEST_SELECT", "PICK_EPISODE", "START_QUEST"}),
        ("Normal all-CLEAR fires TOP_CLEARED -> TO_HARD, never PICK_EPISODE",
         fired["normal_clear"] == {"QUEST_SELECT", "TOP_CLEARED", "TO_HARD"}
         and "PICK_EPISODE" not in raw["normal_clear"]),
        ("Hard all-CLEAR fires TOP_CLEARED -> TO_EX, never PICK_EPISODE",
         fired["hard_clear"] == {"QUEST_SELECT", "TOP_CLEARED", "TO_EX"}
         and "PICK_EPISODE" not in raw["hard_clear"]),
        ("EX all-CLEAR fires TOP_CLEARED -> NEXT_CHAPTER only",
         fired["ex_clear"] == {"QUEST_SELECT", "TOP_CLEARED", "NEXT_CHAPTER"}),
        ("EX + first episode CLEAR fires NEXT_CHAPTER (same rule as all-CLEAR screenshot)",
         fired["ex_hard"] == {"QUEST_SELECT", "TOP_CLEARED", "NEXT_CHAPTER"}),
        ("NEXT_CHAPTER.next waits (no hit) on a lingering old EX all-CLEAR frame",
         first_hit(PIPE["NEXT_CHAPTER"]["next"], raw["ex_clear"]) is None),
        ("NEXT_CHAPTER.next picks NORMAL_READY on the fresh new chapter screen",
         first_hit(PIPE["NEXT_CHAPTER"]["next"], raw["new_chapter"]) == "NORMAL_READY"),
        ("After clicking NEXT_CHAPTER, its next list cannot loop back to NORMAL_READY/QUEST_SELECT on old frames",
         "QUEST_SELECT" not in PIPE["NEXT_CHAPTER"]["next"]
         and "NEXT_CHAPTER" not in PIPE["NEXT_CHAPTER"]["next"]),
        ("Missed START click on lingering quest_select falls through AFTER_START to QUEST_SELECT",
         first_hit(PIPE["START_QUEST"]["next"], raw["quest"]) == "QUEST_SELECT"),
        ("After START click, story screen picks STORY_SCAN before QUEST_SELECT",
         first_hit(PIPE["START_QUEST"]["next"], raw["story"]) == "STORY_SCAN"),
        ("PICK_EPISODE.next picks START_QUEST first on quest_select",
         first_hit(PIPE["PICK_EPISODE"]["next"], raw["quest"]) == "START_QUEST"),
        ("PICK_EPISODE.next falls back to STORY_SCAN if story already appeared",
         first_hit(PIPE["PICK_EPISODE"]["next"], raw["story"]) == "STORY_SCAN"),
        ("Main.next picks RESULT_QUEST_SELECT on final result without 次のクエスト",
         first_hit(master, raw["final"]) == "RESULT_QUEST_SELECT"),
        ("Main.next picks RESULT_QUEST_SELECT on special-boss result without 次のクエスト",
         first_hit(master, raw["special"]) == "RESULT_QUEST_SELECT"),
        ("Main.next picks PLAYER_LEVEL_UP_CLOSE on the 冥王LvUP！ popup",
         first_hit(master, raw["player_level"]) == "PLAYER_LEVEL_UP_CLOSE"),
        ("Main.next picks BP_RECOVERY_USE on BP popup over the result screen",
         first_hit(master, raw["bp_result"]) == "BP_RECOVERY_USE"),
        ("BP_RECOVERY_USE.next drops itself after spending one bottle",
         "BP_RECOVERY_USE" not in PIPE["BP_RECOVERY_USE"]["next"]
         and "QUEST_SELECT" in PIPE["BP_RECOVERY_USE"]["next"]),
        ("Main.next picks COMM_ERROR_CONFIRM on 通信エラー even though result buttons are visible behind it",
         first_hit(master, raw["comm_error"]) == "COMM_ERROR_CONFIRM"),
        ("Main.next should pick LOAD_ERROR_RETRY on 読み込みエラー",
         first_hit(master, raw["load_error"]) == "LOAD_ERROR_RETRY"),
        ("Main.next should pick DOWNLOAD_ERROR_CONFIRM on ダウンロードエラー",
         first_hit(master, raw["download_error"]) == "DOWNLOAD_ERROR_CONFIRM"),
        ("Main.next should pick EXIT_CANCEL on ゲームを終了します confirm",
         first_hit(master, raw["exit_confirm"]) == "EXIT_CANCEL"),
        ("Main.next should pick FIRST_LAUNCH_CONFIRM on the first-launch audio notice",
         first_hit(master, raw["first_launch"]) == "FIRST_LAUNCH_CONFIRM"),
        ("Main.next should pick TITLE_START on the clean title screen",
         first_hit(master, raw["title"]) == "TITLE_START"),
        ("Main.next should pick TITLE_STANDBY_TAP on the title standby animation",
         first_hit(master, raw["opening"]) == "TITLE_STANDBY_TAP"),
        ("Main.next should pick CONNECTION_ERROR_RETRY on 接続エラー",
         first_hit(master, raw["connection_error"]) == "CONNECTION_ERROR_RETRY"),
        ("Main.next should pick SKILL_USES_UP_CONTINUE on 冥王スキル 使用回数UP",
         first_hit(master, raw["skill_uses_up"]) == "SKILL_USES_UP_CONTINUE"),
        ("Main.next should pick COMMUNICATING_WAIT on the 通信中 label",
         first_hit(master, raw["communicating"]) == "COMMUNICATING_WAIT"),
    ]
    for label, ok in cases:
        print(f"[{'OK ' if ok else 'FAIL'}] transition guard: {label}")
        if not ok:
            errs.append(f"transition guard failed: {label}")
    return errs


def fire_sequence(raw_hits: set[str], max_steps: int = 60) -> list[str]:
    """Walk the static dispatcher until a next list has no hit (or loop cap)."""
    seq: list[str] = []
    active = PIPE["Main"]["next"]
    for _ in range(max_steps):
        node = first_hit(active, raw_hits)
        if node is None:
            break
        if node not in seq:
            seq.append(node)
        active = PIPE.get(node, {}).get("next", [])
        if not active:
            break
    return seq


def main() -> int:
    errs = check_structure()
    nodes = {
        name: node
        for name, node in PIPE.items()
        if not name.startswith("$") and node.get("recognition") == "TemplateMatch"
    }
    raw_by_ref: dict[tuple[str, str], set[str]] = {}
    fired_by_ref: dict[tuple[str, str], set[str]] = {}
    for key, expected in EXPECTED.items():
        sub, fn = key
        img = cp.load(ROOT / "ref" / sub / fn)
        raw_hits: set[str] = set()
        for name, node in nodes.items():
            score, _ = cp.best_score(node, img)
            matched = score >= node.get("threshold", 0.7)
            if node.get("inverse"):
                matched = not matched
            if matched:
                raw_hits.add(name)
        raw_by_ref[key] = raw_hits
        seq = fire_sequence(raw_hits)
        fired = set(seq)
        fired_by_ref[key] = fired
        winner = EXPECTED_WINNER.get(key)
        winner_ok = winner is None or (bool(seq) and seq[0] == winner)
        ok = fired == expected and winner_ok
        tag = "OK " if ok else "FAIL"
        extra = f" seq={seq[:6]}" if seq else " seq=[]"
        if not ok or key[0].startswith("batch12"):
            print(f"[{tag}] {sub}/{fn}: fired={sorted(fired)}{extra}")
        if not ok:
            print(f"       raw={sorted(raw_hits)}")
            print(f"       expected={sorted(expected)}")
            print(f"       unexpected={sorted(fired - expected)} missing={sorted(expected - fired)}")
            if not winner_ok:
                print(f"       expected first={winner}, got seq[0]={seq[:1]}")
            errs.append(f"{fn}: fired mismatch")
    errs.extend(check_transition_guards(raw_by_ref, fired_by_ref))
    print(f"\n{'ALL PASS' if not errs else 'FAILED'} ({len(EXPECTED)} refs)")
    for e in errs:
        print("  !", e)
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
