#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""العدد الإلكتروني لمجلة صدى الجمهورية: صحيفة بيضاء + PDF بمقاس A4.

  python3 _src/issue.py                       # عدد النهاردة
  python3 _src/issue.py --date 2026-12-20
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
M = 110
BOTTOM = H - 210

PAPER = (253, 252, 249)
RED = (170, 22, 28)
RED_D = (134, 16, 21)
BLUE = (23, 62, 116)
INK = (26, 26, 28)
GRAY = (108, 108, 114)
LINE = (208, 214, 222)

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
    return Image.new("RGB", (W, H), PAPER)


def masthead(img, d, when, issue_no, tall=False):
    band = 230 if tall else 186
    d.rectangle([0, 0, W, band], fill=RED)
    d.rectangle([0, band - 10, W, band], fill=RED_D)
    lg = mark(112 if not tall else 140)
    px0 = W - M - lg.width
    py0 = (band - 10 - lg.height) // 2
    img.paste(lg, (px0, py0), lg)
    d = ImageDraw.Draw(img)
    x_text = px0 - 90
    rtl(d, (x_text, 46 if not tall else 62), "العدد الإلكتروني", font(40 if not tall else 48, "Bold"), (255, 255, 255))
    rtl(d, (x_text, 108 if not tall else 130), "أخبار مصر والمحافظات", font(26 if not tall else 30), (255, 226, 226))
    rtl(d, (M, 44 if not tall else 52), ar_date(when), font(28 if not tall else 32), (255, 255, 255), anchor="la")
    rtl(d, (M, 96 if not tall else 108), f"العدد رقم {ar_n(issue_no)}", font(26 if not tall else 30), (255, 226, 226), anchor="la")
    return band


def page_frame(img, d, when, issue_no, num):
    band = masthead(img, d, when, issue_no)
    d.line([(M, H - 150), (W - M, H - 150)], fill=RED, width=2)
    rtl(d, (W - M, H - 118), "صدى الجمهورية — الخبر من مصدره", font(24), BLUE)
    rtl(d, (M, H - 118), f"صفحة {ar_n(num)}", font(24, "SemiBold"), RED, anchor="la")
    return band


