"""Generate assets/resource/pipeline/main_story.json for the IMYS story bot.

MaaFramework v1 pipeline (flat JSON).  Edit the lists/nodes here, then run:
    C:\\Users\\mo127\\AppData\\Local\\Programs\\Python\\Python312\\python.exe tools\\build_pipeline.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "resource" / "pipeline" / "main_story.json"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from readable_log import NODE_LABELS  # noqa: E402

# Order matters: first node whose recognition succeeds wins.
# Screens are mutually exclusive, so the main thing is to put popups before
# normal buttons and the mode-check templates inside the battle screen.
MASTER = [
    "LOAD_ERROR_RETRY",
    "CONNECTION_ERROR_RETRY",
    "DOWNLOAD_ERROR_CONFIRM",
    "EXIT_CANCEL",
    "FIRST_LAUNCH_CONFIRM",
    "COMM_ERROR_CONFIRM",
    "COMMUNICATING_WAIT",
    "TITLE_STANDBY_TAP",
    "TITLE_START",
    "BOND_UP_CLOSE",
    "REWARD_CLOSE",
    "BP_RECOVERED_CLOSE",
    "BP_RECOVERY_USE",
    "SHOP_LIMITED_CLOSE",
    "LEVEL_UP_CONTINUE",
    "PLAYER_LEVEL_UP_CLOSE",
    "SKILL_USES_UP_CONTINUE",
    "RESULT_NEXT",
    "BATTLE_FAIL_RETRY",
    "FORMATION_CONFIRM",
    "SORTIE",
    "RESULT_NEXT_QUEST",
    "RESULT_QUEST_SELECT",
    "STORY_SINGLE_CHOICE",
    "STORY_DOUBLE_CHOICE",
    "STORY_SCAN",
    "HOME_SORTIE",
    "MAIN_STORY",
    "CHAPTER_10",
    "QUEST_SELECT",
    "BATTLE_MODE_AUTO",
    "BATTLE_MODE_SEMI",
    "BATTLE_MODE_MANUAL",
    "BATTLE_MODE_COMMAND",
]


def without(name: str) -> list[str]:
    return [n for n in MASTER if n != name]


# After 開始 is clicked the game can keep showing the quest-select screen for a
# few seconds while it loads.  Going straight back to MASTER in that window
# would match QUEST_SELECT again and could re-enter the pre-start dispatcher;
# when the story then appeared the old chain only waited for PICK_EPISODE and
# never clicked Scan.  So START_QUEST waits on post-start states first and puts
# QUEST_SELECT at the very end as a retry guard: only if 開始 was missed and
# the screen is still quest_select will QUEST_SELECT match and route again to
# PICK_EPISODE (click the first episode row again) -> START_QUEST.
AFTER_START_BASE = without("QUEST_SELECT")
AFTER_START = AFTER_START_BASE + ["QUEST_SELECT"]
# After the BP-recovery bottle is used, drop the BP node from its own next list
# for one pass.  If the popup lingers we will not spend a second bottle; once
# it closes to a known screen (usually quest_select) normal routing resumes.
AFTER_BP_USE = without("BP_RECOVERY_USE")


NODES: dict[str, dict] = {}


def default_focus(name: str, action: str) -> str:
    label = NODE_LABELS.get(name, name)
    if action == "Click":
        return f"点击了「{label}」"
    if action == "StopTask":
        if name == "STOP_DIFFICULTY_DONE":
            return "已选难度全部完成，停止任务"
        return f"停止任务：{label}"
    return ""


def add(name: str, *, tpl: str, threshold: float, roi=None, action: str = "Click",
         target=True, post_delay: int = 800, nxt=None, inverse: bool = False,
         focus: str | None = None) -> None:
    node: dict = {
        "recognition": "TemplateMatch",
        "template": f"template/{tpl}.png",
        "threshold": threshold,
    }
    if roi is not None:
        node["roi"] = roi
    if inverse:
        node["inverse"] = True
    node["action"] = action
    if action == "Click":
        node["target"] = target
    # MFAAvalonia reads this custom field and prints it in its task log panel
    # (Focus protocol: taskModel["focus"][message]).  Only emitted on success so
    # failed recognition attempts cannot spam the log.
    if action in ("Click", "StopTask"):
        text = default_focus(name, action) if focus is None else focus
        if text:
            node["focus"] = {"Node.Action.Succeeded": text}
    node["post_delay"] = post_delay
    node["next"] = MASTER if nxt is None else nxt
    node["timeout"] = -1
    node["rate_limit"] = 800
    NODES[name] = node


# ---- popups / result screens -------------------------------------------------
# ---- startup / error / title recovery screens (batch 8) ----------------------
# 読み込みエラー popup: click the left brown 再読み込み button to retry loading.
# It re-checks every ~4 s while the error persists; it never clicks タイトルに戻る.
add("LOAD_ERROR_RETRY", tpl="load_error_title", threshold=0.85, roi=[480, 145, 320, 70],
    target=[470, 479, 48, 20], post_delay=3000)
# 接続エラー popup (E07...): click the left brown リトライ (retry), never
# タイトルに戻る.  Same layout as the load error dialog but different heading.
add("CONNECTION_ERROR_RETRY", tpl="connection_error_title", threshold=0.85,
    roi=[530, 150, 220, 60], target=[480, 480, 40, 18], post_delay=1200)
# ダウンロードエラー popup on the title screen: single green 確認 -> back to title.
add("DOWNLOAD_ERROR_CONFIRM", tpl="download_error_title", threshold=0.85,
    roi=[450, 140, 380, 75], target=[620, 477, 48, 20], post_delay=1200)
# Exit-confirmation popup (ゲームを終了します。よろしいですか？): answer いいえ
# (brown, left) so an accidental close request does not stop the game.
add("EXIT_CANCEL", tpl="exit_confirm_text", threshold=0.85, roi=[480, 280, 320, 110],
    target=[470, 480, 48, 20], post_delay=800)
# First-launch audio notice (sliders + two checkboxes): keep defaults, click the
# bottom green 確認 button.
add("FIRST_LAUNCH_CONFIRM", tpl="first_launch_text", threshold=0.85,
    roi=[420, 90, 430, 95], target=[600, 586, 48, 22], post_delay=1000)
# 通信エラー popup (通信がタイムアウトしました / E09...): single green 確認
# in the middle of the dialog.  The result-screen buttons behind the dialog stay
# bright, so this node must stay above RESULT_* in MASTER.
add("COMM_ERROR_CONFIRM", tpl="comm_error_title", threshold=0.85,
    roi=[530, 150, 220, 60], target=[616, 478, 48, 22], post_delay=1200)
# Network activity bar (通信中... at bottom-right).  Do nothing while it is
# on screen so no click goes through a busy/blocking network state; it only
# checks the bottom-right corner where the label lives.
add("COMMUNICATING_WAIT", tpl="communicating_label", threshold=0.85,
    roi=[1040, 620, 240, 90], action="DoNothing", post_delay=200)
# Title standby animation (the long title animation, 音量ON button top-right
# only): tap the screen centre to wake the normal title screen / ゲームスタート.
# This template only checks the top-right volume button inside its own ROI.
add("TITLE_STANDBY_TAP", tpl="opening_volume_on", threshold=0.85,
    roi=[1110, 0, 170, 90], target=[620, 340, 40, 40], post_delay=800)
# Clean title screen (logo, no dialog). Once the ゲームスタート bar has faded in
# it sits at the bottom centre; click inside its rect. If the bar has not
# appeared yet this is a harmless tap and the node is re-checked next poll.
add("TITLE_START", tpl="title_logo", threshold=0.85, roi=[280, 260, 720, 220],
    target=[600, 566, 80, 28], post_delay=1500)

# Popup 閉じる button must be restricted to the reward popup area; the sortie
# confirm dialog has another 閉じる that matches the plain template at ~0.84.
# Click targets are fixed points inside each real button: MaaFramework's
# target=True picks a random point inside the matched box, which can land on
# an ornament/edge for these ornate buttons.
# 関係値上昇 popup on the sortie report (bond UP list).  Its bottom 閉じる
# button is at the same place as REWARD_CLOSE, so keep this specific heading
# check above the generic reward popup close.
add("BOND_UP_CLOSE", tpl="bond_up_title", threshold=0.85, roi=[520, 60, 260, 80],
    target=[600, 600, 48, 20], post_delay=700)
add("REWARD_CLOSE", tpl="reward_close", threshold=0.85, roi=[520, 590, 260, 90],
    target=[625, 616, 32, 20], post_delay=700)

# ---- BP recovery popup -------------------------------------------------------
# When BP is empty this popup appears (no second confirmation). The GUI option
# "BP恢复使用" picks one of three behaviours; the base pipeline defaults to
# BP回复药:
#   - フレアライト（耀光石）: override target to the UPPER green 使用 button
#     (x 891..1019, y 217..272; [930, 228, 48, 28]), 100 stones per use.
#   - BP回复药: base target is the LOWER green 使用 button
#     (x 890..1018, y 360..408; [930, 368, 48, 28]), 1 medicine per use.
#   - 不使用（BP用完就停止）: override action to StopTask.
# BP-recovered notice: same 'BP回復' heading as the use popup, but it only
# reports 'BPが回復しました ...' with a single brown 閉じる button (over the
# result report or the sortie confirm dialog).  Check it before RESULT_NEXT /
# RESULT_QUEST_SELECT / RESULT_NEXT_QUEST because those buttons behind the
# notice stay visible and match; BP_RECOVERY_USE's heading does not match this
# notice, and this text template does not match the use popup.
add("BP_RECOVERED_CLOSE", tpl="bp_recovered_text", threshold=0.85, roi=[520, 295, 260, 65],
    target=[600, 482, 48, 20], post_delay=800)
add("BP_RECOVERY_USE", tpl="bp_heading", threshold=0.85, roi=[500, 50, 300, 80],
    target=[930, 368, 48, 28], post_delay=1200, nxt=AFTER_BP_USE,
    focus="点击了「使用 BP回复药（每次1）」")

# ---- chapter-clear / level-up promos ----------------------------------------
# 10章 clear opens a limited-shop advert over quest select.  It has two bottom
# buttons (閉じる / ショップへ); recognize by the heading and click only the
# brown 閉じる button on the left.
add("SHOP_LIMITED_CLOSE", tpl="shop_heading", threshold=0.85, roi=[470, 40, 350, 90],
    target=[472, 606, 64, 30], post_delay=900)
# 冥王スキルLvUP is a full-screen interstitial: "画面タップで次へ進みます".
# Any tap advances it; click a safe central spot and re-check (it may have more
# than one page).
add("LEVEL_UP_CONTINUE", tpl="level_up_title", threshold=0.85, roi=[650, 80, 600, 150],
    target=[600, 336, 80, 48], post_delay=800)
# 冥王LvUP！ popup on the result report (冥王Lv103 -> 104, AP/BP full recovery).
# Click the brown 閉じる button at the bottom of the popup.  The result report
# behind it stays visible, so this node must stay above RESULT_* in MASTER.
add("PLAYER_LEVEL_UP_CLOSE", tpl="player_level_up_title", threshold=0.85,
    roi=[480, 145, 360, 90], target=[600, 502, 48, 20], post_delay=800)
# 冥王スキル 使用回数UP is another full-screen "画面タップで次へ進みます"
# interstitial (different heading from LvUP).  Tap the centre to advance.
add("SKILL_USES_UP_CONTINUE", tpl="skill_uses_up_title", threshold=0.85,
    roi=[690, 30, 450, 190], target=[600, 336, 80, 48], post_delay=800)

add("RESULT_NEXT", tpl="btn_next", threshold=0.85, roi=[960, 610, 320, 110],
    target=[1121, 666, 32, 20], post_delay=900)
add("BATTLE_FAIL_RETRY", tpl="retry_btn", threshold=0.85, roi=[750, 500, 300, 100],
    target=[869, 544, 32, 20], post_delay=1500)
add("FORMATION_CONFIRM", tpl="formation_ok", threshold=0.85, roi=[480, 600, 320, 120],
    target=[623, 651, 32, 20], post_delay=1000)

# ---- sortie confirm dialog ---------------------------------------------------
add("SORTIE", tpl="sortie_btn", threshold=0.85, roi=[600, 480, 400, 160],
    target=[749, 543, 32, 20], post_delay=1200)

# ---- new result report (after a story quest) ----------------------------------
# The new report has スキップ / クエスト選択 / 次のクエスト.  The next-quest
# template also scores ~0.995 on the result screen behind the 出撃確認 popup,
# so SORTIE must stay earlier in MASTER so the popup's 出撃 wins first.
add("RESULT_NEXT_QUEST", tpl="result_next_quest", threshold=0.86, roi=[1090, 630, 190, 90],
    target=[1168, 666, 32, 20], post_delay=900)
# Final result screen after clearing EX: 次のクエスト is absent, only スキップ /
# クエスト選択 remain.  On a normal result screen both this and
# RESULT_NEXT_QUEST match, but MASTER checks RESULT_NEXT_QUEST first.
add("RESULT_QUEST_SELECT", tpl="result_quest_select", threshold=0.86,
    roi=[930, 630, 350, 90], target=[1170, 666, 40, 20], post_delay=900)

# ---- story dialogue ----------------------------------------------------------
# Choice banners sit over the dialogue.  Scan stays visible at the bottom of
# the choice screens, so these nodes must be checked before STORY_SCAN or the
# bot would only keep clicking Scan.  The template is the plain left cap of the
# brown banner (no text); one-option and two-option screens place the banners
# at different heights, hence the two ROIs and two fixed click points.
add("STORY_SINGLE_CHOICE", tpl="story_choice_left", threshold=0.85,
    roi=[60, 235, 300, 85], target=[600, 264, 80, 24], post_delay=800,
    nxt=without("STORY_SINGLE_CHOICE"))
add("STORY_DOUBLE_CHOICE", tpl="story_choice_left", threshold=0.85,
    roi=[60, 175, 300, 85], target=[600, 218, 80, 24], post_delay=800,
    nxt=without("STORY_DOUBLE_CHOICE"))
# Once Scan is clicked, omit STORY_SCAN from this node's own next list so it is
# not toggled on/off.  Any other action node later goes back to MASTER, which
# includes STORY_SCAN again for the next story segment.
add("STORY_SCAN", tpl="scan_btn", threshold=0.82, roi=[720, 520, 480, 140],
    target=[850, 579, 32, 20], post_delay=800, nxt=without("STORY_SCAN"))

# ---- home -> sortie category -> chapter -> quest -> start ---------------------
# home [出撃] button; click on its label plaque (fixed point inside the button).
add("HOME_SORTIE", tpl="home_sortie", threshold=0.82, roi=[960, 540, 320, 180],
    target=[1080, 672, 46, 24], post_delay=1000)
add("MAIN_STORY", tpl="main_story_btn", threshold=0.85,
    target=[156, 488, 32, 20], post_delay=800)
add("CHAPTER_10", tpl="chapter_10", threshold=0.85,
    target=[926, 442, 32, 20], post_delay=800)

# Quest-select screen is recognized by the compact 開始 text template
# (quest_start_text).  The old 300x68 button template fails when スキップ next
# to 開始 makes 開始 narrow (after an episode is CLEAR); the text crop matches
# both widths (>=0.958).
#
# 2026-12-23 user rule: an uncleared episode may show NEW or may show no badge
# at all.  Only a CLEAR badge means cleared.  So the old NEW-badge picker was
# replaced by the top-row CLEAR check.  Now the selected tab is detected first:
#   QUEST_SELECT (quest_start_text) -> [ON_NORMAL_TAB, ON_HARD_TAB, ON_EX_TAB]
#   each ON_*_TAB -> [*_DONE, PICK_EPISODE]
#     PICK_EPISODE (episode_clear inverse on the top-row ROI) clicks the first
#     episode row -> START_QUEST -> AFTER_START.
#     *_DONE (episode_clear positive) routes to the next selected difficulty:
#       NORMAL_DONE -> [TO_HARD, GO_EX_FROM_NORMAL, STOP_DIFFICULTY_DONE]
#       HARD_DONE   -> [TO_EX, STOP_DIFFICULTY_DONE]
#       EX_DONE     -> [NEXT_CHAPTER, STOP_DIFFICULTY_DONE]
# The inverse PICK_EPISODE is only reached inside an ON_*_TAB.next list, which
# is entered only after QUEST_SELECT matched, so story/battle/loading frames
# cannot reach it.
#
# GUI options in interface.json override these nodes when the user turns a
# difficulty switch off:
#   Normal=No  : ON_NORMAL_TAB.next skips normal; EX_DONE stops (no next chapter)
#   Hard=No    : TO_HARD.enabled=false; ON_HARD_TAB.next skips hard; EX_DONE stops
#   EX=No      : TO_EX/GO_EX_FROM_NORMAL/NEXT_CHAPTER.enabled=false;
#                ON_EX_TAB.next stops; EX_DONE stops
# All three switches default to Yes, so raw pipeline / CLI behaviour is the
# same three-difficulty flow as before.
#
# AFTER_START lists the post-start states first and ends with QUEST_SELECT: a
# missed 開始 click leaves the screen on quest_select -> QUEST_SELECT matches
# at the end -> dispatcher -> PICK_EPISODE again -> START_QUEST.
# ノーマル tab rect: [33,98..156,138]; ハード tab: [163,98..290,139];
# EXハード tab: ~[300,98..440,139]; top episode row: y 145..245.
# Fixed rect targets are tiny boxes inside the real clickable element.
QUEST_ROI = [760, 560, 520, 160]
DIFF_TABS_ROI = [20, 90, 450, 55]
TOP_CLEAR_ROI = [25, 145, 330, 100]
add("QUEST_SELECT", tpl="quest_start_text", threshold=0.85, roi=QUEST_ROI,
    action="DoNothing", post_delay=200, nxt=["ON_NORMAL_TAB", "ON_HARD_TAB", "ON_EX_TAB"])
add("ON_NORMAL_TAB", tpl="diff_normal_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    action="DoNothing", post_delay=250, nxt=["NORMAL_DONE", "PICK_EPISODE"])
add("ON_HARD_TAB", tpl="diff_hard_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    action="DoNothing", post_delay=250, nxt=["HARD_DONE", "PICK_EPISODE"])
add("ON_EX_TAB", tpl="diff_ex_selected", threshold=0.88, roi=DIFF_TABS_ROI,
    action="DoNothing", post_delay=250, nxt=["EX_DONE", "PICK_EPISODE"])
add("NORMAL_DONE", tpl="episode_clear", threshold=0.85, roi=TOP_CLEAR_ROI,
    action="DoNothing", post_delay=250, nxt=["TO_HARD", "GO_EX_FROM_NORMAL", "STOP_DIFFICULTY_DONE"])
add("HARD_DONE", tpl="episode_clear", threshold=0.85, roi=TOP_CLEAR_ROI,
    action="DoNothing", post_delay=250, nxt=["TO_EX", "STOP_DIFFICULTY_DONE"])
add("EX_DONE", tpl="episode_clear", threshold=0.85, roi=TOP_CLEAR_ROI,
    action="DoNothing", post_delay=250, nxt=["NEXT_CHAPTER", "STOP_DIFFICULTY_DONE"])
add("PICK_EPISODE", tpl="episode_clear", threshold=0.85, roi=TOP_CLEAR_ROI,
    inverse=True, target=[190, 186, 12, 12], post_delay=600,
    nxt=["START_QUEST"] + AFTER_START)
add("TO_HARD", tpl="diff_normal_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    target=[215, 110, 40, 16], post_delay=1100)
add("GO_EX_FROM_NORMAL", tpl="diff_normal_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    target=[350, 110, 50, 16], post_delay=1100)
add("TO_EX", tpl="diff_hard_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    target=[350, 110, 50, 16], post_delay=1100)
# Target [930,646,24,18] is inside both the wide 開始 button (no スキップ) and
# the narrow 開始 button (with スキップ).
add("START_QUEST", tpl="quest_start_text", threshold=0.85, roi=QUEST_ROI,
    target=[930, 646, 24, 18], post_delay=1200, nxt=AFTER_START)
# NEXT_CHAPTER is reached only from EX_DONE (all three switches on and EX top
# row CLEAR).  Click the gold arrow to the right of the chapter title, then wait
# for the fresh chapter's Normal tab (ON_NORMAL_TAB); the tab's own switch
# decides whether to play or continue skipping through selected difficulties.
add("NEXT_CHAPTER", tpl="next_chapter_btn", threshold=0.85, roi=[790, 5, 100, 70],
    target=[836, 32, 22, 20], post_delay=1200,
    nxt=["ON_NORMAL_TAB"])
# Stop the task cleanly when the selected difficulties are finished or the
# current tab is unselected with no selected difficulty after it.  DirectHit is
# deliberately the last item of each *_DONE / ON_*_TAB next list; disabling the
# jump nodes through interface.json options lets this node run.
NODES["STOP_DIFFICULTY_DONE"] = {
    "recognition": "DirectHit",
    "action": "StopTask",
    "post_delay": 200,
    "focus": {"Node.Action.Succeeded": "已选难度全部完成，停止任务"},
}

# ---- battle mode -------------------------------------------------------------
# オート is a passive "already fine" node.  The other three modes recognize the
# top-left mode pill and click it.  Each mode node excludes itself from its own
# next list, so after one click the engine re-evaluates: if the pill still shows
# the same mode (e.g. a popup menu opened instead of cycling) it will NOT keep
# clicking.  If the click cycles to another non-auto mode, that mode's node
# fires; when it reaches オート the passive node fires and polling resumes.
MODE_ROI = [0, 0, 220, 110]
add("BATTLE_MODE_AUTO", tpl="battle_auto", threshold=0.86, roi=MODE_ROI,
    action="DoNothing", post_delay=200)
add("BATTLE_MODE_SEMI", tpl="battle_semi", threshold=0.85, roi=MODE_ROI,
    target=[58, 24, 24, 16], post_delay=700, nxt=without("BATTLE_MODE_SEMI"))
add("BATTLE_MODE_MANUAL", tpl="battle_manual", threshold=0.85, roi=MODE_ROI,
    target=[58, 24, 24, 16], post_delay=700, nxt=without("BATTLE_MODE_MANUAL"))
add("BATTLE_MODE_COMMAND", tpl="battle_command", threshold=0.85, roi=MODE_ROI,
    target=[58, 24, 24, 16], post_delay=700, nxt=without("BATTLE_MODE_COMMAND"))

# ---- entry -------------------------------------------------------------------
PIPE: dict = {
    "$comment": "IMYS main story bot - MaaFramework v1 pipeline. Generated by tools/build_pipeline.py; edit that script, not this JSON.",
    "$notes": [
        "All ROIs/templates use 1280x720 (16:9, short side 720) client screenshots.",
        "MASTER is the polling list. Node-specific next lists drop the just-clicked node where re-clicking would toggle/loop.",
        "Quest select flow: QUEST_SELECT (quest_start_text) -> [ON_NORMAL_TAB, ON_HARD_TAB, ON_EX_TAB]. Each ON_*_TAB -> [*_DONE, PICK_EPISODE]: episode_clear positive on the top row routes to the next difficulty; episode_clear inverse (PICK_EPISODE) clicks the first episode row even when no NEW badge is shown.",
        "Top-row CLEAR routes: NORMAL_DONE -> [TO_HARD, GO_EX_FROM_NORMAL, STOP_DIFFICULTY_DONE]; HARD_DONE -> [TO_EX, STOP_DIFFICULTY_DONE]; EX_DONE -> [NEXT_CHAPTER, STOP_DIFFICULTY_DONE]. NEXT_CHAPTER clicks the chapter-title arrow and waits for the new chapter's ON_NORMAL_TAB.",
        "GUI difficulty switches (interface.json options 普通难度/困难难度/超困难难度, all default Yes) override ON_*_TAB.next, TO_HARD/TO_EX/GO_EX_FROM_NORMAL/NEXT_CHAPTER.enabled and EX_DONE.next. Turning an unselected difficulty off stops the task with STOP_DIFFICULTY_DONE, never plays it.",
        "The inverse PICK_EPISODE node is only in ON_*_TAB.next; it is never in MASTER or AFTER_START, so story/battle/loading frames cannot reach it.",
        "If 開始 is missed, AFTER_START (post-start states first) ends with QUEST_SELECT: quest screen still visible -> PICK_EPISODE clicks the first episode row again -> START_QUEST again.",
        "Player level-up popup (冥王LvUP！) uses PLAYER_LEVEL_UP_CLOSE; skill/level-up full-screen interstitials tap the centre.",
        "Batch 13: BOND_UP_CLOSE dismisses the 関係値上昇 popup with its brown 閉じる; BP_RECOVERED_CLOSE dismisses the information-only 'BPが回復しました' notice (before BP_RECOVERY_USE and all RESULT_* nodes); STORY_SINGLE_CHOICE / STORY_DOUBLE_CHOICE click the brown choice banner before STORY_SCAN (Scan stays visible on choice screens).",
        "CHAPTER_10 is still the bootstrap card from the chapter-select screen; cleared chapters advance via NEXT_CHAPTER.",
        "Battle: オート is passive; セミオート/手動/コマンド click the top-left mode pill and re-evaluate (single button cycles modes, per user).",
        "Battle defeat: click 再挑戦 (no BP consumed on defeat).",
        "New result report: 次のクエスト (RESULT_NEXT_QUEST) is checked after SORTIE so the 出撃確認 popup wins on 续关画面. Final result without 次のクエスト: RESULT_QUEST_SELECT clicks クエスト選択.",
        "All Click nodes use fixed target rects inside the real button (not target=True random points).",
        "Every Click/StopTask node has focus {Node.Action.Succeeded: text}; MFAAvalonia's log panel shows these readable click/stop lines. interface.json BP options also override BP_RECOVERY_USE.focus to match the selected item.",
        "SHOP_LIMITED_CLOSE dismisses the chapter-clear limited-shop popup via its brown 閉じる button (not ショップへ).",
        "LEVEL_UP_CONTINUE advances the full-screen 冥王スキルLvUP interstitial by tapping the centre; it may repeat for multiple pages.",
        "BP_RECOVERY_USE: base uses the LOWER green 使用 button (BP回复药 ×1). GUI option BP恢复使用 overrides BP_RECOVERY_USE to フレアライト（耀光石，每次100，upper button target）or 不使用→StopTask. AFTER_BP_USE drops BP_RECOVERY_USE from its own next list so a lingering popup cannot consume a second one.",
        "Cleared/read story: ignore Skip; STORY_SCAN handles both first-time and already-read dialogue screens.",
        "Startup / error recovery: LOAD_ERROR_RETRY clicks the left brown 再読み込み (retry) on 読み込みエラー; DOWNLOAD_ERROR_CONFIRM clicks 確認 on ダウンロードエラー; EXIT_CANCEL answers いいえ on the ゲームを終了します。 dialog; FIRST_LAUNCH_CONFIRM clicks the bottom green 確認 keeping default audio settings; TITLE_START recognizes the clean title logo and clicks the bottom-centre ゲームスタート area.",
        "COMM_ERROR_CONFIRM clicks the green 確認 button on the 通信エラー (通信がタイムアウトしました) dialog; it is checked before TITLE_START and all result-screen nodes because those buttons may still be visible behind the dialog.",
        "CONNECTION_ERROR_RETRY clicks the left brown リトライ on the 接続エラー (E07...) dialog; never タイトルに戻る.",
        "COMMUNICATING_WAIT does nothing while the bottom-right 通信中... label is visible, so clicks do not go through a blocking network state.",
        "TITLE_STANDBY_TAP recognizes the 音量ON button at the top-right of the title standby animation (the long opening animation) and taps the screen centre to wake the normal title screen.",
        "SKILL_USES_UP_CONTINUE advances the full-screen 冥王スキル 使用回数UP interstitial by tapping the centre.",
    ],
    "Main": {
        "recognition": "DirectHit",
        "action": "DoNothing",
        "next": MASTER,
        "timeout": -1,
        "rate_limit": 800,
    },
}
PIPE.update(NODES)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(PIPE, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT} ({len(NODES) + 1} nodes)")


if __name__ == "__main__":
    main()
