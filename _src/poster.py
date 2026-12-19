#!/usr/bin/env python3
"""Generate a Facebook-ready poster (1080x1080) and its post text for a news item.

  python3 _src/poster.py --top                      # today's top story
  python3 _src/poster.py --slug <slug>              # any item
  python3 _src/poster.py --top --figures "..." --headline "..."

Writes assets/social/<slug>.jpg and assets/social/<slug>.txt (the post text).
Style: navy-to-blue gradient, gold rule with diamond ends and the brand at the top,
gold section chip, big white headline, gold underline, one figures line, gold footer bar.
No third-party imagery is used: the poster is drawn from scratch, brand mark only.
"""
import argparse
import datetime
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_src"))
import data as D  # noqa: E402
from build import load_posts, parse_dt, ar_date  # noqa: E402

W = H = 1080
GOLD = (211, 175, 55)
GOLD_D = (168, 136, 32)
WHITE = (255, 255, 255)
NAVY_TOP = (8, 23, 54)
NAVY_BOT = (13, 53, 115)
FONT_PATH = ROOT / "_src" / "fonts" / "Cairo-VF.ttf"
OUT_DIR = ROOT / "assets" / "social"



# deep, premium backgrounds — one per governorate, one per section, gold/white furniture on top
PALETTES = [
    ((8, 23, 54), (13, 53, 115)),     # navy
    ((6, 38, 28), (12, 74, 48)),      # deep green
    ((42, 10, 20), (92, 20, 32)),     # burgundy
    ((5, 36, 44), (10, 72, 84)),      # teal
    ((30, 10, 44), (62, 22, 86)),     # plum
    ((14, 16, 52), (34, 40, 104)),    # indigo
    ((36, 30, 8), (78, 64, 18)),      # bronze
    ((18, 24, 34), (40, 54, 74)),     # slate
    ((46, 8, 14), (96, 18, 28)),      # maroon
    ((10, 32, 22), (20, 66, 42)),     # forest
    ((6, 14, 32), (14, 36, 74)),      # midnight
    ((28, 8, 28), (58, 18, 58)),      # aubergine
    ((6, 30, 40), (12, 60, 78)),      # petrol
]

SECTION_PALETTE = {
    "الأخبار المحلية": 1, "أخبار المحافظات": 0, "أخبار الحوادث": 8,
    "أخبار الوفيات": 7, "أخبار الوزارات": 7, "الأخبار الدولية والعالمية": 5,
    "التقارير الإخبارية": 3, "التقارير الصحفية": 3, "المقالات الصحفية": 6,
    "الحوارات الصحفية": 12, "التحقيقات الصحفية": 2, "أخبار المشاهير والفن": 4,
    "أخبار الرياضة": 1, "الطقس": 0, "المواهب": 4,
}


def colors_for(post, section):
    gov = post.get("governorate") or ""
    names = [g[0] for g in D.GOVERNORATES]
    if gov and gov != "مصر" and gov in names:
        return PALETTES[names.index(gov) % len(PALETTES)]
    return PALETTES[SECTION_PALETTE.get(section, 0) % len(PALETTES)]


def chip_for(post, section):
    title = post.get("title", "")
    if any(k in title for k in ("طقس", "الأرصاد", "الحرارة")):
        return "الطقس"
    gov = post.get("governorate") or ""
    if gov and gov != "مصر" and section in ("الأخبار المحلية", "أخبار المحافظات"):
        return gov
    return section

def font(size, weight="Bold"):
    f = ImageFont.truetype(str(FONT_PATH), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def rtl(d, xy, text, f, fill, anchor="ma", shadow=False):
    if shadow:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        sd.text((xy[0], xy[1] + 7), text, font=f, fill=(0, 0, 0, 150),
                anchor=anchor, direction="rtl", language="ar")
        sh = sh.filter(ImageFilter.GaussianBlur(7))
        d._image.paste(sh, (0, 0), sh)
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar")


def wrap(d, text, f, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def background(colors=(NAVY_TOP, NAVY_BOT)):
    top_c, bot_c = colors
    img = Image.new("RGB", (W, H), top_c)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(top_c[i] + (bot_c[i] - top_c[i]) * k) for i in range(3)))
    sheen = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sheen)
    sd.polygon([(W * 0.55, 0), (W, 0), (W, H * 0.42)], fill=60)
    sd.polygon([(0, H * 0.62), (W * 0.42, H), (0, H)], fill=42)
    sd.ellipse([W * 0.16, H * 0.12, W * 0.84, H * 0.72], fill=26)
    sheen = sheen.filter(ImageFilter.GaussianBlur(90))
    img.paste(Image.new("RGB", (W, H), (120, 150, 200)), (0, 0), sheen)
    return img


def diamond(d, cx, cy, r=9, fill=GOLD):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], fill=fill)


