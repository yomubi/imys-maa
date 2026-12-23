"""Generate assets/resource/pipeline/main_story.json for the IMYS story bot.

MaaFramework v1 pipeline (flat JSON).  Edit the lists/nodes here, then run:
    C:\\Users\\mo127\\AppData\\Local\\Programs\\Python\\Python312\\python.exe tools\\build_pipeline.py
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "resource" / "pipeline" / "main_story.json"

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
    "REWARD_CLOSE",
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


def add(name: str, *, tpl: str, threshold: float, roi=None, action: str = "Click",
         target=True, post_delay: int = 800, nxt=None, inverse: bool = False) -> None:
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
add("REWARD_CLOSE", tpl="reward_close", threshold=0.85, roi=[520, 590, 260, 90],
    target=[625, 616, 32, 20], post_delay=700)

# ---- BP recovery popup -------------------------------------------------------
# When BP is empty this popup appears (no second confirmation).  User's rule
# (2026-12-22 23:02): spend exactly one BP回復薬, never フレアライト.  The lower
# green 使用 button is at x 890..1018, y 360..408 in 1280x720.
add("BP_RECOVERY_USE", tpl="bp_heading", threshold=0.85, roi=[500, 50, 300, 80],
    target=[930, 368, 48, 28], post_delay=1200, nxt=AFTER_BP_USE)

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
# at all.  Only a CLEAR badge means cleared.  So the old NEW-badge picker is
# replaced by:
#   QUEST_SELECT (quest_start_text, DoNothing) -> next list [TOP_CLEARED, PICK_EPISODE]
#   * TOP_CLEARED: episode_clear template on the top episode row (y 145..245).
#     DoNothing -> [TO_HARD, TO_EX, NEXT_CHAPTER]:
#       - ノーマル selected (diff_normal_selected) -> TO_HARD clicks ハード
#       - ハード selected  (diff_hard_selected)    -> TO_EX clicks EXハード
#       - EX selected (neither tab selected)     -> NEXT_CHAPTER clicks the arrow
#   * PICK_EPISODE: episode_clear with inverse=true on the same top-row ROI.
#     It fires when the top row is NOT cleared (with or without NEW) and clicks
#     the first episode row -> START_QUEST -> START_QUEST.next = AFTER_START.
# The inverse node is only reached inside QUEST_SELECT.next / NORMAL_READY.next,
# which are entered immediately after a positive "quest select screen" match;
# it is never placed in MASTER or AFTER_START, so story/battle/loading frames
# cannot reach it.
# After clicking a tab TO_HARD/TO_EX go back to MASTER; QUEST_SELECT runs again
# on the new difficulty and the same CLEAR check picks an uncleared episode or
# advances to the next difficulty.
# AFTER_START lists the post-start states first and ends with QUEST_SELECT: a
# missed 開始 click leaves the screen on quest_select -> QUEST_SELECT matches
# at the end -> PICK_EPISODE clicks the first episode row again -> START_QUEST.
# ノーマル tab rect: [33,98..156,138]; ハード tab: [163,98..290,139];
# EXハード tab: ~[300,98..440,139]; top episode row: y 145..245.
# Fixed rect targets are tiny boxes inside the real clickable element.
QUEST_ROI = [760, 560, 520, 160]
DIFF_TABS_ROI = [20, 90, 450, 55]
TOP_CLEAR_ROI = [25, 145, 330, 100]
add("QUEST_SELECT", tpl="quest_start_text", threshold=0.85, roi=QUEST_ROI,
    action="DoNothing", post_delay=200, nxt=["TOP_CLEARED", "PICK_EPISODE"])
add("TOP_CLEARED", tpl="episode_clear", threshold=0.85, roi=TOP_CLEAR_ROI,
    action="DoNothing", post_delay=250, nxt=["TO_HARD", "TO_EX", "NEXT_CHAPTER"])
add("PICK_EPISODE", tpl="episode_clear", threshold=0.85, roi=TOP_CLEAR_ROI,
    inverse=True, target=[190, 186, 12, 12], post_delay=600,
    nxt=["START_QUEST"] + AFTER_START)
add("TO_HARD", tpl="diff_normal_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    target=[215, 110, 40, 16], post_delay=1100)
add("TO_EX", tpl="diff_hard_selected", threshold=0.85, roi=DIFF_TABS_ROI,
    target=[350, 110, 50, 16], post_delay=1100)
# Target [930,646,24,18] is inside both the wide 開始 button (no スキップ) and
# the narrow 開始 button (with スキップ).
add("START_QUEST", tpl="quest_start_text", threshold=0.85, roi=QUEST_ROI,
    target=[930, 646, 24, 18], post_delay=1200, nxt=AFTER_START)
# Only reachable from TOP_CLEARED.next when all three difficulties are CLEAR.
# Recognized by the gold arrow to the right of the chapter title.
# After clicking it, do NOT return to MASTER: if the old EX all-CLEAR frame
# lingers during loading, MASTER -> QUEST_SELECT -> TOP_CLEARED -> NEXT_CHAPTER
# would click the arrow again and could skip a chapter.  Wait for the new
# chapter's ノーマル selected tab (NORMAL_READY) and then pick its first
# episode (which is not cleared; NEW may or may not be shown).
NORMAL_READY_ROI = DIFF_TABS_ROI
add("NORMAL_READY", tpl="diff_normal_selected", threshold=0.85, roi=NORMAL_READY_ROI,
    action="DoNothing", post_delay=250, nxt=["PICK_EPISODE"])
add("NEXT_CHAPTER", tpl="next_chapter_btn", threshold=0.85, roi=[790, 5, 100, 70],
    target=[836, 32, 22, 20], post_delay=1200,
    nxt=["NORMAL_READY"])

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
        "Quest select flow uses QUESt_start_text plus the top episode row's CLEAR badge: QUEST_SELECT -> [TOP_CLEARED, PICK_EPISODE]. An episode is cleared only when episode_clear is visible on the top row; otherwise PICK_EPISODE (episode_clear inverse=true) clicks the first episode row, even when no NEW badge is shown.",
        "When the top row is CLEAR: TO_HARD (ノーマル selected) -> TO_EX (ハード selected) -> NEXT_CHAPTER (EXハード selected). NEXT_CHAPTER clicks the chapter-title right arrow and waits for the new chapter's ノーマル selected tab (NORMAL_READY), then picks its first uncleared episode.",
        "The inverse PICK_EPISODE node is only in QUEST_SELECT.next / NORMAL_READY.next; it is never in MASTER or AFTER_START, so story/battle/loading frames cannot reach it.",
        "If 開始 is missed, AFTER_START (post-start states first) ends with QUEST_SELECT: quest screen still visible -> PICK_EPISODE clicks the first episode row again -> START_QUEST again.",
        "Player level-up popup (冥王LvUP！) uses PLAYER_LEVEL_UP_CLOSE; skill/level-up full-screen interstitials tap the centre.",
        "CHAPTER_10 is still the bootstrap card from the chapter-select screen; cleared chapters advance via NEXT_CHAPTER.",
        "Battle: オート is passive; セミオート/手動/コマンド click the top-left mode pill and re-evaluate (single button cycles modes, per user).",
        "Battle defeat: click 再挑戦 (no BP consumed on defeat).",
        "New result report: 次のクエスト (RESULT_NEXT_QUEST) is checked after SORTIE so the 出撃確認 popup wins on 续关画面. Final result without 次のクエスト: RESULT_QUEST_SELECT clicks クエスト選択.",
        "All Click nodes use fixed target rects inside the real button (not target=True random points).",
        "SHOP_LIMITED_CLOSE dismisses the chapter-clear limited-shop popup via its brown 閉じる button (not ショップへ).",
        "LEVEL_UP_CONTINUE advances the full-screen 冥王スキルLvUP interstitial by tapping the centre; it may repeat for multiple pages.",
        "BP_RECOVERY_USE: when BP is empty, use exactly one BP回復薬 via the LOWER green 使用 button (never the upper フレアライト). AFTER_BP_USE drops BP_RECOVERY_USE from its own next list so a lingering popup cannot consume a second bottle.",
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
