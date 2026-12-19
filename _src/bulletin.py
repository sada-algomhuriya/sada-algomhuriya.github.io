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
    ap.add_argument("--label", default=None, help="Arabic label, default: Arabic date")
    ap.add_argument("--duration", default=None, help="display duration, e.g. 3:20")
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()

    src = Path(a.file)
    if not src.exists():
        sys.exit(f"file not found: {src}")
    if src.suffix.lower() not in (".mp3", ".m4a", ".ogg", ".wav"):
        sys.exit("unsupported audio type: " + src.suffix)

    tz = datetime.timezone(datetime.timedelta(hours=2))
    day = a.date or datetime.datetime.now(tz).date().isoformat()
    DEST.mkdir(parents=True, exist_ok=True)
    name = day + src.suffix.lower()
    shutil.copyfile(src, DEST / name)

    bds = []
    if CONTENT.exists():
        try:
            bds = json.loads(CONTENT.read_text(encoding="utf-8"))
        except Exception:
            bds = []
    bds = [b for b in bds if b.get("date") != day]
    bds.append({"date": day, "file": name, "label": a.label or day,
                "duration": a.duration or ""})
    bds.sort(key=lambda b: b["date"], reverse=True)
    CONTENT.write_text(json.dumps(bds, ensure_ascii=False, indent=1), encoding="utf-8")

    subprocess.run([sys.executable, str(ROOT / "_src" / "build.py")], check=True)
    print(f"bulletin registered: {name} ({len(bds)} in archive)")
    if a.no_push:
        print("not pushed (--no-push)")
        return
    P.push(f"بوليتين {day}")


if __name__ == "__main__":
    main()
