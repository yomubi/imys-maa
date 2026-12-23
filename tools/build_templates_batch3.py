"""Build 720p templates from the third batch of full-screen 1920x1080 screenshots.

Inputs are copied by hand into ref/batch3/original (ASCII names):
  result_next_quest.jpg   <- 战斗结束界面.jpg
  next_sortie_confirm.jpg <- 续关画面.jpg
Normalized copies go to ref/batch3/normalized; templates go to
assets/resource/image/template.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

B3 = ROOT / "ref" / "batch3"
ORIG = B3 / "original"
NORM = B3 / "normalized"
TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_v3"

# name -> (source stem in batch3/normalized, x, y, w, h) in 1280x720 space
CROPS = {
    # result report with three bottom buttons: スキップ / クエスト選択 / 次のクエスト
    "result_next_quest": ("result_next_quest", 1118, 655, 132, 41),
}


def imread(path: Path):
    return cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)


def imwrite(path: Path, img) -> None:
    ok, buf = cv2.imencode(path.suffix or ".png", img)
    if not ok:
        raise RuntimeError(f"encode failed: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    buf.tofile(str(path))


def normalize_all() -> None:
    NORM.mkdir(parents=True, exist_ok=True)
    for p in sorted(ORIG.glob("*")):
        if p.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        img = imread(p)
        if img is None:
            print(f"[skip] cannot decode {p.name}")
            continue
        if img.shape[:2] != (720, 1280):
            img = cv2.resize(img, (1280, 720), interpolation=cv2.INTER_AREA)
        out = NORM / (p.stem + ".png")
        imwrite(out, img)
        print(f"[norm] {p.name} -> {out.name} {img.shape[1]}x{img.shape[0]}")


def build() -> None:
    CAND.mkdir(parents=True, exist_ok=True)
    TPL.mkdir(parents=True, exist_ok=True)
    tiles = []
    for name, (src, x, y, w, h) in CROPS.items():
        img = imread(NORM / f"{src}.png")
        assert img is not None, src
        assert 0 <= x and 0 <= y and x + w <= img.shape[1] and y + h <= img.shape[0], (
            name, (x, y, w, h), img.shape
        )
        crop = img[y : y + h, x : x + w]
        imwrite(CAND / f"{name}.png", crop)
        imwrite(TPL / f"{name}.png", crop)
        print(f"[tpl] {name}: {src} ({x},{y},{w},{h}) -> {w}x{h}")
        z = cv2.resize(crop, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
        tile = np.full((max(z.shape[0] + 26, 80), max(z.shape[1] + 12, 240), 3), 30, np.uint8)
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
    print("\n=== cross-match report (best score on every batch3 normalized screen) ===")
    refs = {p.stem: imread(p) for p in sorted(NORM.glob("*.png"))}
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
        print(f"\n{name}: " + ", ".join(f"{rn}={sc:.3f}@{loc}" for sc, rn, loc in rows[:4]))


if __name__ == "__main__":
    normalize_all()
    build()
    match_report()
