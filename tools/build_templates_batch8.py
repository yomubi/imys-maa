"""Build templates for the startup / error / title screens (batch 8).

Sources (ref/batch8/normalized, already 1280x720):
  load_error.png     -> load_error_title      (読み込みエラー heading)
  download_error.png -> download_error_title  (ダウンロードエラー heading)
  exit_confirm.png   -> exit_confirm_text     (ゲームを終了します。よろしいですか？)
  first_launch.png   -> first_launch_text     (このゲームでは音声が再生されます。音量にご注意ください。)
  title.png          -> title_logo            (あいりすミスティリアR logo + subtitle)

All crops are taken from clean reference screenshots without annotation arrows.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

NORM_B8 = ROOT / "ref" / "batch8" / "normalized"
TPL = ROOT / "assets" / "resource" / "image" / "template"
CAND = ROOT / ".tmp" / "candidates_batch8"

# name -> (source stem in batch8/normalized, x, y, w, h) in 1280x720 space
CROPS = {
    "load_error_title": ("load_error", 525, 162, 235, 44),
    "download_error_title": ("download_error", 497, 156, 290, 46),
    "exit_confirm_text": ("exit_confirm", 520, 302, 230, 74),
    "first_launch_text": ("first_launch", 448, 105, 374, 66),
    "title_logo": ("title", 305, 280, 670, 180),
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
        img = imread(NORM_B8 / f"{src}.png")
        assert img is not None, src
        assert 0 <= x and 0 <= y and x + w <= img.shape[1] and y + h <= img.shape[0], (
            name, (x, y, w, h), img.shape
        )
        crop = img[y : y + h, x : x + w]
        imwrite(CAND / f"{name}.png", crop)
        imwrite(TPL / f"{name}.png", crop)
        print(f"[tpl] {name}: {src} ({x},{y},{w},{h}) -> {w}x{h}")
        scale = 2 if max(w, h) <= 320 else 1
        z = cv2.resize(crop, (w * scale, h * scale), interpolation=cv2.INTER_LANCZOS4)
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
    print("\n=== cross-match report on all normalized screens ===")
    refs = {}
    folders = [ROOT / "ref" / "normalized"] + [
        ROOT / "ref" / f"batch{i}" / "normalized" for i in range(2, 9)
    ]
    for folder in folders:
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
