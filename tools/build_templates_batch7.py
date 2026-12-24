"""Build templates for three-difficulty clear, next chapter and result navigation.

Sources (1280x720, ref/*/normalized):
  batch2/normalized/quest_select.png             -> quest_start_text (compact 開始, works with and without スキップ button)
  batch7/normalized/hard_all_clear.png            -> next_chapter_btn (arrow right of the chapter title)
  batch7/normalized/result_final_no_next.png      -> result_quest_select (text-only クエスト選択)
  batch7/normalized/ex_hard.png                   -> diff_ex_selected (upper-right pink fill of the selected EX tab)

Why:
- The old 300x68 quest_start template only matches the wide 開始 button.  When a
  CLEAR episode shows the extra スキップ button, 開始 gets narrower, so the old
  template misses and the quest_select dispatcher never runs.  The 93x50 crop of
  the 開始 text matches both layouts (>=0.958 on the narrow button).
- After Normal/Hard/EX are all CLEAR, the quest_select dispatcher clicks the
  next-chapter arrow.  Clicking it on a new chapter lands on Normal with a NEW
  first episode again.
- On the final result screen after clearing EX, the 次のクエスト button is gone;
  only スキップ / クエスト選択 remain.  result_quest_select clicks the latter.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_batch7"
NORM_B2 = ROOT / "ref" / "batch2" / "normalized"
NORM_B7 = ROOT / "ref" / "batch7" / "normalized"

# name -> (source path, x, y, w, h) in 1280x720 space
SOURCES = {
    "quest_start_text": (NORM_B2 / "quest_select.png", 943, 634, 93, 50),
    "next_chapter_btn": (NORM_B7 / "hard_all_clear.png", 818, 16, 58, 48),
    # Text-only crop; also matches special_boss_result (>=0.996).  Full-button
    # crop only scored 0.762 on special boss result backgrounds.
    "result_quest_select": (NORM_B7 / "result_final_no_next.png", 1132, 664, 104, 28),
    # EX tab background patch (no text).  Selected EX 1.000, unselected EX <= 0.795.
    "diff_ex_selected": (NORM_B7 / "ex_hard.png", 392, 101, 36, 20),
}


def imread(path: Path):
    return cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)


def imwrite(path: Path, img) -> None:
    ok, buf = cv2.imencode(path.suffix or ".png", img)
    if not ok:
        raise RuntimeError(f"encode failed: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    buf.tofile(str(path))


def build() -> None:
    CAND.mkdir(parents=True, exist_ok=True)
    TPL.mkdir(parents=True, exist_ok=True)
    tiles = []
    for name, (src, x, y, w, h) in SOURCES.items():
        img = imread(src)
        assert img is not None, src
        assert 0 <= x and 0 <= y and x + w <= img.shape[1] and y + h <= img.shape[0], (
            name, (x, y, w, h), img.shape
        )
        crop = img[y : y + h, x : x + w]
        imwrite(CAND / f"{name}.png", crop)
        imwrite(TPL / f"{name}.png", crop)
        print(f"[tpl] {name}: {src.relative_to(ROOT)} ({x},{y},{w},{h}) -> {w}x{h}")
        z = cv2.resize(crop, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
        tile = np.full((max(z.shape[0] + 26, 80), max(z.shape[1] + 12, 380), 3), 30, np.uint8)
        tile[0:z.shape[0], 6:6 + z.shape[1]] = z
        cv2.putText(tile, f"{name} {w}x{h}", (6, tile.shape[0] - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
    if tiles:
        W = max(t.shape[1] for t in tiles)
        H = sum(t.shape[0] for t in tiles)
        sheet = np.full((H, W, 3), 30, np.uint8)
        yy = 0
        for t in tiles:
            sheet[yy:yy + t.shape[0], 0:t.shape[1]] = t
            yy += t.shape[0]
        imwrite(CAND / "_contact_sheet.png", sheet)


def match_report() -> None:
    print("\n=== cross-match report (best score on every 1280x720 normalized screen) ===")
    refs = {}
    for folder in [ROOT / "ref" / "normalized"] + [
        ROOT / "ref" / f"batch{i}" / "normalized" for i in range(2, 8)
    ]:
        for p in sorted(folder.glob("*.png")):
            img = imread(p)
            if img is not None and img.shape[:2] == (720, 1280):
                refs[f"{folder.relative_to(ROOT / 'ref').as_posix()}/{p.stem}"] = img
    for name in SOURCES:
        tpl = imread(TPL / f"{name}.png")
        rows = []
        for rn, img in refs.items():
            res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(res)
            rows.append((float(mx), rn, loc))
        rows.sort(reverse=True)
        print(f"\n{name}:")
        for sc, rn, loc in rows[:8]:
            print(f"  {sc:.3f}  {rn} @{loc}")


if __name__ == "__main__":
    build()
    match_report()
