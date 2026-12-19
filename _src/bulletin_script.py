#!/usr/bin/env python3
"""Print the day's bulletin script (for the anchor voiceover) from published items."""
import datetime, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_src"))
import data as D  # noqa: E402
from build import load_posts, parse_dt, ar_date  # noqa: E402

def main():
    day = sys.argv[1] if len(sys.argv) > 1 else None
    tz = datetime.timezone(datetime.timedelta(hours=2))
    today = datetime.datetime.fromisoformat(day).date() if day else datetime.datetime.now(tz).date()
    posts = [p for p in load_posts() if parse_dt(p["date"]).astimezone(tz).date() == today]
    print(f"بوليتين صدى الجمهورية — {ar_date(datetime.datetime(today.year, today.month, today.day, tzinfo=tz))}")
    print(f"عدد المواد: {len(posts)}\n")
    for i, p in enumerate(posts, 1):
        g = D.GOV_BY_NAME.get(p.get("governorate"), ("مصر", "", ""))[0]
        src = p.get("source") or {}
        print(f"{i}) [{p.get('section','أخبار')} — {g}]")
        print(f"العنوان: {p['title']}")
        if p.get("dek"): print(f"الملخص: {p['dek']}")
        if src.get("name"): print(f"المصدر: {src.get('name')}")
        print()
    if not posts:
        print("لا توجد مواد منشورة في هذا اليوم.")

if __name__ == "__main__":
    main()
