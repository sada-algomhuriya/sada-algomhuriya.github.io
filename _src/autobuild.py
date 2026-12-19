#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rebuild the site (used by GitHub Actions after the admin panel publishes)."""
import json, sys, datetime
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import covers, data as D
import build

MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

def main():
    f = HERE / "content" / "posts.json"
    posts = json.loads(f.read_text(encoding="utf-8")) if f.exists() else []
    for p in posts:
        dt = datetime.datetime.fromisoformat(p["date"])
        ds = f"{dt.day} {MONTHS[dt.month-1]} {dt.year}".translate(AR)
        gov = p.get("governorate") or ""
        g = gov if gov != "مصر" else ""
        img = p.get("image") or f"/assets/covers/{p['slug']}.jpg"
        p["image"] = img
        og = p.get("og_image") or f"/assets/og/{p['slug']}.jpg"
        p["og_image"] = og
        src = p.get("source_image") or ""
        src_abs = ROOT / src.lstrip("/") if src else None
        if src_abs is not None and src_abs.exists():
            # صورة/بوستر المُحرِّر: تُعرض كاملة داخل إطار عريض بدل قصّها
            (ROOT / "assets" / "covers").mkdir(parents=True, exist_ok=True)
            (ROOT / "assets" / "og").mkdir(parents=True, exist_ok=True)
            covers.frame_poster(ROOT / img.lstrip("/"), src_abs, 1200, 675)
            covers.frame_poster(ROOT / og.lstrip("/"), src_abs, 1200, 630)
        else:
            if not (ROOT / img.lstrip("/")).exists():
                (ROOT / "assets" / "covers").mkdir(parents=True, exist_ok=True)
                covers.make_cover(ROOT / img.lstrip("/"), p["title"], g, p.get("section", ""), ds)
            if not (ROOT / og.lstrip("/")).exists():
                (ROOT / "assets" / "og").mkdir(parents=True, exist_ok=True)
                covers.make_cover(ROOT / og.lstrip("/"), p["title"], g, p.get("section", ""), ds, w=1200, h=630, with_title=True)
    f.write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    build.main()

if __name__ == "__main__":
    main()
