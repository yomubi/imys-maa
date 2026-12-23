"""Build the BP-recovery popup template from the live 1280x720 capture.

Source: ref/batch6/normalized/bp_recovery.png (copied from
ref/captures/live_after_diff.png).  The popup has two green 使用 buttons for
items and one brown 閉じる button at the bottom; recognition uses the unique
"BP回復" heading and the action clicks the bottom 閉じる, so the bot never spends
items just to dismiss the popup.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_bp"
SRC = ROOT / "ref" / "batch6" / "normalized" / "bp_recovery.png"

# name -> (x, y, w, h) in 1280x720 space
CROPS = {
    "bp_heading": (585, 66, 114, 34),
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
    img = imread(SRC)
    assert img is not None, SRC
    for name, (x, y, w, h) in CROPS.items():
        assert 0 <= x and 0 <= y and x + w <= img.shape[1] and y + h <= img.shape[0]
        crop = img[y : y + h, x : x + w]
        imwrite(CAND / f"{name}.png", crop)
        imwrite(TPL / f"{name}.png", crop)
        print(f"[tpl] {name}: {SRC.relative_to(ROOT)} ({x},{y},{w},{h}) -> {w}x{h}")


def match_report() -> None:
    print("\n=== cross-match report (max score on other 1280x720 screens) ===")
    refs = [SRC]
    for sub in ("normalized", "batch2/normalized", "batch3/normalized",
                "batch4/normalized", "batch5/normalized"):
        refs.extend(sorted((ROOT / "ref" / sub).glob("*.png")))
    for name in CROPS:
        tpl = imread(TPL / f"{name}.png")
        rows = []
        for p in refs:
            img = imread(p)
            if img is None or img.shape[:2] != (720, 1280):
                continue
            res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(res)
            rows.append((float(mx), p.stem, loc))
        rows.sort(reverse=True)
        print(f"\n{name}:")
        for sc, rn, loc in rows[:5]:
            print(f"  {sc:.3f}  {rn} @{loc}")


if __name__ == "__main__":
    build()
    match_report()