def draw_poster(post, when, section, headline, figures, out, chip=None):
    img = background(colors_for(post, section))
    d = ImageDraw.Draw(img)
    d._image = img

    # brand rule with diamond ends
    f_brand = font(50)
    bw = d.textlength("صدى الجمهورية", font=f_brand)
    cy = 96
    d.line([(150, cy), (540 - bw / 2 - 26, cy)], fill=GOLD, width=3)
    d.line([(540 + bw / 2 + 26, cy), (930, cy)], fill=GOLD, width=3)
    diamond(d, 144, cy)
    diamond(d, 936, cy)
    rtl(d, (540, cy), "صدى الجمهورية", f_brand, GOLD, anchor="mm")

    # section / governorate chip
    chip = chip or chip_for(post, section)
    size = 38
    f_chip = font(size)
    while size > 22 and d.textlength(chip, font=f_chip, direction="rtl", language="ar") > 660:
        size -= 2
        f_chip = font(size)
    cw = d.textlength(chip, font=f_chip, direction="rtl", language="ar") + 92
    top = 172
    d.rounded_rectangle([540 - cw / 2, top, 540 + cw / 2, top + 76], radius=38, fill=GOLD)
    rtl(d, (540, top + 38), chip, f_chip, (14, 20, 36), anchor="mm")

    # headline
    size = 104
    lines = None
    while size > 54:
        f_h = font(size)
        lines = wrap(d, headline, f_h, W - 130)
        if len(lines) <= 3 and all(d.textlength(l, font=f_h) <= W - 120 for l in lines):
            break
        size -= 4
    f_h = font(size)
    lh = int(size * 1.22)
    block_h = lh * len(lines)
    y0 = int(258 + (430 - block_h) / 2)
    for i, ln in enumerate(lines):
        rtl(d, (540, y0 + i * lh), ln, f_h, WHITE, anchor="ma", shadow=True)

    # gold underline
    uy = y0 + block_h + 58
    d.rounded_rectangle([540 - 108, uy, 540 + 108, uy + 13], radius=6, fill=GOLD)

    # figures line — one line, shrunk to fit
    if figures:
        fsize = 46
        f_f = font(fsize)
        while fsize > 26 and d.textlength(figures, font=f_f) > W - 120:
            fsize -= 2
            f_f = font(fsize)
        rtl(d, (540, uy + 96), figures, f_f, WHITE, anchor="ma")

    # footer bar
    d.rectangle([0, H - 92, W, H], fill=GOLD)
    rtl(d, (540, H - 46), f"صدى الجمهورية - {ar_date(when)}", font(34), (14, 20, 36), anchor="mm")

    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, quality=90, optimize=True)
    return out


def post_text(post, section, figures, when):
    body = post.get("body", "")
    if isinstance(body, list):
        body = "\n".join(body)
    paras = [p.strip() for p in body.replace("\r", "").split("\n") if p.strip() and not p.strip().startswith("##")]
    paras = [p for p in paras if len(p.split()) > 6][:3]
    gov = D.GOV_BY_NAME.get(post.get("governorate"), ("مصر", "", ""))[0]
    lines = [post["title"].strip(), ""]
    for p in paras:
        lines.append(p)
        lines.append("")
    if figures:
        lines.append(figures)
        lines.append("")
    lines.append(f"#صدى_الجمهورية | {gov} | {section}")
    src = (post.get("sources") or [{}])[0]
    if src.get("url"):
        lines.append(f"المصدر: {src.get('title', '')} {src.get('url')}")
    return "\n".join(lines).strip() + "\n"


def auto_figures(post):
    body = post.get("body", "")
    if isinstance(body, list):
        body = " ".join(body)
    sents = [s.strip() for s in body.replace("\n", " ").split(".") if s.strip()]
    for s in sents:
        if any(ch.isdigit() for ch in s) and len(s.split()) <= 16:
            return s.strip()
    for s in sents:
        if any(ch.isdigit() for ch in s):
            return " ".join(s.split()[:14])
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", default=None)
    ap.add_argument("--top", action="store_true")
    ap.add_argument("--date", default=None)
    ap.add_argument("--headline", default=None)
    ap.add_argument("--figures", default=None)
    ap.add_argument("--section", default=None)
    a = ap.parse_args()

    tz = datetime.timezone(datetime.timedelta(hours=2))
    posts = load_posts()
    if a.date:
        day = datetime.datetime.fromisoformat(a.date).date()
        posts = [p for p in posts if parse_dt(p["date"]).astimezone(tz).date() == day]
    if a.slug:
        posts = [p for p in posts if p["slug"] == a.slug]
    if not posts:
        sys.exit("no matching post")
    p = posts[0]
    when = parse_dt(p["date"]).astimezone(tz)
    section = a.section or p.get("section") or "أخبار"
    headline = a.headline or p["title"]
    figures = a.figures if a.figures is not None else auto_figures(p)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    jpg = draw_poster(p, when, section, headline, figures, OUT_DIR / f"{p['slug']}.jpg")
    txt = OUT_DIR / f"{p['slug']}.txt"
    txt.write_text(post_text(p, section, figures, when), encoding="utf-8")
    print(f"poster: {jpg}")
    print(f"text:   {txt}")
    print("\n" + txt.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
