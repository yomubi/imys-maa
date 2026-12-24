#!/usr/bin/env python3
"""IMYS main-story bot entry point (MaaFramework 6.x Python binding).

Commands
    python main.py windows        list visible desktop windows (find the game hint)
    python main.py check          load the resource bundle and print pipeline nodes
    python main.py snap [--name]  save one 1280x720 screenshot of the game window
    python main.py run            find the game window and start the Main task
"""
from __future__ import annotations

import argparse
import os
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

PYDEPS = ROOT / "pydeps"
if str(PYDEPS) not in sys.path:
    sys.path.insert(0, str(PYDEPS))

BIN_DIR = PYDEPS / "maa" / "bin"
if hasattr(os, "add_dll_directory"):
    _DLL_DIR_HANDLE = os.add_dll_directory(str(BIN_DIR))
os.environ["PATH"] = str(BIN_DIR) + os.pathsep + os.environ.get("PATH", "")

from maa.library import Library  # noqa: E402

Library.open(BIN_DIR)

from maa.controller import Win32Controller  # noqa: E402
from maa.define import (  # noqa: E402
    LoggingLevelEnum,
    MaaWin32InputMethodEnum,
    MaaWin32ScreencapMethodEnum,
)
from maa.resource import Resource  # noqa: E402
from maa.tasker import Tasker  # noqa: E402
from maa.toolkit import Toolkit  # noqa: E402
from maa.context import ContextEventSink  # noqa: E402

from readable_log import format_action_event  # noqa: E402

RESOURCE_DIR = ROOT / "assets" / "resource"
PIPELINE_DIR = RESOURCE_DIR / "pipeline"
LOG_DIR = ROOT / "logs"
CAPTURE_DIR = ROOT / "ref" / "captures"
DEFAULT_TITLE = "あいりすミスティリア"

SCREENCAP = {
    "background": MaaWin32ScreencapMethodEnum.Background,
    "foreground": MaaWin32ScreencapMethodEnum.Foreground,
    "gdi": MaaWin32ScreencapMethodEnum.ScreenDC,
    "dxgi-window": MaaWin32ScreencapMethodEnum.DXGI_DesktopDup_Window,
    "frame-pool": MaaWin32ScreencapMethodEnum.FramePool,
    "print-window": MaaWin32ScreencapMethodEnum.PrintWindow,
}
INPUT = {
    "seize": MaaWin32InputMethodEnum.Seize,
    "send-message": MaaWin32InputMethodEnum.SendMessage,
    "post-message": MaaWin32InputMethodEnum.PostMessage,
}
LOG_LEVELS = {
    "error": LoggingLevelEnum.Error,
    "warn": LoggingLevelEnum.Warn,
    "info": LoggingLevelEnum.Info,
    "debug": LoggingLevelEnum.Debug,
}


class ReadableLogSink(ContextEventSink):
    """Print friendly click lines for successful actions; tiny dictionary lookup only."""

    def __init__(self, file_path: Path | None = None) -> None:
        self._lock = threading.Lock()
        self._file = None
        if file_path is not None:
            file_path.parent.mkdir(parents=True, exist_ok=True)
            self._file = file_path.open("a", encoding="utf-8", buffering=1)

    def close(self) -> None:
        with self._lock:
            if self._file is not None:
                try:
                    self._file.close()
                finally:
                    self._file = None

    def on_raw_notification(self, context, msg: str, details: dict) -> None:
        if msg != "Node.Action.Succeeded":
            return
        try:
            text = format_action_event(msg, details)
        except Exception:
            return
        if not text:
            return
        line = f"[{time.strftime('%H:%M:%S')}] {text}"
        with self._lock:
            try:
                print(line, flush=True)
            except Exception:
                pass
            if self._file is not None:
                try:
                    self._file.write(line + "\n")
                    self._file.flush()
                except Exception:
                    pass


