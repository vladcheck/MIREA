#!/usr/bin/env python3
"""shot.py — capture a macOS window bitmap as a PNG figure (agent helper).

Usage:
  python3 shot.py --do-script '<command>' --name <image-name-without-extension> --out <absolute-output-dir>
  python3 shot.py --window-id <id> --name <image-name-without-extension> --out <absolute-output-dir>

Preferred: --do-script runs the command in the session Terminal window via `do script`
(the SAME window is reused across calls — commands queue sequentially in it; the
window id is resolved from the do-script return value on first use and persisted).
Do NOT resolve the id with `get id of front window`:
Terminal does not reliably bring the new window to front, so the front window is
often the caller's own shell and the capture shows the wrong content (hit
2026-12-07). --window-id remains for capturing a window you already know.
--new-window forces a fresh session window; --close-session closes it at the end
of work. For UI chains whose own screencapture writes the output, pass
--no-capture.

Every run logs the target window's title before capture; verify the title and the
PNG content before filing the figure. Writes <out>/<name>.png via
`screencapture -o -l<id>` (window bitmap, retina 2x, works even when covered).
Exit codes: 0 ok, 2 usage, 3 capture failure. Every failure prints what to DO
next, not just what broke.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

MIN_BYTES = 8192  # a real terminal window shot is far bigger; tiny = blank capture


def fail(msg: str, code: int) -> "None":
    print(f"shot.py: [FAIL] {msg}", file=sys.stderr)
    sys.exit(code)


def osascript(source: str) -> str:
    r = subprocess.run(["osascript", "-e", source], capture_output=True, text=True)
    if r.returncode != 0:
        fail(f"osascript failed: {(r.stderr or r.stdout or '').strip()}", 3)
    return (r.stdout or "").strip()


def apple_str(s: str) -> str:
    """Escape a Python string as an AppleScript string literal."""
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


SESSION_FILE = Path(os.environ.get("TMPDIR", "/tmp")) / "shot.py.session-window"


def session_window() -> "str | None":
    """Return the saved session window id if that window still exists."""
    try:
        wid = SESSION_FILE.read_text().strip()
    except OSError:
        return None
    if not wid.isdigit():
        return None
    r = subprocess.run(
        ["osascript", "-e", f'tell application "Terminal" to exists window id {wid}'],
        capture_output=True,
        text=True,
    )
    return wid if (r.stdout or "").strip().lower() == "true" else None


def save_session_window(wid: str) -> None:
    SESSION_FILE.write_text(wid)


def clear_session_window() -> None:
    try:
        SESSION_FILE.unlink()
    except OSError:
        pass


def window_title(wid: str) -> str:
    r = subprocess.run(
        ["osascript", "-e", f'tell application "Terminal" to get name of window id {wid}'],
        capture_output=True,
        text=True,
    )
    out = (r.stdout or "").strip()
    if r.returncode != 0 or not out:
        return "(title unavailable — window may already be closed)"
    return out


def main() -> None:
    p = argparse.ArgumentParser(add_help=True, description="Capture a macOS window as PNG.")
    p.add_argument(
        "--do-script",
        dest="do_script",
        help="command to run in a new Terminal window; the window id is taken from the do-script return value (reliable)",
    )
    p.add_argument(
        "--window-id",
        dest="window_id",
        help="CGWindowNumber of a window you already know. Do NOT take it from 'get id of front window': "
        "Terminal often leaves the new window behind the caller's own, and you capture the wrong one (hit 2026-12-07)",
    )
    p.add_argument(
        "--no-capture",
        dest="no_capture",
        action="store_true",
        help="with --do-script: launch the command chain but do NOT capture the Terminal window — "
        "for driving UI chains (Zen region recipe) where the chain's own screencapture writes the output file. "
        "Without it shot.py always captures the spawned Terminal window into <out>/<name>.png and will race "
        "an inner screencapture writing the same path (double-writer, hit 2026-12-07)",
    )
    p.add_argument(
        "--new-window",
        dest="new_window",
        action="store_true",
        help="with --do-script: force a fresh Terminal window instead of reusing the session window",
    )
    p.add_argument(
        "--close-session",
        dest="close_session",
        action="store_true",
        help="close the reused session window, clear the saved id and exit",
    )
    p.add_argument(
        "--settle",
        dest="settle",
        type=float,
        default=2.0,
        help="seconds to wait after --do-script before capturing (zsh init + command output; default 2.0); "
        "ignored without --do-script",
    )
    p.add_argument("--name", dest="name", help="image name WITHOUT extension, e.g. 05-ufw-status")
    p.add_argument("--out", dest="out", help="ABSOLUTE output directory; file becomes <out>/<name>.png")
    a = p.parse_args()

    if a.close_session:
        wid = session_window()
        if wid:
            osascript(f'tell application "Terminal" to close window id {wid}')
            print(f"shot.py: [close-session] closed session window {wid}")
        else:
            print("shot.py: [close-session] no live session window")
        clear_session_window()
        return

    if not (a.do_script or a.window_id) or not a.name or not a.out:
        fail(
            "required: --name <name-without-ext> --out <absolute-dir>, plus one of "
            "--do-script '<command>' (preferred) or --window-id <id>. "
            "Never use 'get id of front window' for --window-id: it often points at the caller's own shell window, "
            "not the one do script created — verify the logged window title after every capture.",
            2,
        )

    if a.do_script and a.window_id:
        fail("--do-script and --window-id are mutually exclusive; pass exactly one target.", 2)
    if a.no_capture and not a.do_script:
        fail("--no-capture is only meaningful together with --do-script.", 2)

    if a.do_script:
        wid = None if a.new_window else session_window()
        if wid:
            osascript(f'tell application "Terminal" to do script {apple_str(a.do_script)} in window id {wid}')
        else:
            returned = osascript(f'tell application "Terminal" to do script {apple_str(a.do_script)}')
            m = re.search(r"window id (\d+)", returned)
            if not m:
                fail(
                    f"could not find a window id in the do-script return: {returned!r}. "
                    "Run the command yourself in Terminal, then pass an explicit --window-id.",
                    3,
                )
            wid = m.group(1)
            save_session_window(wid)
        # Terminal needs a moment to spawn the shell and echo the command; capture
        # too early and the window is blank (hit 2026-12-07). --settle controls it.
        time.sleep(max(0.0, a.settle))
        if a.no_capture:
            print(f"shot.py: [no-capture] chain launched in window {wid}; shot.py did not capture — "
                  "the chain's own screencapture owns the output file.")
            return
    else:
        wid = (a.window_id or "").strip()
        if not wid.isdigit() or int(wid) <= 0:
            fail(
                f"--window-id must be a positive integer, got {a.window_id!r}. "
                "Better: rerun with --do-script '<command>' and let shot.py resolve the window id itself.",
                2,
            )

    title = window_title(wid)
    print(f"shot.py: [target] window id {wid} title: {title!r}")

    name = a.name.strip()
    if not name:
        fail("--name is empty. Example: --name 05-ufw-status", 2)
    if "/" in name or "\\" in name:
        fail(
            f"--name must be a bare file name without path separators, got {name!r}. "
            "Put the directory part into --out instead.",
            2,
        )
    if "." in name:
        fail(
            f"--name must be given WITHOUT extension, got {name!r} — the script appends .png itself. "
            f"Retry with --name {name.split('.')[0]}",
            2,
        )

    out_dir = Path(a.out).expanduser()
    if not out_dir.is_absolute():
        fail(
            f"--out must be an ABSOLUTE path, got {a.out!r}. "
            "Example: --out /Users/you/repo/docs/figures/pr5",
            2,
        )
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / f"{name}.png"

    sc = shutil.which("screencapture")
    if not sc:
        fail("screencapture not found — this helper must run on a macOS host, not inside the VM.", 3)

    r = subprocess.run([sc, "-o", f"-l{wid}", str(target)], capture_output=True, text=True)
    if r.returncode != 0:
        err = (r.stderr or r.stdout or "").strip()
        print(f"shot.py: screencapture said: {err or '(no output)'}", file=sys.stderr)
        fail(
            f"window {wid} could not be captured — it is probably closed or the id is stale. "
            "Rerun with --do-script '<command>' so shot.py opens a fresh window and resolves its id itself.",
            3,
        )

    if not target.exists() or target.stat().st_size < MIN_BYTES:
        size = target.stat().st_size if target.exists() else 0
        if size:
            target.unlink()
        fail(
            f"capture produced a blank/tiny image ({size} bytes) — Screen Recording permission is "
            "likely missing for the terminal app running the agent. Fix: System Settings → Privacy & "
            "Security → Screen Recording → enable that app → fully quit & reopen it, then retry.",
            3,
        )

    dims = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(target)],
        capture_output=True,
        text=True,
    )
    w = h = "?"
    for line in dims.stdout.splitlines():
        if "pixelWidth" in line:
            w = line.split()[-1]
        elif "pixelHeight" in line:
            h = line.split()[-1]
    print(f"shot.py: [OK] wrote {target} ({w}x{h} px, {target.stat().st_size} bytes)")
    print("shot.py: verify the image content (read it) before filing it as a report figure.")


if __name__ == "__main__":
    main()
