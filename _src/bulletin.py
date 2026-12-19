#!/usr/bin/env python3
"""Register a daily audio bulletin and publish it to the site.

Usage:
  python3 _src/bulletin.py --file /path/to/bulletin.mp3 [--date 2026-12-19] [--label "..."] [--duration "3:20"]

Copies the MP3 into assets/bulletin/<date>.mp3, records it in
_src/content/bulletins.json, rebuilds the site and pushes.
The studio page (/studio/) then plays that day's bulletin.
"""
import argparse
import datetime
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_src"))

import publish as P  # noqa: E402
import data as D  # noqa: E402

CONTENT = ROOT / "_src" / "content" / "bulletins.json"
DEST = ROOT / "assets" / "bulletin"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="path to the MP3 in the workspace box")
    ap.add_argument("--date", default=None, help="YYYY-MM-DD, default: today in Cairo")
    ap.add_argument("--slot", default="auto", choices=["auto", "morning", "noon", "evening"],
                    help="which bulletin of the day; auto picks from the clock")
    ap.add_argument("--label", default=None, help="Arabic label, default: Arabic date")
    ap.add_argument("--duration", default=None, help="display duration, e.g. 3:20")
    ap.add_argument("--no-push", action="store_true")
    ap.add_argument("--no-video", action="store_true", help="skip the square MP4 render")
    a = ap.parse_args()

    src = Path(a.file)
    if not src.exists():
        sys.exit(f"file not found: {src}")
    if src.suffix.lower() not in (".mp3", ".m4a", ".ogg", ".wav"):
        sys.exit("unsupported audio type: " + src.suffix)

    tz = datetime.timezone(datetime.timedelta(hours=2))
    now = datetime.datetime.now(tz)
    day = a.date or now.date().isoformat()
    slot = a.slot
    if slot == "auto":
        h = now.hour
        slot = "morning" if h < 11 else ("noon" if h < 16 else "evening")
    DEST.mkdir(parents=True, exist_ok=True)
    name = f"{day}-{now.strftime('%H%M')}{src.suffix.lower()}"
    shutil.copyfile(src, DEST / name)

    bds = []
    if CONTENT.exists():
        try:
            bds = json.loads(CONTENT.read_text(encoding="utf-8"))
        except Exception:
            bds = []
    bds = [b for b in bds if not (b.get("date") == day and (b.get("slot") or "") == slot)]
    dur = a.duration or ""
    if not dur:
        try:
            out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                  "-of", "default=nw=1:nk=1", str(src)],
                                 capture_output=True, text=True)
            secs = int(float(out.stdout.strip()))
            dur = f"{secs // 60}:{secs % 60:02d}"
        except Exception:
            dur = ""
    video = ""
    if not a.no_video:
        try:
            vid_name = name.rsplit(".", 1)[0] + ".mp4"
            subprocess.run([sys.executable, str(ROOT / "_src" / "bulletin_video.py"),
                            "--audio", str(DEST / name), "--date", day,
                            "--out", str(DEST / vid_name)], check=True)
            video = vid_name
        except Exception as e:
            print("video render failed:", e)
    bds.append({"date": day, "slot": slot, "file": name, "video": video,
                "at": now.isoformat(timespec="seconds"),
                "label": a.label or "", "duration": dur})
    bds.sort(key=lambda b: b.get("at") or b.get("date"), reverse=True)
    CONTENT.write_text(json.dumps(bds, ensure_ascii=False, indent=1), encoding="utf-8")

    subprocess.run([sys.executable, str(ROOT / "_src" / "build.py")], check=True)
    print(f"bulletin registered: {name} ({len(bds)} in archive)")
    if a.no_push:
        print("not pushed (--no-push)")
        return
    P.push(f"بوليتين {day} {slot}")


if __name__ == "__main__":
    main()