def cover(posts, when, issue_no, top):
    img = new_page()
    d = ImageDraw.Draw(img)
    band = masthead(img, d, when, issue_no, tall=True)
    y = band + 46
    # مانشيت العدد
    lead = top[0]
    ft = font(54, "Bold")
    lead_lines = wrap(d, ad(lead["title"]), ft, W - 2 * M - 70)
    dek_lines = wrap(d, ad(lead.get("dek") or ""), font(31), W - 2 * M - 70) if lead.get("dek") else []
    lead_h = 60 + len(lead_lines) * 70 + 18 + len(dek_lines[:2]) * 48 + 40
    d.rectangle([M, y, W - M, y + lead_h], fill=(255, 255, 255), outline=BLUE, width=4)
    yy = y + 34
    rtl(d, (W - M - 34, yy), "مانشيت العدد", font(26, "Bold"), BLUE)
    yy += 50
    for ln in lead_lines:
        rtl(d, (W - M - 34, yy), ln, ft, RED)
        yy += 70
    yy += 18
    for ln in dek_lines[:2]:
        rtl(d, (W - M - 34, yy), ln, font(31), INK)
        yy += 48
    y += lead_h + 44
    d.line([(M, y), (W - M, y)], fill=RED, width=3)
    y += 20
    rtl(d, (W - M, y), "في هذا العدد", font(44, "Bold"), BLUE)
    y += 74
    for i, p in enumerate(top[1:5] or top[:1], 1):
        f = font(38, "Bold")
        lines = wrap(d, ad(p["title"]), f, W - 2 * M - 170)
        dl = wrap(d, ad(p.get("dek") or ""), font(28), W - 2 * M - 170)[:1] if p.get("dek") else []
        box_h = 40 + len(lines[:2]) * 52 + len(dl) * 42 + 30
        d.rectangle([M, y, W - M, y + box_h], outline=BLUE, width=3)
        d.rectangle([W - M - 62, y, W - M, y + 52], fill=RED)
        rtl(d, (W - M - 31, y + 6), ar_n(i), font(32, "Bold"), (255, 255, 255), anchor="ma")
        yy = y + 22
        for ln in lines[:2]:
            rtl(d, (W - M - 90, yy), ln, f, RED)
            yy += 52
        for ln in dl:
            rtl(d, (W - M - 90, yy + 6), ln, font(28), BLUE)
        y += box_h + 22
    y += 10
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 34
    rtl(d, (W - M, y), "ملف العدد", font(38, "Bold"), BLUE)
    y += 60
    d.rectangle([M, y, W - M, y + 130], outline=BLUE, width=3)
    rtl(d, (W // 2, y + 26), "نشرة الصبح بالصوت — كل يوم مع دفعة الأخبار", font(30, "SemiBold"), BLUE, anchor="ma")
    rtl(d, (W // 2, y + 78), "sada-algomhuriya.github.io/studio", font(26), RED, anchor="ma")
    y += 176
    # أقسام العدد
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 30
    rtl(d, (W - M, y), "أقسام هذا العدد", font(34, "Bold"), BLUE)
    y += 66
    x = W - M
    f_sec = font(26, "SemiBold")
    for sec in list(dict.fromkeys([p.get("section") for p in posts if p.get("section")])):
        wpx = tw(d, ad(sec), f_sec) + 44
        if x - wpx < M:
            x = W - M
            y += 66
        d.rectangle([x - wpx, y, x, y + 48], outline=BLUE, width=2)
        rtl(d, (x - 22, y + 8), ad(sec), f_sec, BLUE)
        x -= wpx + 14
    d.rectangle([0, H - 190, W, H - 90], fill=RED)
    rtl(d, (W // 2, H - 162), "sada-algomhuriya.github.io", font(42, "Bold"), (255, 255, 255), anchor="ma")
    rtl(d, (W // 2, H - 60), "أخبار مصر والمحافظات — كل خبر بمصدره", font(28), GRAY, anchor="ma")
    return img


def contents_page(by_sec, editorial, when, issue_no, n_posts=0, n_govs=0, n_src=0):
    img = new_page()
    d = ImageDraw.Draw(img)
    page_frame(img, d, when, issue_no, 2)
    y = 270
    rtl(d, (W - M, y), "الفهرس", font(58, "Bold"), BLUE)
    d.line([(W - M - 240, y + 100), (W - M, y + 100)], fill=RED, width=4)
    y += 120
    n = 1
    for sec, items in by_sec.items():
        rtl(d, (W - M, y), ad(sec), font(34, "SemiBold"), BLUE)
        y += 50
        for p in items:
            rtl(d, (W - M - 20, y), ar_n(n), font(28, "Bold"), RED)
            rtl(d, (W - M - 70, y), ad(p["title"]), font(29), INK)
            y += 46
            n += 1
        y += 18
    y += 30
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 46
    rtl(d, (W - M, y), "افتتاحية العدد", font(52, "Bold"), BLUE)
    y += 90
    for p in editorial:
        y = para(d, W - M, y, W - 2 * M, p, font(33), INK, 58) + 30
    y += 26
    rtl(d, (W - M, y), "أرقام العدد", font(38, "Bold"), BLUE)
    y += 72
    stats = [("خبرًا في العدد", n_posts), ("محافظات", n_govs), ("مصادر موثقة", n_src), ("نشرة صوتية", 1)]
    x = W - M
    box_w = (W - 2 * M) // 4
    for label, val in stats:
        cx = x - box_w // 2
        d.rectangle([x - box_w + 16, y, x - 16, y + 150], outline=BLUE, width=3)
        rtl(d, (cx, y + 26), ar_n(val), font(54, "Bold"), RED, anchor="ma")
        rtl(d, (cx, y + 100), label, font(25), GRAY, anchor="ma")
        x -= box_w
    y += 200
    rtl(d, (W - M, y), "نص نشرة الصبح كاملة في صفحة الاستوديو، مع رابط الصوت والفيديو.", font(27), GRAY)
    yb = y + 60
    d.rectangle([M, yb, W - M, yb + 186], outline=RED, width=3)
    rtl(d, (W - M - 26, yb + 20), "الموقع", font(30, "Bold"), RED)
    rtl(d, (W - M - 26, yb + 74), "sada-algomhuriya.github.io — الأخبار تُحدَّث أربع مرات يوميًا", font(27), INK)
    rtl(d, (W // 2, yb + 128), "كل خبر بمصدره — وكل عدد يُحفظ في أرشيف الأعداد", font(24), BLUE, anchor="ma")
    return img


PAD = 30


def item_height(d, p, width):
    inner = width - 2 * PAD
    h = 52
    h += len(wrap(d, ad(p["title"]), font(44, "Bold"), inner)) * 58 + 14
    if p.get("dek"):
        h += len(wrap(d, ad(p["dek"]), font(30), inner)) * 46 + 10
    for b in (p.get("body") or [])[:2]:
        h += len(wrap(d, ad(b), font(30), inner)) * 48 + 12
    if p.get("sources"):
        h += 38
    return h + 2 * PAD + 26


def draw_item(d, p, x_right, y, width):
    h = item_height(d, p, width)
    d.rectangle([x_right - width, y, x_right, y + h], outline=BLUE, width=3)
    xr = x_right - PAD
    inner = width - 2 * PAD
    yy = y + PAD
    sec = p.get("section") or ""
    gov = p.get("governorate") or ""
    label = sec if gov in ("", "مصر") else f"{sec} — {gov}"
    f = font(26, "SemiBold")
    cw = tw(d, ad(label), f) + 40
    d.rectangle([xr - cw, yy, xr, yy + 44], fill=RED)
    rtl(d, (xr - 20, yy + 6), ad(label), f, (255, 255, 255))
    yy += 60
    ft = font(44, "Bold")
    for ln in wrap(d, ad(p["title"]), ft, inner):
        rtl(d, (xr, yy), ln, ft, RED)
        yy += 58
    yy += 14
    if p.get("dek"):
        fd = font(30)
        for ln in wrap(d, ad(p["dek"]), fd, inner):
            rtl(d, (xr, yy), ln, fd, BLUE)
            yy += 46
        yy += 10
    fb = font(30)
    for b in (p.get("body") or [])[:2]:
        for ln in wrap(d, ad(b), fb, inner):
            rtl(d, (xr, yy), ln, fb, INK)
            yy += 48
        yy += 12
    if p.get("sources"):
        s = p["sources"][0]
        rtl(d, (xr, yy), ad(f"المصدر: {s.get('title') or s.get('url')}"), font(24), GRAY)
    return y + h + 30


def section_pages(posts, when, start_num, issue_no=1):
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
                page_frame(cur, d, when, issue_no, num)
                y = 270
                rtl(d, (W - M, y), ad(sec), font(50, "Bold"), BLUE)
                d.line([(W - M - 300, y + 88), (W - M, y + 88)], fill=RED, width=4)
                y += 130
            if y + item_height(d, p, W - 2 * M) > BOTTOM:
                pages.append(cur)
                num += 1
                cur = new_page()
                d = ImageDraw.Draw(cur)
                page_frame(cur, d, when, issue_no, num)
                y = 270
                rtl(d, (W - M, y), ad(sec), font(42, "Bold"), BLUE)
                d.line([(W - M - 240, y + 74), (W - M, y + 74)], fill=RED, width=4)
                y += 110
            y = draw_item(d, p, W - M, y, W - 2 * M)
    if cur is not None:
        if BOTTOM - y > 430:
            yb = y + 40
            d.rectangle([M, yb, W - M, yb + 330], outline=RED, width=3)
            rtl(d, (W - M - 26, yb + 24), "العدد كامل على الموقع", font(34, "Bold"), RED)
            yy = yb + 96
            for line in ["كل خبر بمصدره وتاريخه، وبصورته، على الموقع.",
                         "الأخبار تُحدَّث أربع مرات يوميًا، والعدد يضم كل ما نُشر اليوم.",
                         "sada-algomhuriya.github.io"]:
                rtl(d, (W - M - 26, yy), line, font(28), INK)
                yy += 56
            d.line([(M + 26, yb + 262), (W - M - 26, yb + 262)], fill=LINE, width=2)
            rtl(d, (W // 2, yb + 286), "استوديو صدى الجمهورية — النشرة بالصوت والفيديو في صفحة ٥", font(24), BLUE, anchor="ma")
        pages.append(cur)
        num += 1
    return pages, num


def studio_page(script, when, num, label, issue_no=1):
    img = new_page()
    d = ImageDraw.Draw(img)
    page_frame(img, d, when, issue_no, num)
    y = 270
    rtl(d, (W - M, y), "استوديو صدى الجمهورية", font(54, "Bold"), BLUE)
    d.line([(W - M - 320, y + 88), (W - M, y + 88)], fill=RED, width=4)
    y += 120
    rtl(d, (W - M, y), label, font(36, "SemiBold"), RED)
    y += 80
    if script:
        rtl(d, (W - M, y), "نص النشرة", font(34, "Bold"), BLUE)
        y += 66
        for line in [l for l in script.splitlines() if l.strip()]:
            y = para(d, W - M, y, W - 2 * M, ad(line.strip()), font(30), INK, 50) + 16
    y += 30
    d.rectangle([M, y, W - M, y + 190], outline=BLUE, width=3)
    rtl(d, (W // 2, y + 36), "اسمع النشرة وشوف الفيديو", font(36, "Bold"), RED, anchor="ma")
    rtl(d, (W // 2, y + 100), "sada-algomhuriya.github.io/studio", font(30), BLUE, anchor="ma")
    y += 240
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 40
    rtl(d, (W - M, y), "العدد القادم", font(36, "Bold"), BLUE)
    y += 64
    rtl(d, (W - M, y), "نشرة الظهر — ١:٠٠ ظهرًا بتوقيت القاهرة، مع دفعة أخبار جديدة على الموقع.", font(29), INK)
    y += 54
    rtl(d, (W - M, y), "الاستوديو بيضم أرشيف كل النشرات: الصبح والظهر والمساء والليل.", font(29), GRAY)
    y += 80
    d.rectangle([M, y, W - M, y + 316], outline=BLUE, width=3)
    rtl(d, (W - M - 26, y + 20), "مواعيد النشرات", font(32, "Bold"), BLUE)
    yy = y + 76
    for label, t in [("نشرة الصبح", "٧:٠٠ صباحًا"), ("نشرة الظهر", "١:٠٠ ظهرًا"),
                     ("نشرة المساء", "٦:٠٠ مساءً"), ("نشرة الليل", "١٠:٠٠ مساءً")]:
        rtl(d, (W - M - 26, yy), label, font(28, "SemiBold"), INK)
        rtl(d, (W // 2, yy), t, font(28, "Bold"), RED)
        yy += 54
    rtl(d, (W // 2, y + 340), "بتوقيت القاهرة — كل نشرة بنص مكتوب وصوت وفيديو", font(23), GRAY, anchor="ma")
    return img


def back_page(when, num, issue_no=1):
    img = new_page()
    d = ImageDraw.Draw(img)
    page_frame(img, d, when, issue_no, num)
    band_top = 560
    d.rectangle([M, band_top, W - M, band_top + 300], fill=RED)
    lg = mark(260)
    img.paste(lg, ((W - lg.width) // 2, band_top + (300 - lg.height) // 2), lg)
    d = ImageDraw.Draw(img)
    y = band_top + 360
    rtl(d, (W // 2, y), "الخبر من مصدره", font(66, "Bold"), RED, anchor="ma")
    d.line([(W // 2 - 200, y + 110), (W // 2 + 200, y + 110)], fill=BLUE, width=4)
    rtl(d, (W // 2, y + 160), "sada-algomhuriya.github.io", font(40), BLUE, anchor="ma")
    rtl(d, (W // 2, y + 240), "استوديو صدى الجمهورية — نشرة بالصوت كل دفعة أخبار", font(28), GRAY, anchor="ma")
    rtl(d, (W // 2, y + 320), "صدى الجمهورية — أخبار مصر والمحافظات", font(34, "Bold"), RED, anchor="ma")
    d.line([(M, 1330), (W - M, 1330)], fill=LINE, width=2)
    d.rectangle([M, 1374, W - M, 1512], outline=BLUE, width=3)
    rtl(d, (W // 2, 1392), "العدد القادم: غدًا ٧ صباحًا — نشرة الصبح ودفعة أخبار جديدة", font(28, "SemiBold"), BLUE, anchor="ma")
    rtl(d, (W // 2, 1454), "كل عدد بيتحفظ في أرشيف الأعداد على الموقع", font(24), GRAY, anchor="ma")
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

    pages = [cover(posts, when, issue_no, posts[:5]),
             contents_page(by_sec, editorial_for(posts, when), when, issue_no, len(posts),
                           len({p.get("governorate") for p in posts
                                if p.get("governorate") not in (None, "", "مصر")}),
                           sum(1 for p in posts if p.get("sources")))]
    sec_pages, nxt = section_pages(posts, when, 3, issue_no)
    pages += sec_pages
    pages.append(studio_page(script, when, nxt, f"نشرة الصبح — {ar_date(when)}", issue_no))
    pages.append(back_page(when, nxt + 1, issue_no))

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
