"""Build 720p templates for the IMYS MaaFramework resource from reference screenshots.

Reference screenshots live in ref/original (untouched).  This script normalises them
to a 1280x720 client area under ref/normalized, then crops templates into
assets/resource/image/template.  It also reports the best template-match score on
every reference screenshot so we can catch overlapping/copy-paste mistakes early.

Run with the project's bundled Python (no extra env needed):
    C:\\Users\\mo127\\AppData\\Local\\Programs\\Python\\Python312\\python.exe tools\\build_templates.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np
from PIL import Image

REF = ROOT / "ref" / "original"
NORM = ROOT / "ref" / "normalized"
CAND = ROOT / ".tmp" / "candidates"
TPL = ROOT / "assets" / "resource" / "image" / "template"

# (source file, x, y, w, h) in 1280x720 client space
CROPS = {
    "main_story_btn": ("01_main_story_card.png", 58, 339, 166, 38),
    "chapter_10": ("02_chapters.png", 715, 322, 236, 66),
    "tab_normal": ("03_difficulty_list.png", 56, 40, 110, 28),
    "scan_btn": ("04_story_scan_a.png", 831, 575, 71, 28),
    "battle_auto": ("05_battle.png", 8, 12, 96, 50),
    "reward_close": ("06_reward_popup.png", 546, 600, 190, 52),
    "btn_next": ("07_result_next.png", 1030, 650, 214, 52),
    "sortie_btn": ("09_sortie_confirm.png", 656, 525, 218, 56),
}

# Screens whose raw pixels are full-window screenshots (title bar rows 0..37,
# client rows 38..758, optional 1px window edge at the bottom).
FULL_WINDOW = {
    "04_story_scan_a.png",
    "05_battle.png",
    "06_reward_popup.png",
    "07_result_next.png",
    "08_story_scan_b.png",
    "09_sortie_confirm.png",
}
# Small UI crops that are already 720p-scale pixel-for-pixel.
SMALL = {
    "01_main_story_card.png",
    "02_chapters.png",
    "03_difficulty_list.png",
}


def normalize(name: str, im: Image.Image) -> Image.Image:
    im = im.convert("RGB")
    if name in FULL_WINDOW:
        w = im.width
        im = im.crop((0, 38, w, 758))  # client area: 38..757
        if im.size != (1280, 720):
            im = im.resize((1280, 720), Image.LANCZOS)
    return im


def prepare_refs() -> None:
    NORM.mkdir(parents=True, exist_ok=True)
    for p in sorted(REF.glob("*.png")):
        im = normalize(p.name, Image.open(p))
        im.save(NORM / p.name)
        print(f"[ref] {p.name} -> {im.size}")


def build_templates() -> None:
    CAND.mkdir(parents=True, exist_ok=True)
    TPL.mkdir(parents=True, exist_ok=True)
    for tpl_name, (src, x, y, w, h) in CROPS.items():
        im = Image.open(NORM / src)
        assert x >= 0 and y >= 0 and x + w <= im.width and y + h <= im.height, (
            tpl_name, (x, y, w, h), im.size
        )
        crop = im.crop((x, y, x + w, y + h))
        crop.save(CAND / f"{tpl_name}.png")
        # save a 2x preview with a thin magenta border so we can eyeball the crop
        prev = Image.new("RGB", (w * 2 + 6, h * 2 + 6), (255, 0, 255))
        prev.paste(crop.resize((w * 2, h * 2), Image.LANCZOS), (3, 3))
        prev.save(CAND / f"{tpl_name}_preview.png")
        crop.save(TPL / f"{tpl_name}.png")
        print(f"[tpl] {tpl_name}: {src} ({x},{y},{w},{h})")


def match_report() -> None:
    print("\n=== template match report (TM_CCOEFF_NORMED, on 1280x720 refs) ===")
    refs = {p.name: cv2.imdecode(np.fromfile(str(p), np.uint8), cv2.IMREAD_COLOR)
            for p in sorted(NORM.glob("*.png"))}
    for tpl_name in CROPS:
        tpl = cv2.imdecode(np.fromfile(str(TPL / f"{tpl_name}.png"), np.uint8), cv2.IMREAD_COLOR)
        print(f"\n{tpl_name} {tpl.shape[1]}x{tpl.shape[0]}")
        for name, img in refs.items():
            if img.shape[0] < tpl.shape[0] or img.shape[1] < tpl.shape[1]:
                continue
            res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
            _, mx, _, loc = cv2.minMaxLoc(res)
            if mx >= 0.55:
                print(f"  {name}: score={mx:.3f} at {loc}")


if __name__ == "__main__":
    prepare_refs()
    build_templates()
    match_report()
