#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""العدد الإلكتروني لمجلة صدى الجمهورية: صفحة ويب + PDF بمقاس A4.

  python3 _src/issue.py                       # عدد النهاردة
  python3 _src/issue.py --date 2026-12-20 --issue-no 1
"""
import argparse, datetime, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import issue_web  # noqa: E402

FONT = HERE / "fonts" / "Cairo-VF.ttf"
LOGO = ROOT / "assets" / "logo-mark.png"

W, H = 1654, 2339
M = 118
TOP, BOTTOM = 150, H - 170

BG = (10, 10, 11)
GOLD = (201, 162, 39)
GOLD2 = (232, 199, 106)
WHITE = (240, 240, 242)
MUTED = (158, 158, 166)
LINE = (52, 52, 58)

MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
          "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_mark = None


def ar_date(dt):
    return f"{DAYS[dt.weekday()]} {str(dt.day).translate(AR)} {MONTHS[dt.month - 1]} {str(dt.year).translate(AR)}"


def ar_n(n):
    return str(n).translate(AR)


def ad(t):
    return (t or "").translate(AR)


def font(size, weight="Regular"):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def mark(h):
    global _mark
    if _mark is None:
        _mark = Image.open(LOGO).convert("RGBA")
    w = int(_mark.width * h / _mark.height)
    return _mark.resize((w, h), Image.LANCZOS)


def tw(d, text, f):
    return d.textlength(text, font=f, direction="rtl", language="ar")


def wrap(d, text, f, max_w):
    words = (text or "").split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if tw(d, t, f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def rtl(d, xy, text, f, fill, anchor="ra"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar")


def para(d, x_right, y, max_w, text, f, fill, leading):
    for line in wrap(d, text, f, max_w):
        rtl(d, (x_right, y), line, f, fill)
        y += leading
    return y


def new_page():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for yy in range(H):
        t = yy / H
        d.line([(0, yy), (W, yy)], fill=(int(BG[0] + 6 * t), int(BG[1] + 6 * t), int(BG[2] + 8 * t)))
    return img


def page_frame(img, d, label, num):
    d.rectangle([M - 40, 70, W - M + 40, H - 70], outline=(38, 38, 44), width=2)
    lg = mark(64)
    img.paste(lg, (W - M - lg.width, 92), lg)
    rtl(d, (M, 112), ad(label), font(28, "SemiBold"), GOLD2, anchor="la")
    d.line([(M, 178), (W - M, 178)], fill=GOLD, width=2)
    d.line([(M, 196), (W - M, 196)], fill=(70, 58, 22), width=1)
    d.line([(M, H - 150), (W - M, H - 150)], fill=(60, 60, 66), width=1)
    rtl(d, (W - M, H - 122), "صدى الجمهورية — الخبر من مصدره", font(26), MUTED)
    rtl(d, (M, H - 122), f"صفحة {ar_n(num)}", font(26, "SemiBold"), GOLD2)


def cover(posts, when, issue_no, top):
    img = new_page()
    d = ImageDraw.Draw(img)
    d.rectangle([56, 56, W - 56, H - 56], outline=GOLD, width=4)
    d.rectangle([76, 76, W - 76, H - 76], outline=(92, 74, 26), width=1)
    lg = mark(330)
    img.paste(lg, ((W - lg.width) // 2, 210), lg)
    d = ImageDraw.Draw(img)
    rtl(d, (W // 2, 600), "صدى الجمهورية", font(112, "Bold"), GOLD2, anchor="ma")
    rtl(d, (W // 2, 760), "العدد الإلكتروني", font(52, "SemiBold"), WHITE, anchor="ma")
    d.line([(W // 2 - 240, 850), (W // 2 + 240, 850)], fill=GOLD, width=3)
    rtl(d, (W // 2, 880), ar_date(when), font(44), GOLD2, anchor="ma")
    rtl(d, (W // 2, 950), f"العدد رقم {ar_n(issue_no)}", font(38), MUTED, anchor="ma")
    y = 1090
    rtl(d, (W - M - 60, y), "في هذا العدد", font(46, "Bold"), GOLD)
    y += 96
    for i, p in enumerate(top[:3], 1):
        f = font(46, "SemiBold")
        lines = wrap(d, ad(p["title"]), f, W - 2 * M - 200)
        d.rectangle([W - M - 122, y - 6, W - M - 60, y + 56], fill=GOLD)
        rtl(d, (W - M - 91, y + 4), ar_n(i), font(40, "Bold"), (12, 12, 14), anchor="ma")
        for ln in lines[:2]:
            rtl(d, (W - M - 150, y), ln, f, WHITE)
            y += 66
        y += 26
    y = max(y + 40, 1470)
    d.line([(M, y), (W - M, y)], fill=(70, 58, 22), width=1)
    y += 46
    rtl(d, (W - M, y), "ملف العدد", font(40, "Bold"), GOLD)
    y += 74
    lead = top[0]
    if lead.get("dek"):
        y = para(d, W - M, y, W - 2 * M, ad(lead["dek"]), font(34), WHITE, 56) + 24
    y += 10
    d.rectangle([M, y, W - M, y + 150], outline=(92, 74, 26), width=2)
    rtl(d, (W // 2, y + 34), "نشرة الصبح بالصوت — كل يوم مع دفعة الأخبار", font(32, "SemiBold"), GOLD2, anchor="ma")
    rtl(d, (W // 2, y + 92), "sada-algomhuriya.github.io/studio", font(28), WHITE, anchor="ma")
    d.rectangle([76, H - 300, W - 76, H - 196], fill=GOLD)
    rtl(d, (W // 2, H - 268), "sada-algomhuriya.github.io", font(46, "Bold"), (12, 12, 14), anchor="ma")
    rtl(d, (W // 2, H - 150), "أخبار مصر والمحافظات — كل خبر بمصدره", font(30), MUTED, anchor="ma")
    return img


def contents_page(by_sec, editorial, when, issue_no, n_posts=0, n_govs=0, n_src=0):
    img = new_page()
    d = ImageDraw.Draw(img)
    page_frame(img, d, f"العدد الإلكتروني — {ar_date(when)}", 2)
    y = 250
    rtl(d, (W - M, y), "الفهرس", font(60, "Bold"), GOLD)
    y += 110
    n = 1
    for sec, items in by_sec.items():
        rtl(d, (W - M, y), ad(sec), font(34, "SemiBold"), GOLD2)
        y += 54
        for p in items:
            rtl(d, (W - M - 40, y), f"{ar_n(n)}. {ad(p['title'])}", font(30), WHITE)
            y += 46
            n += 1
        y += 18
    y += 40
    d.line([(M, y), (W - M, y)], fill=GOLD, width=2)
    y += 50
    rtl(d, (W - M, y), "افتتاحية العدد", font(54, "Bold"), GOLD)
    y += 96
    for p in editorial:
        y = para(d, W - M, y, W - 2 * M, p, font(34), WHITE, 60) + 34
    y += 30
    d.line([(M, y), (W - M, y)], fill=(70, 58, 22), width=1)
    y += 46
    rtl(d, (W - M, y), "أرقام العدد", font(40, "Bold"), GOLD)
    y += 80
    stats = [("خبرًا في العدد", n_posts), ("محافظات", n_govs), ("مصادر موثقة", n_src), ("نشرة صوتية", 1)]
    x = W - M
    box_w = (W - 2 * M) // 4
    for label, val in stats:
        cx = x - box_w // 2
        d.rectangle([x - box_w + 18, y, x - 18, y + 170], outline=(60, 60, 66), width=2)
        rtl(d, (cx, y + 34), ar_n(val), font(58, "Bold"), GOLD2, anchor="ma")
        rtl(d, (cx, y + 116), label, font(26), MUTED, anchor="ma")
        x -= box_w
    y += 230
    rtl(d, (W - M, y), "نص نشرة الصبح كاملة في صفحة الاستوديو، مع رابط الصوت والفيديو.", font(28), MUTED)
    return img


def item_height(d, p, width):
    h = 56
    h += len(wrap(d, ad(p["title"]), font(46, "Bold"), width)) * 62 + 16
    if p.get("dek"):
        h += len(wrap(d, ad(p["dek"]), font(32), width)) * 50 + 12
    for b in (p.get("body") or [])[:2]:
        h += len(wrap(d, ad(b), font(31), width)) * 50 + 14
    if p.get("sources"):
        h += 42
    return h + 70


def draw_item(d, p, x_right, y, width):
    sec = p.get("section") or ""
    gov = p.get("governorate") or ""
    label = sec if gov in ("", "مصر") else f"{sec} — {gov}"
    f = font(28, "SemiBold")
    cw = tw(d, ad(label), f) + 46
    d.rectangle([x_right - cw, y, x_right, y + 48], fill=GOLD)
    rtl(d, (x_right - 23, y + 8), ad(label), f, (12, 12, 14))
    y += 76
    ft = font(46, "Bold")
    for ln in wrap(d, ad(p["title"]), ft, width):
        rtl(d, (x_right, y), ln, ft, WHITE)
        y += 62
    y += 16
    if p.get("dek"):
        fd = font(32)
        for ln in wrap(d, ad(p["dek"]), fd, width):
            rtl(d, (x_right, y), ln, fd, GOLD2)
            y += 50
        y += 12
    fb = font(31)
    for b in (p.get("body") or [])[:2]:
        for ln in wrap(d, ad(b), fb, width):
            rtl(d, (x_right, y), ln, fb, WHITE)
            y += 50
        y += 14
    if p.get("sources"):
        s = p["sources"][0]
        rtl(d, (x_right, y), f"المصدر: {s.get('title') or s.get('url')}", font(26), MUTED)
        y += 40
    d.line([(M, y + 20), (W - M, y + 20)], fill=LINE, width=1)
    return y + 64


def section_pages(posts, when, start_num):
    pages, num = [], start_num
    by_sec = {}
    for p in posts:
        by_sec.setdefault(p.get("section") or "أخبار", []).append(p)
    cur, d, y = None, None, 0
    for sec, items in by_sec.items():
        for p in items:
            if cur is None:
                cur = new_page()
                d = ImageDraw.Draw(cur)
                page_frame(cur, d, f"العدد الإلكتروني — {ar_date(when)}", num)
                y = 250
                rtl(d, (W - M, y), ad(sec), font(52, "Bold"), GOLD)
                d.line([(W - M - 260, y + 78), (W - M, y + 78)], fill=GOLD, width=4)
                y += 140
            if y + item_height(d, p, W - 2 * M) > BOTTOM:
                pages.append(cur)
                num += 1
                cur = new_page()
                d = ImageDraw.Draw(cur)
                page_frame(cur, d, f"العدد الإلكتروني — {ar_date(when)}", num)
                y = 250
                rtl(d, (W - M, y), sec, font(44, "Bold"), GOLD)
                y += 120
            y = draw_item(d, p, W - M, y, W - 2 * M)
    if cur is not None:
        pages.append(cur)
        num += 1
    return pages, num


def studio_page(script, when, num, label):
    img = new_page()
    d = ImageDraw.Draw(img)
    page_frame(img, d, f"العدد الإلكتروني — {ar_date(when)}", num)
    y = 250
    rtl(d, (W - M, y), "استوديو صدى الجمهورية", font(56, "Bold"), GOLD)
    y += 90
    rtl(d, (W - M, y), label, font(38, "SemiBold"), GOLD2)
    y += 80
    d.line([(M, y), (W - M, y)], fill=LINE, width=1)
    y += 50
    if script:
        rtl(d, (W - M, y), "نص النشرة", font(36, "Bold"), WHITE)
        y += 70
        for line in [l for l in script.splitlines() if l.strip()]:
            y = para(d, W - M, y, W - 2 * M, ad(line.strip()), font(31), WHITE, 52) + 18
    y += 40
    d.rectangle([M, y, W - M, y + 210], outline=GOLD, width=3)
    rtl(d, (W // 2, y + 44), "اسمع النشرة وشوف الفيديو", font(38, "Bold"), GOLD2, anchor="ma")
    rtl(d, (W // 2, y + 116), "sada-algomhuriya.github.io/studio", font(34), WHITE, anchor="ma")
    y += 250
    d.line([(M, y), (W - M, y)], fill=(70, 58, 22), width=1)
    y += 44
    rtl(d, (W - M, y), "العدد القادم", font(38, "Bold"), GOLD)
    y += 70
    rtl(d, (W - M, y), "نشرة الظهر — ١:٠٠ ظهرًا بتوقيت القاهرة، مع دفعة أخبار جديدة على الموقع.", font(30), WHITE)
    y += 60
    rtl(d, (W - M, y), "الاستوديو بيضم أرشيف كل النشرات: الصبح والظهر والمساء والليل.", font(30), MUTED)
    return img


def back_page(when, num):
    img = new_page()
    d = ImageDraw.Draw(img)
    page_frame(img, d, f"العدد الإلكتروني — {ar_date(when)}", num)
    lg = mark(300)
    img.paste(lg, ((W - lg.width) // 2, 700), lg)
    d = ImageDraw.Draw(img)
    rtl(d, (W // 2, 1100), "الخبر من مصدره", font(72, "Bold"), GOLD2, anchor="ma")
    d.line([(W // 2 - 200, 1210), (W // 2 + 200, 1210)], fill=GOLD, width=3)
    rtl(d, (W // 2, 1270), "sada-algomhuriya.github.io", font(44), WHITE, anchor="ma")
    rtl(d, (W // 2, 1360), "استوديو صدى الجمهورية — نشرة بالصوت كل دفعة أخبار", font(32), MUTED, anchor="ma")
    d.rectangle([56, H - 220, W - 56, H - 120], fill=GOLD)
    rtl(d, (W // 2, H - 196), "صدى الجمهورية — أخبار مصر والمحافظات", font(40, "Bold"), (12, 12, 14), anchor="ma")
    return img


def build_pdf(pages, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    pages[0].convert("RGB").save(out, "PDF", resolution=200.0, save_all=True,
                                 append_images=[p.convert("RGB") for p in pages[1:]])
    return out


def editorial_for(posts, when):
    govs = []
    for p in posts:
        g = p.get("governorate")
        if g and g != "مصر" and g not in govs:
            govs.append(g)
    return [
        "يبدأ «صدى الجمهورية» عدده الإلكتروني الأول بشأن يمس كل بيت: أسعار السلع والخبز المدعم بعد تحريك أسعار الوقود. "
        "أكدت وزارة التموين أن السعر للمواطن لم يتغير، وأن مبادرة خفض أسعار ثلاثين سلعة أساسية مستمرة ستة أشهر.",
        f"ويضم العدد {ar_n(len(posts))} خبرًا من {ar_n(len(govs))} محافظات، بينها بورسعيد وقنا وكفر الشيخ، "
        "كل خبر منشور على الموقع بمصدره وتاريخه، ونص نشرة الصبح كاملة في صفحة الاستوديو.",
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", default=None)
    ap.add_argument("--issue-no", type=int, default=None)
    ap.add_argument("--no-pdf", action="store_true")
    a = ap.parse_args()

    tz = datetime.timezone(datetime.timedelta(hours=2))
    when = (datetime.datetime.fromisoformat(a.date).replace(tzinfo=tz) if a.date
            else datetime.datetime.now(tz))
    all_posts = build.load_posts()
    posts = [p for p in all_posts if build.parse_dt(p["date"]).astimezone(tz).date() == when.date()]
    if not posts:
        sys.exit("لا توجد أخبار في هذا اليوم")

    ds = when.strftime("%Y-%m-%d")
    reg_path = HERE / "content" / "issues.json"
    try:
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
    except Exception:
        reg = {}
    if ds not in reg:
        reg[ds] = (max(reg.values()) + 1) if reg else 1
        reg_path.write_text(json.dumps(reg, ensure_ascii=False, indent=1), encoding="utf-8")
    issue_no = a.issue_no or reg[ds]

    sp = HERE / "content" / "scripts" / f"{ds}-morning.txt"
    script = sp.read_text(encoding="utf-8").strip() if sp.exists() else ""

    by_sec = {}
    for p in posts:
        by_sec.setdefault(p.get("section") or "أخبار", []).append(p)

    pages = [cover(posts, when, issue_no, posts[:3]),
             contents_page(by_sec, editorial_for(posts, when), when, issue_no, len(posts),
                           len({p.get('governorate') for p in posts if p.get('governorate') not in (None, '', 'مصر')}),
                           sum(1 for p in posts if p.get('sources')))]
    sec_pages, nxt = section_pages(posts, when, 3)
    pages += sec_pages
    pages.append(studio_page(script, when, nxt, f"نشرة الصبح — {ar_date(when)}"))
    pages.append(back_page(when, nxt + 1))

    out_pdf = ROOT / "assets" / "issues" / f"{ds}.pdf"
    if not a.no_pdf:
        build_pdf(pages, out_pdf)
    prev = ROOT / "assets" / "issues" / "preview"
    prev.mkdir(parents=True, exist_ok=True)
    for i, pg in enumerate(pages, 1):
        pg.save(prev / f"{ds}-p{i}.png", "PNG")

    issue_web.write_web(posts, by_sec, when, issue_no, script, ds, ar_n, ar_date, ad, editorial_for)
    print(f"pages: {len(pages)}  issue_no: {issue_no}")
    if out_pdf.exists():
        print(f"pdf: {out_pdf}  ({out_pdf.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
