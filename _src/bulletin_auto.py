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

SLOT_AR = {"morning": "بوليتين الصبح", "noon": "بوليتين الظهر",
           "evening": "بوليتين المساء", "night": "بوليتين الليل"}


def script_text(posts, now, max_words=155):
    """Spoken script (Egyptian anchor prose) plus a reference sheet for checking."""
    day_ar = ar_date(now)
    spoken = [f"أهلاً بيكم في بوليتين صدى الجمهورية، معاكم أخبار النهاردة {day_ar}."]
    used = []
    for p in posts:
        gov = D.GOV_BY_NAME.get(p.get("governorate"), ("مصر", "", ""))[0]
        dek = (p.get("dek") or p.get("title", "")).strip().rstrip(".")
        sec = p.get("section") or ""
        multi = len(p.get("governorates") or []) > 1
        if gov not in ("مصر", "") and not multi:
            line = f"وفي {gov}، {dek}."
        else:
            line = f"{dek}."
        if sum(len(x.split()) for x in spoken) + len(line.split()) > max_words:
            break
        spoken.append(line)
        used.append(p)
    spoken.append("ده كان بوليتين صدى الجمهورية، وتقدر تتابع كل الأخبار على الموقع. نشوفكم في بوليتين تاني.")
    words = sum(len(x.split()) for x in spoken)
    read = "\n".join(spoken)
    ref = [f"{SLOT_AR[slot_of(now)]} — {day_ar}", f"كلمات: {words} — زمن القراءة المتوقع: {round(words / 145 * 60)} ثانية", "", "--- اقرأ ده ---", read, "", "--- للتحقق فقط (ما تقرأهوش) ---"]
    for i, p in enumerate(used, 1):
        src = (p.get("sources") or [{}])[0]
        ref.append(f"{i}. {p['title']} | {p.get('section','')} | {D.GOV_BY_NAME.get(p.get('governorate'), ('مصر','',''))[0]} | {src.get('title','')} {src.get('url','')}")
    return "\n".join(ref), read, words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--max-words", type=int, default=155)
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
    text, read, words = script_text(posts, now, a.max_words)
    out = Path(f"/tmp/bulletin-{day.isoformat()}-{slot_of(now)}.txt")
    out.write_text(text, encoding="utf-8")
    print(text)
    print(f"\n--- script saved: {out} ({words} spoken words, ~{round(words / 145 * 60)}s read)")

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