def new_run_log_dir() -> Path:
    """Create a fresh log directory for this run: logs/YYYYMMDD-HHMMSS[-N]."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    run_dir = LOG_DIR / stamp
    n = 1
    while run_dir.exists():
        run_dir = LOG_DIR / f"{stamp}-{n}"
        n += 1
    run_dir.mkdir(parents=False, exist_ok=False)
    return run_dir


def hwnd_int(win) -> int:
    h = win.hwnd
    return int(h.value if hasattr(h, "value") else h)


def cmd_windows(args: argparse.Namespace) -> int:
    wins = Toolkit.find_desktop_windows()
    needle = (args.filter or "").lower()
    rows = [w for w in wins if (not needle or needle in w.window_name.lower())]
    for w in sorted(rows, key=lambda x: x.window_name):
        print(f"0x{hwnd_int(w):08X}  {w.window_name}  [{w.class_name}]")
    print(f"total: {len(rows)} window(s)")
    return 0


def cmd_check(_args: argparse.Namespace) -> int:
    print("MaaFramework:", Library.version())
    res = Resource()
    job = res.post_bundle(str(RESOURCE_DIR))
    job.wait()
    if not job.succeeded or not res.loaded:
        print("[resource] load failed:", res.get_load_detail(job.job_id))
        return 1
    nodes = res.node_list
    print(f"[resource] loaded ok, {len(nodes)} node(s):")
    for name in nodes:
        print("  -", name)
    if "Main" not in nodes:
        print("[resource] entry node 'Main' missing")
        return 2
    return 0


def find_window(args: argparse.Namespace):
    wins = Toolkit.find_desktop_windows()
    if args.hwnd is not None:
        for w in wins:
            if hwnd_int(w) == args.hwnd:
                return w
        print(f"[window] hwnd 0x{args.hwnd:X} not found in desktop window list")
        return None
    needle = args.title
    hits = [w for w in wins if needle in w.window_name]
    if not hits:
        print(f"[window] no window title containing {needle!r}; run `main.py windows` to look it up")
        return None
    exact = [w for w in hits if w.window_name == needle]
    return (exact or hits)[0]


def make_controller(win, args: argparse.Namespace) -> Win32Controller:
    ctrl = Win32Controller(
        win.hwnd,
        screencap_method=int(SCREENCAP[args.capture]),
        mouse_method=int(INPUT[args.input]),
        keyboard_method=int(INPUT[args.input]),
    )
    ctrl.set_screenshot_target_short_side(720)
    conn = ctrl.post_connection()
    conn.wait()
    if not conn.succeeded:
        raise RuntimeError("controller connection failed")
    return ctrl


def cmd_snap(args: argparse.Namespace) -> int:
    import cv2

    win = find_window(args)
    if win is None:
        return 2
    print(f"[window] {hwnd_int(win):#010x} {win.window_name}")
    ctrl = make_controller(win, args)
    try:
        job = ctrl.post_screencap()
        job.wait()
        if not job.succeeded:
            print("[snap] screencap failed")
            return 3
        img = job.get()
        h, w = img.shape[:2]
        name = args.name or time.strftime("%Y%m%d-%H%M%S")
        out_dir = Path(args.out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / f"{name}.png"
        ok, buf = cv2.imencode(".png", img)
        if not ok:
            print("[snap] encode failed")
            return 4
        buf.tofile(str(out))
        print(f"[snap] saved {out} ({w}x{h})")
        if (w, h) != (1280, 720):
            print("[snap] warning: not 1280x720; check window client aspect ratio (should be 16:9)")
        return 0
    finally:
        ctrl.post_inactive().wait()


def cmd_run(args: argparse.Namespace) -> int:
    run_log_dir = new_run_log_dir()
    Tasker.set_stdout_level(LOG_LEVELS[args.log_level])
    Tasker.set_log_dir(str(run_log_dir))
    Tasker.set_save_draw(False)
    print(f"[log] {run_log_dir / 'maafw.log'}")

    win = find_window(args)
    if win is None:
        return 2
    print(f"[window] {hwnd_int(win):#010x} {win.window_name}")

    res = Resource()
    job = res.post_bundle(str(RESOURCE_DIR))
    job.wait()
    if not job.succeeded or not res.loaded:
        print("[resource] load failed:", res.get_load_detail(job.job_id))
        return 1

    ctrl = make_controller(win, args)
    tasker = Tasker()
    if not tasker.bind(res, ctrl) or not tasker.inited:
        print("[tasker] bind/inited failed")
        return 3

    readable_path = run_log_dir / "readable.log"
    sink = ReadableLogSink(readable_path)
    sink_id = tasker.add_context_sink(sink)
    if sink_id is None:
        print("[log] readable sink attach failed; continuing without click lines")
    else:
        print(f"[log] readable: {readable_path}")

    task = tasker.post_task(args.entry)
    print(f"[run] entry={args.entry} started; Ctrl+C in this window stops the task")
    try:
        while task.running:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\n[run] stopping...")
        tasker.post_stop().wait()
    finally:
        try:
            ctrl.post_inactive().wait()
        except Exception:
            pass
        sink.close()
    print(f"[run] finished; succeeded={task.succeeded}")
    return 0 if task.succeeded else 4


def add_window_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--title", default=DEFAULT_TITLE, help="substring of the game window title")
    p.add_argument("--hwnd", type=lambda s: int(s, 0), default=None, help="window handle (hex or int)")
    p.add_argument("--capture", choices=list(SCREENCAP), default="background")
    p.add_argument("--input", choices=list(INPUT), default="seize")


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="IMYS main story bot (MaaFramework)")
    sub = p.add_subparsers(dest="cmd", required=True)

    w = sub.add_parser("windows", help="list desktop windows")
    w.add_argument("--filter", default=None)
    w.set_defaults(func=cmd_windows)

    c = sub.add_parser("check", help="load resource bundle and list pipeline nodes")
    c.set_defaults(func=cmd_check)

    s = sub.add_parser("snap", help="save one screenshot of the game window")
    add_window_args(s)
    s.add_argument("--name", default=None)
    s.add_argument("--out-dir", default=str(CAPTURE_DIR))
    s.set_defaults(func=cmd_snap)

    r = sub.add_parser("run", help="start the Main pipeline task")
    add_window_args(r)
    r.add_argument("--entry", default="Main")
    r.add_argument("--log-level", choices=list(LOG_LEVELS), default="info")
    r.set_defaults(func=cmd_run)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
