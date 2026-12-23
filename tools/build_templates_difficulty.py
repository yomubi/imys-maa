"""Build difficulty-progression templates from already-normalized screenshots.

Sources (1280x720, ref/*/normalized):
  batch2/normalized/quest_select.png     -> episode_new, diff_normal_selected
  batch5/normalized/hard_difficulty.png  -> diff_hard_selected

- episode_new: the NEW badge on the top episode row. Present on both Normal and
  Hard quest-select screens, so the pipeline can tell "there is still an
  uncleared story episode on this difficulty" without OCR.
- diff_normal_selected / diff_hard_selected: highlighted difficulty tab. Used
  only when there is no NEW badge on the selected difficulty, to decide which
  next tab to click (ノーマル -> ハード -> EXハード).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_diff"
NORM_OLD = ROOT / "ref" / "normalized"
NORM_B2 = ROOT / "ref" / "batch2" / "normalized"
NORM_B3 = ROOT / "ref" / "batch3" / "normalized"
NORM_B4 = ROOT / "ref" / "batch4" / "normalized"
NORM_B5 = ROOT / "ref" / "batch5" / "normalized"

# name -> (source path, x, y, w, h) in 1280x720 space
SOURCES = {
    "episode_new": (NORM_B2 / "quest_select.png", 40, 152, 56, 26),
    # Difficulty tabs: keep the text + coloured rounded background, but leave
    # the slime mascot on the left out of the template (it may animate/blink).
    "diff_normal_selected": (NORM_B2 / "quest_select.png", 56, 98, 100, 40),
    "diff_hard_selected": (NORM_B5 / "hard_difficulty.png", 197, 98, 92, 41),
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
        tile = np.full((max(z.shape[0] + 26, 80), max(z.shape[1] + 12, 360), 3), 30, np.uint8)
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
    for folder in (NORM_OLD, NORM_B2, NORM_B3, NORM_B4, NORM_B5):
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
        for sc, rn, loc in rows[:5]:
            print(f"  {sc:.3f}  {rn} @{loc}")


if __name__ == "__main__":
    build()
    match_report()
