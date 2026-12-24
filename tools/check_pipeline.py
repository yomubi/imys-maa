"""Static sanity check: run every TemplateMatch node of the pipeline over the
normalized reference screenshots and print which nodes would fire where.

This does not replace a real run in the game; it only guards against ROIs that
are off, overlapping buttons, or thresholds that are too loose.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pydeps"))

import cv2
import numpy as np

PIPE = ROOT / "assets" / "resource" / "pipeline" / "main_story.json"
IMG_ROOT = ROOT / "assets" / "resource" / "image"
NORM = ROOT / "ref" / "normalized"
NORM_B2 = ROOT / "ref" / "batch2" / "normalized"
NORM_B3 = ROOT / "ref" / "batch3" / "normalized"
NORM_B4 = ROOT / "ref" / "batch4" / "normalized"
NORM_B5 = ROOT / "ref" / "batch5" / "normalized"
NORM_B6 = ROOT / "ref" / "batch6" / "normalized"
NORM_B7 = ROOT / "ref" / "batch7" / "normalized"
NORM_B8 = ROOT / "ref" / "batch8" / "normalized"
NORM_B9 = ROOT / "ref" / "batch9" / "normalized"
NORM_B10 = ROOT / "ref" / "batch10" / "normalized"
NORM_B11 = ROOT / "ref" / "batch11" / "normalized"
NORM_B12 = ROOT / "ref" / "batch12" / "normalized"
NORM_B13 = ROOT / "ref" / "batch13" / "normalized"


def load(path: Path, flags=cv2.IMREAD_COLOR):
    return cv2.imdecode(np.fromfile(str(path), np.uint8), flags)


def best_score(node: dict, img: np.ndarray) -> tuple[float, tuple[int, int]]:
    tpl = load(IMG_ROOT / node["template"])
    h, w = img.shape[:2]
    roi = node.get("roi")
    if roi and (w, h) == (1280, 720):
        x, y, rw, rh = roi
        x = max(0, min(x, w))
        y = max(0, min(y, h))
        rw = min(rw, w - x)
        rh = min(rh, h - y)
        region = img[y : y + rh, x : x + rw]
        res = cv2.matchTemplate(region, tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        return float(mx), (loc[0] + x, loc[1] + y)
    if tpl.shape[0] > h or tpl.shape[1] > w:
        return -1.0, (-1, -1)
    res = cv2.matchTemplate(img, tpl, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(res)
    return float(mx), loc


def main() -> int:
    pipe = json.loads(PIPE.read_text(encoding="utf-8"))
    nodes = {
        name: node
        for name, node in pipe.items()
        if not name.startswith("$") and node.get("recognition") == "TemplateMatch"
    }
    print(f"TemplateMatch nodes: {len(nodes)}")
    extra = [Path(a) for a in sys.argv[1:]]
    refs = extra if extra else (
        sorted(NORM.glob("*.png"))
        + sorted(NORM_B2.glob("*.png"))
        + sorted(NORM_B3.glob("*.png"))
        + sorted(NORM_B4.glob("*.png"))
        + sorted(NORM_B5.glob("*.png"))
        + sorted(NORM_B6.glob("*.png"))
        + sorted(NORM_B7.glob("*.png"))
        + sorted(NORM_B8.glob("*.png"))
        + sorted(NORM_B9.glob("*.png"))
        + sorted(NORM_B10.glob("*.png"))
        + sorted(NORM_B11.glob("*.png"))
        + sorted(NORM_B12.glob("*.png"))
        + sorted(NORM_B13.glob("*.png"))
    )
    for ref in refs:
        img = load(ref)
        h, w = img.shape[:2]
        print(f"\n== {ref.name} ({w}x{h}) ==")
        hits = []
        for name, node in nodes.items():
            score, loc = best_score(node, img)
            thr = node.get("threshold", 0.7)
            raw_ok = score >= thr
            matched = (not raw_ok) if node.get("inverse") else raw_ok
            mark = "HIT " if matched else "    "
            inv = " inverse" if node.get("inverse") else ""
            print(f"  {mark}{name:18s} score={score:.3f} thr={thr} at={loc}{inv}")
            if matched:
                hits.append(name)
        print("  -> raw node order:", hits or "(none)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
