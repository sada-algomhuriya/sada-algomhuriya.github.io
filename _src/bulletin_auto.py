#!/usr/bin/env python3
"""One call per news batch: build the day's bulletin script and publish the audio.

  python3 _src/bulletin_auto.py                      # write the script for the newest batch
  python3 _src/bulletin_auto.py --audio /path.mp3    # publish that MP3 as this slot's bulletin
  python3 _src/bulletin_auto.py --top 5 --no-push

Picks the top N stories of the current batch (today's published items, newest first),
writes the anchor script to /tmp/bulletin-<date>-<slot>.txt, prints it, and when an
audio file is given registers it under a time-stamped path and pushes the site.
"""
import argparse
import datetime
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_src"))
import data as D  # noqa: E402
from build import load_posts, parse_dt, ar_date, slot_of  # noqa: E402

SLOT_AR = {"morning": "بوليتين الصبح", "noon": "بوليتين الظهر", "evening": "بوليتين المساء"}


def script_text(posts, now):
    lines = [f"{SLOT_AR[slot_of(now)]} — صدى الجمهورية — {ar_date(now)}", ""]
    lines.append("أهلاً بيكم في بوليتين صدى الجمهورية، معاكم أخبار النهاردة "
                 f"{ar_date(now).split('،')[-1] if '،' in ar_date(now) else ar_date(now)}.")
    lines.append("")
    for i, p in enumerate(posts, 1):
        g = D.GOV_BY_NAME.get(p.get("governorate"), ("مصر", "", ""))[0]
        lines.append(f"[{i} — {p.get('section', 'أخبار')} / {g}]")
        lines.append(f"العنوان: {p['title']}")
        if p.get("dek"):
            lines.append(f"الملخص: {p['dek']}")
        src = (p.get("sources") or [{}])[0]
        if src.get("title"):
            lines.append(f"المصدر: {src.get('title')} — {src.get('url', '')}")
        lines.append("")
    lines.append("ده كان بوليتين صدى الجمهورية، وتقدر تتابع كل الأخبار على الموقع. نشوفكم في بوليتين تاني.")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--audio", default=None)
    ap.add_argument("--date", default=None)
    ap.add_argument("--no-push", action="store_true")
    a = ap.parse_args()

    tz = datetime.timezone(datetime.timedelta(hours=2))
    now = datetime.datetime.now(tz)
    day = datetime.datetime.fromisoformat(a.date).date() if a.date else now.date()
    posts = [p for p in load_posts() if parse_dt(p["date"]).astimezone(tz).date() == day]
    posts = posts[: a.top]
    if not posts:
        print("no items published for", day)
        return
    text = script_text(posts, now)
    out = Path(f"/tmp/bulletin-{day.isoformat()}-{slot_of(now)}.txt")
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"\n--- script saved: {out} ({len(text.split())} words, ~{round(len(text.split())/145, 1)} min read)")

    if not a.audio:
        print("\nwaiting for the recorded MP3; publish it with: "
              f"python3 _src/bulletin_auto.py --audio /path.mp3")
        return
    cmd = [sys.executable, str(ROOT / "_src" / "bulletin.py"), "--file", a.audio, "--date", day.isoformat()]
    if a.no_push:
        cmd.append("--no-push")
    subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
