"""Build templates for the communication error dialog (batch 9).

Source (ref/batch9/normalized, 1280x720):
  comm_error.png -> comm_error_title (通信エラー heading)
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

NORM_B9 = ROOT / "ref" / "batch9" / "normalized"
TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_batch9"

CROPS = {
    "comm_error_title": ("comm_error", 562, 164, 155, 38),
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
    for name, (src, x, y, w, h) in CROPS.items():
        img = imread(NORM_B9 / f"{src}.png")
        assert img is not None, src
        assert 0 <= x and 0 <= y and x + w <= img.shape[1] and y + h <= img.shape[0], (
            name, (x, y, w, h), img.shape
        )
        crop = img[y : y + h, x : x + w]
        imwrite(CAND / f"{name}.png", crop)
        imwrite(TPL / f"{name}.png", crop)
        print(f"[tpl] {name}: {src} ({x},{y},{w},{h}) -> {w}x{h}")


def match_report() -> None:
    print("\n=== cross-match report on all normalized screens ===")
    refs = {}
    folders = [ROOT / "ref" / "normalized"] + [
        ROOT / "ref" / f"batch{i}" / "normalized" for i in range(2, 10)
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
            if tpl.shape[0] > img.shape[0] or tpl.shape[1] > img.shape[1]:
                continue
            res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(res)
            rows.append((float(mx), rn, loc))
        rows.sort(reverse=True)
        print(f"\n{name}:")
        for sc, rn, loc in rows[:6]:
            print(f"  {sc:.3f}  {rn} @{loc}")


if __name__ == "__main__":
    build()
    match_report()
