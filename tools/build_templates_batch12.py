"""Build templates added in batch 12 (2026-12-23).

Sources (1280x720 normalized screenshots):
  batch12/normalized/player_level_up.png  -> player_level_up_title (冥王LvUP！ popup heading)
  batch7/normalized/hard_all_clear.png    -> episode_clear (CLEAR badge on the top episode row)
  batch7/normalized/result_final_no_next.png -> result_quest_select (text-only クエスト選択)

Why result_quest_select changed:
  The old 143x46 button crop scored only 0.762 on special_boss_result.png.
  The 104x28 text crop matches all result variants (final normal, special boss,
  next-quest result, commute error over result) at >=0.996.

Why episode_clear:
  An episode may be uncleared without showing NEW.  Treat the top episode row as
  cleared only when the CLEAR badge is visible there; otherwise select it.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_batch12"

# name -> (source relative to ref/, x, y, w, h)
CROPS = {
    "player_level_up_title": ("batch12/normalized/player_level_up.png", 536, 176, 200, 40),
    "episode_clear": ("batch7/normalized/hard_all_clear.png", 36, 151, 80, 30),
    "result_quest_select": ("batch7/normalized/result_final_no_next.png", 1132, 664, 104, 28),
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
    for name, (src, x, y, w, h) in CROPS.items():
        img = imread(ROOT / "ref" / src)
        assert img is not None, src
        assert 0 <= x and 0 <= y and x + w <= img.shape[1] and y + h <= img.shape[0], (
            name, (x, y, w, h), img.shape
        )
        crop = img[y : y + h, x : x + w]
        imwrite(CAND / f"{name}.png", crop)
        imwrite(TPL / f"{name}.png", crop)
        print(f"[tpl] {name}: {src} ({x},{y},{w},{h}) -> {w}x{h}")
        z = cv2.resize(crop, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
        tile = np.full((max(z.shape[0] + 26, 80), max(z.shape[1] + 12, 380), 3), 30, np.uint8)
        tile[0:z.shape[0], 6:6 + z.shape[1]] = z
        cv2.putText(tile, f"{name} {w}x{h}", (6, tile.shape[0] - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
    W = max(t.shape[1] for t in tiles)
    H = sum(t.shape[0] for t in tiles)
    sheet = np.full((H, W, 3), 30, np.uint8)
    yy = 0
    for t in tiles:
        sheet[yy:yy + t.shape[0], 0:t.shape[1]] = t
        yy += t.shape[0]
    imwrite(CAND / "_contact_sheet.png", sheet)


def match_report() -> None:
    print("\n=== cross-match report on all 1280x720 normalized screens ===")
    refs = {}
    folders = [ROOT / "ref" / "normalized"] + [
        ROOT / "ref" / f"batch{i}" / "normalized" for i in range(2, 13)
    ]
    for folder in folders:
        if not folder.exists():
            continue
        for p in sorted(folder.glob("*.png")):
            img = imread(p)
            if img is not None and img.shape[:2] == (720, 1280):
                refs[f"{folder.relative_to(ROOT / 'ref').as_posix()}/{p.stem}"] = img
    for name in CROPS:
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
