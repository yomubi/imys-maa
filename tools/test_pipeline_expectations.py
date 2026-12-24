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
        "QUEST_SELECT", "ON_NORMAL_TAB", "PICK_EPISODE", "START_QUEST"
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
        "QUEST_SELECT", "ON_HARD_TAB", "PICK_EPISODE", "START_QUEST"
    },
    ("batch6/normalized", "bp_recovery.png"): {"BP_RECOVERY_USE"},
    # Batch 7: final-result screen without 次のクエスト, three all-CLEAR
    # difficulty screens, new chapter (Normal), BP recovery over result,
    # cleared-story Skip screens.
    ("batch7/normalized", "story_cleared.png"): {"STORY_SCAN"},
    ("batch7/normalized", "story_skip_confirm.png"): {"STORY_SCAN"},
    ("batch7/normalized", "ex_hard.png"): {
        "QUEST_SELECT", "ON_EX_TAB", "EX_DONE", "NEXT_CHAPTER"
    },
    ("batch7/normalized", "bp_recovery_sortie.png"): {"BP_RECOVERY_USE"},
    ("batch7/normalized", "bp_recovery_result.png"): {"BP_RECOVERY_USE"},
    ("batch7/normalized", "result_final_no_next.png"): {"RESULT_QUEST_SELECT"},
    ("batch7/normalized", "menu.png"): set(),
    ("batch7/normalized", "new_chapter.png"): {
        "QUEST_SELECT", "ON_NORMAL_TAB", "PICK_EPISODE", "START_QUEST"
    },
    ("batch7/normalized", "normal_all_clear.png"): {
        "QUEST_SELECT", "ON_NORMAL_TAB", "NORMAL_DONE", "TO_HARD"
    },
    ("batch7/normalized", "hard_all_clear.png"): {
        "QUEST_SELECT", "ON_HARD_TAB", "HARD_DONE", "TO_EX"
    },
    ("batch7/normalized", "ex_all_clear.png"): {
        "QUEST_SELECT", "ON_EX_TAB", "EX_DONE", "NEXT_CHAPTER"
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
    # Batch 13: BP-recovered notice (three underlying screens), bond-up popup,
    # and story choice banners (single / double; the static dispatcher also
    # reaches STORY_SCAN from the choice node's next list).
    ("batch13/normalized", "bond_up_report.png"): {"BOND_UP_CLOSE"},
    ("batch13/normalized", "bp_recovered_next.png"): {"BP_RECOVERED_CLOSE"},
    ("batch13/normalized", "bp_recovered_quest_select.png"): {"BP_RECOVERED_CLOSE"},
    ("batch13/normalized", "sortie_bp_recovered.png"): {"BP_RECOVERED_CLOSE"},
    ("batch13/normalized", "story_choice_double_read.png"): {
        "STORY_DOUBLE_CHOICE", "STORY_SCAN"
    },
    ("batch13/normalized", "story_choice_single_read.png"): {
        "STORY_SINGLE_CHOICE", "STORY_SCAN"
    },
    ("batch13/normalized", "story_choice_single_unread.png"): {
        "STORY_SINGLE_CHOICE", "STORY_SCAN"
    },
    ("batch13/normalized", "story_single_choice.png"): {
        "STORY_SINGLE_CHOICE", "STORY_SCAN"
    },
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
    ("batch13/normalized", "bond_up_report.png"): "BOND_UP_CLOSE",
    ("batch13/normalized", "bp_recovered_next.png"): "BP_RECOVERED_CLOSE",
    ("batch13/normalized", "bp_recovered_quest_select.png"): "BP_RECOVERED_CLOSE",
    ("batch13/normalized", "sortie_bp_recovered.png"): "BP_RECOVERED_CLOSE",
    ("batch13/normalized", "story_choice_double_read.png"): "STORY_DOUBLE_CHOICE",
    ("batch13/normalized", "story_choice_single_read.png"): "STORY_SINGLE_CHOICE",
    ("batch13/normalized", "story_choice_single_unread.png"): "STORY_SINGLE_CHOICE",
    ("batch13/normalized", "story_single_choice.png"): "STORY_SINGLE_CHOICE",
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
    for guarded in (
        "NEXT_CHAPTER",
        "ON_NORMAL_TAB", "ON_HARD_TAB", "ON_EX_TAB",
        "NORMAL_DONE", "HARD_DONE", "EX_DONE",
        "PICK_EPISODE", "TO_HARD", "TO_EX", "GO_EX_FROM_NORMAL",
        "STOP_DIFFICULTY_DONE",
    ):
        if guarded in master:
            errs.append(f"{guarded} must not be in Main.next; it is only reached through a guarded next list")
    if "PICK_EPISODE" in PIPE.get("START_QUEST", {}).get("next", []):
        errs.append("PICK_EPISODE must not be in START_QUEST.next/AFTER_START; it is only reached through ON_*_TAB.next")
    expected_next = {
        "QUEST_SELECT": ["ON_NORMAL_TAB", "ON_HARD_TAB", "ON_EX_TAB"],
        "ON_NORMAL_TAB": ["NORMAL_DONE", "PICK_EPISODE"],
        "ON_HARD_TAB": ["HARD_DONE", "PICK_EPISODE"],
        "ON_EX_TAB": ["EX_DONE", "PICK_EPISODE"],
        "NORMAL_DONE": ["TO_HARD", "GO_EX_FROM_NORMAL", "STOP_DIFFICULTY_DONE"],
        "HARD_DONE": ["TO_EX", "STOP_DIFFICULTY_DONE"],
        "EX_DONE": ["NEXT_CHAPTER", "STOP_DIFFICULTY_DONE"],
        "NEXT_CHAPTER": ["ON_NORMAL_TAB"],
    }
    for node_name, exp in expected_next.items():
        if PIPE.get(node_name, {}).get("next") != exp:
            errs.append(f"{node_name}.next should be {exp}")
    pick = PIPE.get("PICK_EPISODE", {})
    if pick.get("inverse") is not True or pick.get("template") != "template/episode_clear.png":
        errs.append("PICK_EPISODE must be episode_clear with inverse=true")
    for done in ("NORMAL_DONE", "HARD_DONE", "EX_DONE"):
        node = PIPE.get(done, {})
        if node.get("template") != "template/episode_clear.png" or node.get("roi") != pick.get("roi"):
            errs.append(f"{done} and PICK_EPISODE must share episode_clear and the top-row ROI")
    if PIPE.get("ON_EX_TAB", {}).get("template") != "template/diff_ex_selected.png":
        errs.append("ON_EX_TAB must use template/diff_ex_selected.png")
    stop = PIPE.get("STOP_DIFFICULTY_DONE", {})
    if stop.get("recognition") != "DirectHit" or stop.get("action") != "StopTask":
        errs.append("STOP_DIFFICULTY_DONE must be DirectHit + StopTask")
    start_next = PIPE.get("START_QUEST", {}).get("next", [])
    if not start_next or start_next[-1] != "QUEST_SELECT":
        errs.append("START_QUEST.next/AFTER_START should end with QUEST_SELECT as the missed-click retry guard")
    for tab_node in ("TO_HARD", "GO_EX_FROM_NORMAL", "TO_EX"):
        if PIPE.get(tab_node, {}).get("next") != master:
            errs.append(f"{tab_node}.next should return to MASTER")
    if "RESULT_NEXT_QUEST" in master and "RESULT_QUEST_SELECT" in master:
        if master.index("RESULT_NEXT_QUEST") > master.index("RESULT_QUEST_SELECT"):
            errs.append("RESULT_NEXT_QUEST must be checked before RESULT_QUEST_SELECT")
    if "PLAYER_LEVEL_UP_CLOSE" not in master:
        errs.append("PLAYER_LEVEL_UP_CLOSE missing from Main.next")
    if "BP_RECOVERY_USE" in PIPE and "BP_RECOVERY_USE" in PIPE["BP_RECOVERY_USE"].get("next", []):
        errs.append("BP_RECOVERY_USE must not be in its own next list (would spend multiple bottles on a lingering popup)")
    # Batch 13 popup / choice ordering invariants.
    if "BOND_UP_CLOSE" in master and "REWARD_CLOSE" in master:
        if master.index("BOND_UP_CLOSE") > master.index("REWARD_CLOSE"):
            errs.append("BOND_UP_CLOSE must be checked before REWARD_CLOSE")
    if "BP_RECOVERED_CLOSE" in master:
        for after in ("BP_RECOVERY_USE", "RESULT_NEXT", "RESULT_NEXT_QUEST", "RESULT_QUEST_SELECT"):
            if after in master and master.index("BP_RECOVERED_CLOSE") > master.index(after):
                errs.append(f"BP_RECOVERED_CLOSE must be checked before {after}")
    if "STORY_SCAN" in master:
        for choice in ("STORY_SINGLE_CHOICE", "STORY_DOUBLE_CHOICE"):
            if choice in master and master.index(choice) > master.index("STORY_SCAN"):
                errs.append(f"{choice} must be checked before STORY_SCAN")
            if choice in PIPE and choice in PIPE[choice].get("next", []):
                errs.append(f"{choice} must not be in its own next list")
    if "NEXT_CHAPTER" in PIPE:
        nxt = PIPE["NEXT_CHAPTER"].get("next", [])
        if "QUEST_SELECT" in nxt or "NEXT_CHAPTER" in nxt:
            errs.append("NEXT_CHAPTER.next must not contain QUEST_SELECT/NEXT_CHAPTER (a lagging old EX frame would click the arrow again)")
        if nxt != ["ON_NORMAL_TAB"]:
            errs.append("NEXT_CHAPTER.next should wait for ON_NORMAL_TAB")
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
        "bond_up": ("batch13/normalized", "bond_up_report.png"),
        "bp_recovered_next": ("batch13/normalized", "bp_recovered_next.png"),
        "bp_recovered_quest": ("batch13/normalized", "bp_recovered_quest_select.png"),
        "bp_recovered_sortie": ("batch13/normalized", "sortie_bp_recovered.png"),
        "choice_single": ("batch13/normalized", "story_single_choice.png"),
        "choice_single_read": ("batch13/normalized", "story_choice_single_read.png"),
        "choice_single_unread": ("batch13/normalized", "story_choice_single_unread.png"),
        "choice_double": ("batch13/normalized", "story_choice_double_read.png"),
    }
    raw = {key: raw_by_ref[ref] for key, ref in refs.items()}
    fired = {key: fired_by_ref[ref] for key, ref in refs.items()}

    cases = [
        ("PICK_EPISODE is episode_clear inverse on the shared top-row ROI",
         PIPE["PICK_EPISODE"].get("inverse") is True
         and PIPE["PICK_EPISODE"].get("template") == "template/episode_clear.png"
         and all(PIPE["PICK_EPISODE"].get("roi") == PIPE[n].get("roi")
                 for n in ("NORMAL_DONE", "HARD_DONE", "EX_DONE"))),
        ("ON_*_TAB / *_DONE / PICK_EPISODE / TO_* / STOP_DIFFICULTY_DONE are not in Main.next",
         all(n not in master for n in (
             "ON_NORMAL_TAB", "ON_HARD_TAB", "ON_EX_TAB",
             "NORMAL_DONE", "HARD_DONE", "EX_DONE", "PICK_EPISODE",
             "TO_HARD", "TO_EX", "GO_EX_FROM_NORMAL", "STOP_DIFFICULTY_DONE"))),
        ("PICK_EPISODE is not in START_QUEST.next/AFTER_START",
         "PICK_EPISODE" not in PIPE["START_QUEST"]["next"]),
        ("START_QUEST.next/AFTER_START ends with QUEST_SELECT as the retry guard",
         PIPE["START_QUEST"]["next"][-1] == "QUEST_SELECT"),
        ("QUEST_SELECT.next is [ON_NORMAL_TAB, ON_HARD_TAB, ON_EX_TAB]",
         PIPE["QUEST_SELECT"]["next"] == ["ON_NORMAL_TAB", "ON_HARD_TAB", "ON_EX_TAB"]),
        ("ON_*_TAB default next lists are [*_DONE, PICK_EPISODE]",
         PIPE["ON_NORMAL_TAB"]["next"] == ["NORMAL_DONE", "PICK_EPISODE"]
         and PIPE["ON_HARD_TAB"]["next"] == ["HARD_DONE", "PICK_EPISODE"]
         and PIPE["ON_EX_TAB"]["next"] == ["EX_DONE", "PICK_EPISODE"]),
        ("*_DONE default next lists route through selected difficulties or STOP",
         PIPE["NORMAL_DONE"]["next"] == ["TO_HARD", "GO_EX_FROM_NORMAL", "STOP_DIFFICULTY_DONE"]
         and PIPE["HARD_DONE"]["next"] == ["TO_EX", "STOP_DIFFICULTY_DONE"]
         and PIPE["EX_DONE"]["next"] == ["NEXT_CHAPTER", "STOP_DIFFICULTY_DONE"]),
        ("TO_HARD/TO_EX/GO_EX_FROM_NORMAL return to MASTER",
         all(PIPE[n]["next"] == master for n in ("TO_HARD", "TO_EX", "GO_EX_FROM_NORMAL"))),
        ("STOP_DIFFICULTY_DONE is DirectHit + StopTask",
         PIPE["STOP_DIFFICULTY_DONE"].get("recognition") == "DirectHit"
         and PIPE["STOP_DIFFICULTY_DONE"].get("action") == "StopTask"),
        ("On story dialogue, raw inverse PICK_EPISODE would match but is NOT reachable",
         "PICK_EPISODE" in raw["story"] and "PICK_EPISODE" not in fired["story"]),
        ("Story dialogue fires STORY_SCAN only",
         fired["story"] == {"STORY_SCAN"}),
        ("Normal + NEW quest_select fires QUEST_SELECT -> ON_NORMAL_TAB -> PICK_EPISODE -> START_QUEST",
         fired["quest"] == {"QUEST_SELECT", "ON_NORMAL_TAB", "PICK_EPISODE", "START_QUEST"}),
        ("Hard + NEW quest_select fires QUEST_SELECT -> ON_HARD_TAB -> PICK_EPISODE -> START_QUEST",
         fired["hard"] == {"QUEST_SELECT", "ON_HARD_TAB", "PICK_EPISODE", "START_QUEST"}),
        ("Fresh new chapter (Normal + NEW) fires ON_NORMAL_TAB -> PICK_EPISODE",
         fired["new_chapter"] == {"QUEST_SELECT", "ON_NORMAL_TAB", "PICK_EPISODE", "START_QUEST"}),
        ("Normal all-CLEAR fires ON_NORMAL_TAB -> NORMAL_DONE -> TO_HARD, never PICK_EPISODE",
         fired["normal_clear"] == {"QUEST_SELECT", "ON_NORMAL_TAB", "NORMAL_DONE", "TO_HARD"}
         and "PICK_EPISODE" not in raw["normal_clear"]),
        ("Hard all-CLEAR fires ON_HARD_TAB -> HARD_DONE -> TO_EX, never PICK_EPISODE",
         fired["hard_clear"] == {"QUEST_SELECT", "ON_HARD_TAB", "HARD_DONE", "TO_EX"}
         and "PICK_EPISODE" not in raw["hard_clear"]),
        ("EX all-CLEAR fires ON_EX_TAB -> EX_DONE -> NEXT_CHAPTER only",
         fired["ex_clear"] == {"QUEST_SELECT", "ON_EX_TAB", "EX_DONE", "NEXT_CHAPTER"}),
        ("EX + first episode CLEAR fires ON_EX_TAB -> EX_DONE -> NEXT_CHAPTER",
         fired["ex_hard"] == {"QUEST_SELECT", "ON_EX_TAB", "EX_DONE", "NEXT_CHAPTER"}),
        ("NEXT_CHAPTER.next waits (no hit) on a lingering old EX all-CLEAR frame",
         first_hit(PIPE["NEXT_CHAPTER"]["next"], raw["ex_clear"]) is None),
        ("NEXT_CHAPTER.next picks ON_NORMAL_TAB on the fresh new chapter screen",
         first_hit(PIPE["NEXT_CHAPTER"]["next"], raw["new_chapter"]) == "ON_NORMAL_TAB"),
        ("NEXT_CHAPTER.next cannot loop back to QUEST_SELECT/NEXT_CHAPTER on old frames",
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
        ("Main.next picks BOND_UP_CLOSE on 関係値上昇 popup",
         first_hit(master, raw["bond_up"]) == "BOND_UP_CLOSE"
         and master.index("BOND_UP_CLOSE") < master.index("REWARD_CLOSE")),
        ("BP-recovered notice over next-result screen picks BP_RECOVERED_CLOSE, not RESULT_NEXT",
         first_hit(master, raw["bp_recovered_next"]) == "BP_RECOVERED_CLOSE"
         and "BP_RECOVERY_USE" not in raw["bp_recovered_next"]),
        ("BP-recovered notice over quest-select result picks BP_RECOVERED_CLOSE, not RESULT_QUEST_SELECT",
         first_hit(master, raw["bp_recovered_quest"]) == "BP_RECOVERED_CLOSE"
         and "BP_RECOVERY_USE" not in raw["bp_recovered_quest"]),
        ("BP-recovered notice over sortie confirm picks BP_RECOVERED_CLOSE, not BP_RECOVERY_USE",
         first_hit(master, raw["bp_recovered_sortie"]) == "BP_RECOVERED_CLOSE"
         and "BP_RECOVERY_USE" not in raw["bp_recovered_sortie"]),
        ("Single-option story picks STORY_SINGLE_CHOICE before STORY_SCAN (new + library refs)",
         all(first_hit(master, raw[k]) == "STORY_SINGLE_CHOICE"
             for k in ("choice_single", "choice_single_read", "choice_single_unread"))),
        ("Double-option story picks STORY_DOUBLE_CHOICE before STORY_SCAN",
         first_hit(master, raw["choice_double"]) == "STORY_DOUBLE_CHOICE"),
        ("STORY_SCAN.next can route back to the choice nodes",
         "STORY_SINGLE_CHOICE" in PIPE["STORY_SCAN"]["next"]
         and "STORY_DOUBLE_CHOICE" in PIPE["STORY_SCAN"]["next"]),
    ]
    for label, ok in cases:
        print(f"[{'OK ' if ok else 'FAIL'}] transition guard: {label}")
        if not ok:
            errs.append(f"transition guard failed: {label}")
    return errs


def check_difficulty_options(raw_by_ref: dict[tuple[str, str], set[str]]) -> list[str]:
    """Check the three GUI difficulty switches, the BP select, and all subsets.

    interface.json (Project Interface V2) attaches three switch options plus a
    BP recovery select option to the 主线自动化 task. The switches all default
    to Yes (= old behaviour, play all three). Turning one off applies a
    pipeline_override from the No case; the BP select chooses which green 使用
    button to click, or StopTask. This test merges those overrides into a copy
    of the pipeline and checks routing for all 8 difficulty subsets and the 3
    BP cases.
    """
    import copy

    errs: list[str] = []
    iface = json.loads((ROOT / "interface.json").read_text(encoding="utf-8"))
    if iface.get("label") != "爱丽丝自动化":
        errs.append(f"interface.label should be 爱丽丝自动化, got {iface.get('label')}")
    task = next((t for t in iface.get("task", []) if t.get("name") == "主线自动化"), None)
    if task is None:
        return ["interface.json missing task 主线自动化"]
    if task.get("label") != "主线自动化":
        errs.append(f"task.label should be 主线自动化, got {task.get('label')}")
    diff_keys = ["普通难度", "困难难度", "超困难难度"]
    bp_key = "BP恢复使用"
    keys = diff_keys + [bp_key]
    if task.get("option") != keys:
        errs.append(f"task.option should be {keys}, got {task.get('option')}")
    options = iface.get("option", {})
    for key in diff_keys:
        opt = options.get(key)
        if not isinstance(opt, dict):
            errs.append(f"option {key} missing")
            continue
        if opt.get("type") != "switch" or opt.get("default_case") != "Yes":
            errs.append(f"option {key} must be switch with default_case Yes")
        cases = {c.get("name"): c for c in opt.get("cases", [])}
        if set(cases) != {"Yes", "No"}:
            errs.append(f"option {key} must have cases Yes and No")
        no_override = cases.get("No", {}).get("pipeline_override", {})
        for node_name, patch in no_override.items():
            if node_name not in PIPE:
                errs.append(f"option {key} No override refers to missing node {node_name}")
            elif not isinstance(patch, dict):
                errs.append(f"option {key} No override for {node_name} must be an object")

    bp_cases: dict[str, dict] = {}
    bp_opt = options.get(bp_key)
    if not isinstance(bp_opt, dict):
        errs.append(f"option {bp_key} missing")
    else:
        if bp_opt.get("type") != "select":
            errs.append(f"option {bp_key} must be type select")
        if bp_opt.get("default_case") != "BP回复药":
            errs.append(f"option {bp_key} default_case should be BP回复药, got {bp_opt.get('default_case')}")
        bp_cases = {c.get("name"): c for c in bp_opt.get("cases", []) if isinstance(c, dict)}
        expected_bp_cases = {"フレアライト（耀光石）", "BP回复药", "不使用（BP用完就停止）"}
        if set(bp_cases) != expected_bp_cases:
            errs.append(f"option {bp_key} cases should be {sorted(expected_bp_cases)}, got {sorted(k for k in bp_cases if k)}")
        for cname, case in bp_cases.items():
            override = case.get("pipeline_override", {})
            if not isinstance(override, dict):
                errs.append(f"option {bp_key} case {cname} pipeline_override must be an object")
                continue
            for node_name, patch in override.items():
                if node_name not in PIPE:
                    errs.append(f"option {bp_key} case {cname} refers to missing node {node_name}")
                elif not isinstance(patch, dict):
                    errs.append(f"option {bp_key} case {cname} override for {node_name} must be an object")

    def merged_pipe(normal: bool, hard: bool, ex: bool, bp_case: str = "BP回复药") -> dict:
        pipe = copy.deepcopy(PIPE)
        values = {"普通难度": normal, "困难难度": hard, "超困难难度": ex}
        for key in diff_keys:
            opt = options[key]
            case_name = "Yes" if values[key] else "No"
            case = next(c for c in opt["cases"] if c["name"] == case_name)
            for node_name, patch in case.get("pipeline_override", {}).items():
                pipe.setdefault(node_name, {}).update(copy.deepcopy(patch))
        if bp_case in bp_cases:
            for node_name, patch in bp_cases[bp_case].get("pipeline_override", {}).items():
                pipe.setdefault(node_name, {}).update(copy.deepcopy(patch))
        return pipe

    def first_enabled_hit(pipe: dict, names: list[str], hits: set[str]) -> str | None:
        for n in names:
            node = pipe.get(n, {})
            if node.get("enabled") is False:
                continue
            if node.get("recognition", "DirectHit") == "DirectHit" or n in hits:
                return n
        return None

    raw_quest = raw_by_ref[("batch2/normalized", "quest_select.png")]
    raw_hard_new = raw_by_ref[("batch5/normalized", "hard_difficulty.png")]
    raw_normal_new = raw_by_ref[("batch7/normalized", "new_chapter.png")]
    raw_normal_clear = raw_by_ref[("batch7/normalized", "normal_all_clear.png")]
    raw_hard_clear = raw_by_ref[("batch7/normalized", "hard_all_clear.png")]
    raw_ex_clear = raw_by_ref[("batch7/normalized", "ex_all_clear.png")]
    raw_ex_hard = raw_by_ref[("batch7/normalized", "ex_hard.png")]

    for normal in (False, True):
        for hard in (False, True):
            for ex in (False, True):
                pipe = merged_pipe(normal, hard, ex)
                sub = f"N={int(normal)} H={int(hard)} E={int(ex)}"

                def next_after_normal() -> str:
                    if hard:
                        return "TO_HARD"
                    if ex:
                        return "GO_EX_FROM_NORMAL"
                    return "STOP_DIFFICULTY_DONE"

                def next_after_hard() -> str:
                    return "TO_EX" if ex else "STOP_DIFFICULTY_DONE"

                # --- Normal tab ---
                for label, raw_new in (("normal quest_select NEW", raw_quest),
                                       ("new chapter Normal NEW", raw_normal_new)):
                    got = first_enabled_hit(pipe, pipe["ON_NORMAL_TAB"]["next"], raw_new)
                    want = "PICK_EPISODE" if normal else next_after_normal()
                    if got != want:
                        errs.append(f"[{sub}] {label}: ON_NORMAL_TAB.next got {got}, want {want}")
                got = first_enabled_hit(pipe, pipe["ON_NORMAL_TAB"]["next"], raw_normal_clear)
                want = "NORMAL_DONE" if normal else next_after_normal()
                if got != want:
                    errs.append(f"[{sub}] Normal all-CLEAR: ON_NORMAL_TAB.next got {got}, want {want}")
                if normal:
                    got = first_enabled_hit(pipe, pipe["NORMAL_DONE"]["next"], raw_normal_clear)
                    want = next_after_normal()
                    if got != want:
                        errs.append(f"[{sub}] NORMAL_DONE.next got {got}, want {want}")

                # --- Hard tab ---
                got = first_enabled_hit(pipe, pipe["ON_HARD_TAB"]["next"], raw_hard_new)
                want = "PICK_EPISODE" if hard else next_after_hard()
                if got != want:
                    errs.append(f"[{sub}] Hard NEW: ON_HARD_TAB.next got {got}, want {want}")
                got = first_enabled_hit(pipe, pipe["ON_HARD_TAB"]["next"], raw_hard_clear)
                want = "HARD_DONE" if hard else next_after_hard()
                if got != want:
                    errs.append(f"[{sub}] Hard all-CLEAR: ON_HARD_TAB.next got {got}, want {want}")
                if hard:
                    got = first_enabled_hit(pipe, pipe["HARD_DONE"]["next"], raw_hard_clear)
                    want = next_after_hard()
                    if got != want:
                        errs.append(f"[{sub}] HARD_DONE.next got {got}, want {want}")

                # --- EX tab ---
                got = first_enabled_hit(pipe, pipe["ON_EX_TAB"]["next"], raw_ex_clear)
                want = "EX_DONE" if ex else "STOP_DIFFICULTY_DONE"
                if got != want:
                    errs.append(f"[{sub}] EX all-CLEAR: ON_EX_TAB.next got {got}, want {want}")
                if ex:
                    for raw in (raw_ex_clear, raw_ex_hard):
                        got = first_enabled_hit(pipe, pipe["EX_DONE"]["next"], raw)
                        want = "NEXT_CHAPTER" if (normal and hard) else "STOP_DIFFICULTY_DONE"
                        if got != want:
                            errs.append(f"[{sub}] EX_DONE.next got {got}, want {want}")

                # Full MASTER entry also has to pick the right tab dispatcher.
                got = first_enabled_hit(pipe, pipe["QUEST_SELECT"]["next"], raw_quest)
                if got != "ON_NORMAL_TAB":
                    errs.append(f"[{sub}] QUEST_SELECT.next picked {got}, want ON_NORMAL_TAB")

    # BP recovery select: upper 使用 = フレアライト (100 stones per use),
    # lower 使用 = BP回复药 (1 medicine per use), 不使用 = StopTask.
    expected_bp_cases = {"フレアライト（耀光石）", "BP回复药", "不使用（BP用完就停止）"}
    if set(bp_cases) == expected_bp_cases:
        def bp_node(case_name: str) -> dict:
            return merged_pipe(True, True, True, bp_case=case_name)["BP_RECOVERY_USE"]

        flare = bp_node("フレアライト（耀光石）")
        if flare.get("action") != "Click" or flare.get("target") != [930, 228, 48, 28]:
            errs.append(f"BP 耀光石 override should Click upper [930,228,48,28], got action={flare.get('action')} target={flare.get('target')}")
        medicine = bp_node("BP回复药")
        if medicine.get("action") != "Click" or medicine.get("target") != [930, 368, 48, 28]:
            errs.append(f"BP 回复药 override should Click lower [930,368,48,28], got action={medicine.get('action')} target={medicine.get('target')}")
        no_item = bp_node("不使用（BP用完就停止）")
        if no_item.get("action") != "StopTask":
            errs.append(f"BP 不使用 override should StopTask, got action={no_item.get('action')}")
        base = PIPE.get("BP_RECOVERY_USE", {})
        if base.get("action") != "Click" or base.get("target") != [930, 368, 48, 28]:
            errs.append(f"base BP_RECOVERY_USE should Click lower [930,368,48,28], got {base.get('action')} {base.get('target')}")

    print(f"[{'OK ' if not errs else 'FAIL'}] difficulty switch options: 3 switches x 8 Yes/No subsets; BP select: 3 cases")
    return errs


def check_focus_messages() -> list[str]:
    """Check the MFAAvalonia Focus protocol messages on every action node."""
    errs: list[str] = []
    iface = json.loads((ROOT / "interface.json").read_text(encoding="utf-8"))
    counted = 0
    for name, node in PIPE.items():
        if name.startswith("$"):
            continue
        action = node.get("action", "DoNothing")
        focus = node.get("focus")
        if action not in ("Click", "StopTask"):
            if focus is not None:
                errs.append(f"non-action node {name} should not carry focus")
            continue
        counted += 1
        if not isinstance(focus, dict) or set(focus) != {"Node.Action.Succeeded"}:
            errs.append(f"{name} missing focus.Node.Action.Succeeded: {focus!r}")
            continue
        text = focus["Node.Action.Succeeded"]
        if not isinstance(text, str) or not text.strip():
            errs.append(f"{name} focus text must be a non-empty string, got {text!r}")
            continue
        if "{" in text or "}" in text:
            errs.append(f"{name} focus text must not contain FocusHandler placeholders: {text!r}")
        if not ("点击了「" in text or "停止" in text or "BP不足" in text):
            errs.append(f"{name} focus text is not a readable action phrase: {text!r}")

    def text_of(node_name: str) -> str:
        return str(PIPE.get(node_name, {}).get("focus", {}).get("Node.Action.Succeeded", ""))

    checks = [
        ("STORY_SCAN", "Scan"),
        ("START_QUEST", "開始"),
        ("PICK_EPISODE", "第一话"),
        ("STOP_DIFFICULTY_DONE", "已选难度全部完成"),
        ("BP_RECOVERY_USE", "BP回复药"),
        ("BP_RECOVERED_CLOSE", "BP回复完成"),
    ]
    for node_name, needle in checks:
        if needle not in text_of(node_name):
            errs.append(f"{node_name} focus text should contain {needle!r}, got {text_of(node_name)!r}")

    bp_opt = iface.get("option", {}).get("BP恢复使用", {})
    cases = {c.get("name"): c for c in bp_opt.get("cases", []) if isinstance(c, dict)}
    expected_focus = {
        "フレアライト（耀光石）": ("耀光石", "点击了"),
        "BP回复药": ("BP回复药", "点击了"),
        "不使用（BP用完就停止）": ("BP不足", "停止"),
    }
    for case_name, needles in expected_focus.items():
        case = cases.get(case_name, {})
        override = case.get("pipeline_override", {}).get("BP_RECOVERY_USE", {})
        focus = override.get("focus", {})
        text = focus.get("Node.Action.Succeeded", "") if isinstance(focus, dict) else ""
        if not text or any(n not in text for n in needles):
            errs.append(f"BP case {case_name} focus should contain {needles}, got {text!r}")
    print(f"[{'OK ' if not errs else 'FAIL'}] MFAAvalonia focus messages: {counted} Click/StopTask nodes + 3 BP option overrides")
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
        if not ok or key[0].startswith(("batch12", "batch13")):
            print(f"[{tag}] {sub}/{fn}: fired={sorted(fired)}{extra}")
        if not ok:
            print(f"       raw={sorted(raw_hits)}")
            print(f"       expected={sorted(expected)}")
            print(f"       unexpected={sorted(fired - expected)} missing={sorted(expected - fired)}")
            if not winner_ok:
                print(f"       expected first={winner}, got seq[0]={seq[:1]}")
            errs.append(f"{fn}: fired mismatch")
    errs.extend(check_transition_guards(raw_by_ref, fired_by_ref))
    errs.extend(check_difficulty_options(raw_by_ref))
    errs.extend(check_focus_messages())
    print(f"\n{'ALL PASS' if not errs else 'FAILED'} ({len(EXPECTED)} refs)")
    for e in errs:
        print("  !", e)
    return 0 if not errs else 1


if __name__ == "__main__":
    raise SystemExit(main())
