#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Publish one news item to صدى الجمهورية.

Example:
  python3 _src/publish.py \
    --title "الأرصاد: طقس بارد ليلًا وشبورة صباح السبت" \
    --body-file /tmp/body.txt \
    --section "أخبار المحافظات" \
    --gov "القاهرة" \
    --source "صدى البلد|https://www.elbalad.news/7222494"
"""
import argparse, json, os, re, subprocess, sys, datetime, shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import data as D
import covers
from PIL import Image

CONTENT = HERE / "content" / "posts.json"
SECTIONS_FILE = HERE / "content" / "sections.json"
COVERS = ROOT / "assets" / "covers"
TOKEN_FILE = Path("/downloads/sada/.gh_token")
REPO = "sada-algomhuriya/sada-algomhuriya.github.io"
TZ = datetime.timezone(datetime.timedelta(hours=2))
MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

def to_ar_digits(t):
    return re.sub(r"[0-9]", lambda m: "٠١٢٣٤٥٦٧٨٩"[int(m.group())], t)

def ar_date(dt):
    return f"{dt.day} {MONTHS[dt.month-1]} {dt.year}".translate(AR)

def load_posts():
    if CONTENT.exists():
        return json.loads(CONTENT.read_text(encoding="utf-8"))
    return []

def save_posts(posts):
    posts.sort(key=lambda p: p["date"], reverse=True)
    CONTENT.parent.mkdir(parents=True, exist_ok=True)
    CONTENT.write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")

def ensure_section(name):
    """Add a new section to sections.json if it does not exist yet."""
    try:
        raw = json.loads(SECTIONS_FILE.read_text(encoding="utf-8"))
    except Exception:
        raw = [{"name": n, "slug": s} for n, s in D.SECTIONS]
    names = {x["name"] for x in raw}
    if name not in names:
        slug = D.slugify(name) or f"section-{len(raw)+1}"
        base, i = slug, 2
        slugs = {x["slug"] for x in raw}
        while slug in slugs:
            slug = f"{base}-{i}"; i += 1
        raw.append({"name": name, "slug": slug})
        SECTIONS_FILE.write_text(json.dumps(raw, ensure_ascii=False, indent=1), encoding="utf-8")
        return slug
    return next(x["slug"] for x in raw if x["name"] == name)

def unique_slug(title, date):
    base = f"{date:%Y%m%d}-{D.slugify(title) or 'khabar'}"
    posts = load_posts()
    slugs = {p["slug"] for p in posts}
    slug, i = base, 2
    while slug in slugs:
        slug = f"{base}-{i}"; i += 1
    return slug

def git(*args, check=True):
    return subprocess.run(["git", "-C", str(ROOT)] + list(args), check=check,
                          capture_output=True, text=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--title", default="")
    ap.add_argument("--body-file")
    ap.add_argument("--body")
    ap.add_argument("--dek", default="")
    ap.add_argument("--section", default="أخبار المحافظات")
    ap.add_argument("--gov", default="مصر")
    ap.add_argument("--kind", default="news", choices=["news", "article"], help="خبر أو مقال")
    ap.add_argument("--source", action="append", default=[], help="العنوان|https://...")
    ap.add_argument("--date", default="", help="ISO datetime, default now (Cairo)")
    ap.add_argument("--slug", default="")
    ap.add_argument("--image-rights", action="store_true", help="confirm the image is ours or license-free and carries no other outlet watermark")
    ap.add_argument("--image", default="", help="صورة جاهزة (مسار) بدل صورة الغلاف المولدة")
    ap.add_argument("--gallery", action="append", default=[], help="صور إضافية تُعرض داخل الخبر (تتكرر)")
    ap.add_argument("--no-push", action="store_true", help="بناء محلي فقط بدون نشر")
    ap.add_argument("--rebuild", action="store_true", help="أعد بناء الموقع فقط")
    ap.add_argument("--keep-digits", action="store_true", help="لا تحول الأرقام إلى أرقام عربية")
    a = ap.parse_args()

    if a.rebuild:
        import build
        build.main()
        if not a.no_push:
            push("إعادة بناء الموقع")
        return

    if not a.title.strip():
        sys.exit("خطأ: --title مطلوب")
    body_raw = Path(a.body_file).read_text(encoding="utf-8") if a.body_file else (a.body or "")
    paras = [x.rstrip() for x in body_raw.replace("\r\n", "\n").split("\n") if x.strip()]
    if not paras:
        sys.exit("خطأ: لا يوجد نص للخبر (--body-file أو --body)")

    section = D.norm_section(a.section)
    govs = [D.norm_gov(x) for x in re.split(r"[,،/]", a.gov) if x.strip()] or ["مصر"]
    gov = govs[0]
    section_slug = ensure_section(section)

    if a.date:
        dt = datetime.datetime.fromisoformat(a.date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=TZ)
    else:
        dt = datetime.datetime.now(TZ)

    slug = a.slug.strip() or unique_slug(a.title, dt)
    if getattr(a, "image", None) and not a.image_rights:
        sys.exit("refused: --image needs --image-rights. No watermarked or third-party branded image may be published.")
    if a.dek.strip():
        dek = a.dek.strip()
    else:
        first = re.sub(r"\s+", " ", paras[0]).strip()
        m = re.split(r"(?<=[.؟!])\s", first)
        dek = m[0] if len(m[0]) >= 70 else first
        if len(dek) > 175:
            dek = dek[:175].rsplit(" ", 1)[0].rstrip("،, ") + "…"

    sources = []
    for s in a.source:
        if "|" in s:
            t, u = s.split("|", 1)
            sources.append({"title": t.strip(), "url": u.strip()})
        else:
            sources.append({"title": s.strip(), "url": s.strip()})

    COVERS.mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "og").mkdir(parents=True, exist_ok=True)
    title_ar = a.title.strip()
    if not a.keep_digits:
        title_ar = to_ar_digits(title_ar)
    if a.image:
        img_rel = f"/assets/covers/{slug}.jpg"
        og_rel = f"/assets/og/{slug}.jpg"
        if a.image_fit == "frame":
            # بوستر مصمّم: يتعرض كامل داخل إطار عريض
            covers.frame_poster(ROOT / img_rel.lstrip("/"), a.image, 1200, 675)
            covers.frame_poster(ROOT / og_rel.lstrip("/"), a.image, 1200, 630)
        else:
            # صورة فوتوغرافية: قص حقيقي ١٦:٩ متمركز على الموضوع
            covers.photo_crop(ROOT / img_rel.lstrip("/"), a.image, 1200, 675)
            covers.photo_crop(ROOT / og_rel.lstrip("/"), a.image, 1200, 630)
    else:
        img_rel = f"/assets/covers/{slug}.jpg"
        covers.make_cover(ROOT / img_rel.lstrip("/"), title_ar, gov if gov != "مصر" else "",
                          section, ar_date(dt), with_title=False)
        og_rel = f"/assets/og/{slug}.jpg"
        covers.make_cover(ROOT / og_rel.lstrip("/"), title_ar, gov if gov != "مصر" else "",
                          section, ar_date(dt), w=1200, h=630, with_title=True)

    gal_rel = []
    for gi, gp in enumerate(a.gallery, start=2):
        rel = f"/assets/covers/{slug}-{gi}.jpg"
        if a.image_fit == "frame":
            covers.frame_poster(ROOT / rel.lstrip("/"), gp, 1200, 675)
        else:
            _im = Image.open(gp)
            _w, _h = _im.size
            _im.close()
            if _h > _w:
                # بورتريه: يفضل طولي بنسبة ٤:٥ بدل ما يتقصّ لعريض
                covers.photo_crop(ROOT / rel.lstrip("/"), gp, 900, 1125, focus=0.18)
            else:
                covers.photo_crop(ROOT / rel.lstrip("/"), gp, 1200, 675)
        gal_rel.append(rel)
    post = {
        "id": slug, "slug": slug, "title": title_ar, "dek": dek,
        "gallery": gal_rel, "kind": a.kind,
        "body": paras, "section": section, "section_slug": section_slug,
        "governorate": gov, "governorates": govs, "date": dt.isoformat(),
        "sources": sources, "image": img_rel, "og_image": og_rel, "author": D.SITE_NAME,
    }
    posts = load_posts()
    posts = [p for p in posts if p["slug"] != slug] + [post]
    save_posts(posts)

    import build
    build.main()

    url = f"{D.BASE_URL}/news/{slug}/"
    print(f"\n✅ تم البناء: {len(posts)} خبر")
    print(f"الرابط: {url}")
    if not a.no_push:
        push(f"نشر: {a.title[:70]}")
        print("تم النشر على GitHub Pages (قد يستغرق ظهور الرابط دقيقة).")
    else:
        print("(بناء محلي فقط — لم يتم النشر)")

def push(msg):
    tok = TOKEN_FILE.read_text().strip()
    git("add", "-A")
    git("-c", "user.name=صدى الجمهورية", "-c", f"user.email={D.EDITOR_EMAIL}",
        "commit", "-m", msg, check=False)
    r = subprocess.run(["git", "-C", str(ROOT), "push",
                        f"https://x-access-token:{tok}@github.com/{REPO}.git", "main"],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("PUSH ERROR:", r.stderr[-600:])
        sys.exit(1)
    print("push ok")

if __name__ == "__main__":
    main()
