#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""العدد الإلكتروني لصدى الجمهورية — تصميم جريدة ورقية مصرية.

  python3 _src/issue.py
  python3 _src/issue.py --date 2026-12-20
"""
import argparse, datetime, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import data  # noqa: E402
import issue_web  # noqa: E402

CAIRO = HERE / "fonts" / "Cairo-VF.ttf"
NASKH_R = HERE / "fonts" / "NotoNaskhArabic-Regular.ttf"
NASKH_B = HERE / "fonts" / "NotoNaskhArabic-Bold.ttf"
LOGO = ROOT / "assets" / "logo-mark.png"

W, H = 1654, 2339
M = 100
FOOT = H - 150

PAPER = (255, 255, 255)
INK = (22, 22, 24)
RED = (166, 24, 30)
BLUE = (18, 52, 104)
GRAY = (105, 105, 110)
LINE = (198, 198, 202)

POLICY_LINES = [
    "كل خبر في هذا العدد منشور على موقع إخباري مصري، ومصدره مطبوع في آخر الخبر مع رابطه.",
    "الملخص من كتابة «صدى الجمهورية»: لا نص منقولًا حرفيًا، ولا رقمًا أو تصريحًا بغير ما ورد في المصدر.",
    "الخبر الذي لا يمكن التحقق منه لا يُنشر، وأي تصريح يُنسب لصاحبه في العنوان.",
]
SLOTS = [("نشرة الصبح", "السابعة صباحًا"), ("نشرة الظهر", "الواحدة ظهرًا"),
         ("نشرة المساء", "السادسة مساءً"), ("نشرة الليل", "العاشرة مساءً")]

MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
          "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
_mark = None
_cache = {}


def ar_date(dt):
    return f"{DAYS[dt.weekday()]} {str(dt.day).translate(AR)} {MONTHS[dt.month - 1]} {str(dt.year).translate(AR)}"


def ar_n(n):
    return str(n).translate(AR)


def ad(t):
    return (t or "").translate(AR)


def cairo(size, weight="Bold"):
    key = ("c", size, weight)
    if key not in _cache:
        f = ImageFont.truetype(str(CAIRO), size)
        try:
            f.set_variation_by_name(weight)
        except Exception:
            pass
        _cache[key] = f
    return _cache[key]


def naskh(size, bold=False):
    key = ("n", size, bold)
    if key not in _cache:
        _cache[key] = ImageFont.truetype(str(NASKH_B if bold else NASKH_R), size)
    return _cache[key]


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
    lines, cur = [], []
    for w in words:
        t = " ".join(cur + [w])
        if tw(d, t, f) <= max_w or not cur:
            cur.append(w)
        else:
            lines.append(cur)
            cur = [w]
    if cur:
        lines.append(cur)
    return lines


def rtl(d, xy, text, f, fill, anchor="ra"):
    d.text(xy, text, font=f, fill=fill, anchor=anchor, direction="rtl", language="ar")


def justified(d, lines, x_right, y, colw, f, fill, leading):
    """يرسم سطورًا مضبوطة (justified) من اليمين للشمال؛ آخر سطر في كل فقرة يبقى طبيعيًا."""
    space = tw(d, " ", f)
    for words, is_last in lines:
        widths = [tw(d, w, f) for w in words]
        if is_last or len(words) < 2:
            rtl(d, (x_right, y), " ".join(words), f, fill)
        else:
            extra = (colw - (sum(widths) + space * (len(words) - 1))) / (len(words) - 1)
            x = x_right
            for w, wd in zip(words, widths):
                rtl(d, (x, y), w, f, fill)
                x -= wd + space + extra
        y += leading
    return y


def para_lines(d, text, f, colw):
    ls = wrap(d, text, f, colw)
    return [(ln, i == len(ls) - 1) for i, ln in enumerate(ls)]


def new_page():
    return Image.new("RGB", (W, H), PAPER)


# ------------------------------------------------------------------ الترويسة

def nameplate(img, d, when, issue_no, small=False):
    """اللوجو الرسمي في النص بين خطين رفيعين، وتحته التاريخ يمين ورقم العدد شمال."""
    d.line([(M, 46), (W - M, 46)], fill=RED, width=3)
    lg = mark(104 if small else 150)
    px = (W - lg.width) // 2
    py = 72 if small else 84
    plate = [px - 34, py - 16, px + lg.width + 34, py + lg.height + 16]
    d.rectangle(plate, fill=RED)
    img.paste(lg, (px, py), lg)
    d = ImageDraw.Draw(img)
    y = plate[3] + 12
    d.line([(M, y), (W - M, y)], fill=RED, width=3)
    base = y + 56
    f = naskh(30)
    rtl(d, (W - M, base), ar_date(when), f, INK, anchor="rs")
    rtl(d, (M, base), f"العدد رقم {ar_n(issue_no)}", f, INK, anchor="ls")
    rtl(d, (W // 2, base), "العدد الإلكتروني", cairo(30, "Bold"), RED, anchor="ms")
    y = base + 26
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    return y + 22


def page_strip(d, when, section):
    """شريط علوي للصفحات الداخلية: اسم القسم بالأزرق والتاريخ، وخط فاصل."""
    rtl(d, (W - M, 62), ad(section), cairo(38, "Bold"), BLUE)
    rtl(d, (M, 70), ar_date(when), naskh(28), INK, anchor="la")
    d.line([(M, 122), (W - M, 122)], fill=RED, width=3)
    d.line([(M, 130), (W - M, 130)], fill=LINE, width=2)
    return 176


def footer(d, num):
    d.line([(M, FOOT), (W - M, FOOT)], fill=RED, width=2)
    rtl(d, (W - M, FOOT + 30), "صدى الجمهورية: الخبر من مصدره", naskh(26), BLUE)
    rtl(d, (M, FOOT + 30), f"صفحة {ar_n(num)}", naskh(26, True), RED, anchor="la")


# ------------------------------------------------------------------ الأخبار

COLW = 0
LEAD_COLS = 3
BOX_COLS = 2


def lead_block(d, p, y, cols=LEAD_COLS, f_head=76, f_sub=34, f_body=27, lead=44):
    """الخبر الرئيسي: عنوان كبير في النص، عنوان فرعي، ونص مضبوط في أعمدة."""
    inner = W - 2 * M
    gap = 40
    colw = (inner - gap * (cols - 1)) // cols
    fh, fs, fb = cairo(f_head, "Bold"), naskh(f_sub), naskh(f_body)
    heads = wrap(d, ad(p["title"]), fh, inner - 40)
    for ln in heads:
        rtl(d, (W // 2, y), " ".join(ln), fh, INK, anchor="ma")
        y += int(f_head * 1.34)
    y += 12
    if p.get("dek"):
        for ln in wrap(d, ad(p["dek"]), fs, inner - 120):
            rtl(d, (W // 2, y), " ".join(ln), fs, GRAY, anchor="ma")
            y += int(f_sub * 1.62)
    y += 16
    d.line([(W // 2 - 130, y), (W // 2 + 130, y)], fill=RED, width=3)
    y += 26
    # النص في أعمدة
    flat = []
    for b in (p.get("body") or [])[:3]:
        flat += para_lines(d, ad(b), fb, colw)
        flat.append(([], True))
    rows = -(-len(flat) // cols)
    top = y
    for c in range(cols):
        chunk = flat[c * rows:(c + 1) * rows]
        if not chunk:
            continue
        x_right = W - M - c * (colw + gap)
        yy = top
        for words, is_last in chunk:
            if not words:
                yy += int(lead * 0.6)
                continue
            yy = justified(d, [(words, is_last)], x_right, yy, colw, fb, INK, lead)
    y = top + rows * lead
    if p.get("sources"):
        src = p["sources"][0]
        name = (src.get("title") or src.get("name")) if isinstance(src, dict) else str(src)
        y += 14
        rtl(d, (W - M, y), f"المصدر: {ad(name)}", naskh(24), GRAY)
        y += 34
    return y


def _box_parts(d, p, width=None, cols=BOX_COLS, f_head=44, f_sub=28, f_body=26, lead=42, pad=34):
    width = width or (W - 2 * M)
    inner = width - 2 * pad
    gap = 36
    colw = (inner - gap * (cols - 1)) // cols
    fh, fs, fb = cairo(f_head, "Bold"), naskh(f_sub), naskh(f_body)
    heads = wrap(d, ad(p["title"]), fh, inner)
    subs = wrap(d, ad(p.get("dek") or ""), fs, inner) if p.get("dek") else []
    flat = []
    for b in (p.get("body") or [])[:2]:
        flat += para_lines(d, ad(b), fb, colw)
        flat.append(([], True))
    rows = -(-len(flat) // cols)
    adv_h, adv_s = int(f_head * 1.42), int(f_sub * 1.62)
    src = 46 if p.get("sources") else 0
    h = pad + len(heads) * adv_h
    if subs:
        h += 4 + len(subs) * adv_s + 8
    h += 14 + rows * lead + src + pad
    return dict(width=width, inner=inner, gap=gap, colw=colw, fh=fh, fs=fs, fb=fb,
                heads=heads, subs=subs, flat=flat, rows=rows, adv_h=adv_h, adv_s=adv_s,
                lead=lead, pad=pad, h=h, cols=cols)


def box_height(d, p, **kw):
    return _box_parts(d, p, **kw)["h"]


def box_block(d, p, y, **kw):
    """خبر في مربع بإطار رفيع: عنوان أحمر عريض، عنوان فرعي، ونص في عمودين."""
    b = _box_parts(d, p, **kw)
    width, pad = b["width"], b["pad"]
    x_right = W - M
    x_left = x_right - width
    d.rectangle([x_left, y, x_right, y + b["h"]], outline=INK, width=2)
    yy = y + pad
    for ln in b["heads"]:
        rtl(d, (x_left + width // 2, yy), " ".join(ln), b["fh"], RED, anchor="ma")
        yy += b["adv_h"]
    if b["subs"]:
        yy += 4
        for ln in b["subs"]:
            rtl(d, (x_left + width // 2, yy), " ".join(ln), b["fs"], INK, anchor="ma")
            yy += b["adv_s"]
        yy += 8
    yy += 14
    top = yy
    for c in range(b["cols"]):
        chunk = b["flat"][c * b["rows"]:(c + 1) * b["rows"]]
        cx = x_right - pad - c * (b["colw"] + b["gap"])
        cy = top
        for words, is_last in chunk:
            if not words:
                cy += int(b["lead"] * 0.6)
                continue
            cy = justified(d, [(words, is_last)], cx, cy, b["colw"], b["fb"], INK, b["lead"])
    if p.get("sources"):
        src = p["sources"][0]
        name = (src.get("title") or src.get("name")) if isinstance(src, dict) else str(src)
        rtl(d, (x_left + pad, top + b["rows"] * b["lead"] + 12), f"المصدر: {ad(name)}",
            naskh(22), GRAY, anchor="la")
    return y + b["h"]


# ------------------------------------------------------------------ الصفحات

def promo_strip(d, top, bottom):
    """شريط أسفل الصفحة الأولى: دعوة لسماع النشرة."""
    if bottom - top < 96:
        return top
    bottom = min(bottom, top + 190)
    d.rectangle([M, top, W - M, bottom], outline=INK, width=2)
    d.rectangle([M, top, W - M, top + 9], fill=RED)
    mid = top + (bottom - top) // 2
    rtl(d, (W - M - 30, mid - 52), "نشرة صدى الجمهورية بالصوت والصورة", cairo(34, "Bold"), RED)
    rtl(d, (W - M - 30, mid - 2), "نص النشرة كامل بصوت مذيع مصري، ومعها فيديو، في كل دفعة أخبار", naskh(27), INK)
    rtl(d, (M + 30, mid - 2), "sada-algomhuriya.github.io/studio", cairo(26, "Regular"), BLUE, anchor="la")
    return bottom


def panel_frame(d, top, bottom, title, color=BLUE):
    """إطار لوحة بشريط عنوان ملوّن وحروف بيضاء."""
    d.rectangle([M, top, W - M, bottom], outline=INK, width=2)
    band = 58
    d.rectangle([M, top, W - M, top + band], fill=color)
    rtl(d, (W - M - 24, top + 10), title, cairo(32, "Bold"), PAPER)
    return top + band + 26


def tail_panel(d, posts, all_posts, top, bottom):
    """لوحة أسفل صفحة الأخبار: دليل المحافظات أو فهرس العدد حسب المساحة المتاحة."""
    space = bottom - top
    if space < 300:
        return
    today = []
    for p in all_posts:
        g = p.get("governorate")
        if g and g != "مصر" and g not in today:
            today.append(g)
    names = [g[0] for g in data.GOVERNORATES]
    if space >= 820:
        y = panel_frame(d, top, bottom, "محافظات العدد")
        if today:
            rtl(d, (W - M - 30, y), "محافظات يتابعها العدد اليوم:", naskh(26), GRAY)
            y += 44
            for ln in wrap(d, ad("، ".join(today)), naskh(34, True), W - 2 * M - 70):
                rtl(d, (W - M - 30, y), " ".join(ln), naskh(34, True), RED)
                y += 56
        y += 8
        d.line([(M + 30, y), (W - M - 30, y)], fill=LINE, width=2)
        y += 22
        rtl(d, (W - M - 30, y), "دليل المحافظات: يغطي الموقع المحافظات السبع والعشرين، ولكل محافظة صفحتها.",
            naskh(25), GRAY)
        y += 44
        avail = bottom - 40 - y
        cols = 3
        per = -(-len(names) // cols)
        while cols > 2 and avail // max(per, 1) < 58:
            cols -= 1
            per = -(-len(names) // cols)
        rowh = min(96, max(40, avail // max(per, 1)))
        colw = (W - 2 * M - 60 - 40 * (cols - 1)) // cols
        f = naskh(int(max(26, min(36, rowh * 0.42))))
        start_y = y + max(0, (avail - per * rowh) // 2)
        for c in range(cols):
            chunk = names[c * per:(c + 1) * per]
            x = W - M - 30 - c * (colw + 40)
            cy = start_y
            for n in chunk:
                rtl(d, (x, cy), ad(n), f, INK)
                cy += rowh
                d.line([(x - colw, cy - 14), (x, cy - 14)], fill=(234, 234, 237), width=1)
        return
    if space >= 430:
        y = panel_frame(d, top, bottom, "فهرس العدد")
        n = len(posts)
        rowh = max(48, min(84, (bottom - 34 - y) // max(n, 1)))
        for i, p in enumerate(posts, 1):
            rtl(d, (W - M - 34, y), ar_n(i), cairo(28, "Bold"), RED)
            lines = wrap(d, ad(p["title"]), naskh(28), W - 2 * M - 150)
            ty = y + 2
            for ln in lines[:2]:
                rtl(d, (W - M - 96, ty), " ".join(ln), naskh(28), INK)
                ty += 40
            if i < n:
                d.line([(M + 30, y + rowh - 16), (W - M - 30, y + rowh - 16)], fill=LINE, width=1)
            y += rowh
        return
    y = panel_frame(d, top, bottom, "محافظات العدد")
    if today:
        rtl(d, (W - M - 30, y), "محافظات يتابعها العدد اليوم:", naskh(26), GRAY)
        y += 44
        for ln in wrap(d, ad("، ".join(today)), naskh(34, True), W - 2 * M - 70):
            rtl(d, (W - M - 30, y), " ".join(ln), naskh(34, True), RED)
            y += 54
        y += 6
    d.line([(M + 30, y), (W - M - 30, y)], fill=LINE, width=2)
    y += 20
    rtl(d, (W - M - 30, y), "دليل المحافظات: يغطي الموقع المحافظات السبع والعشرين، ولكل محافظة صفحتها.",
        naskh(25), GRAY)


def cover(posts, when, issue_no):
    img = new_page()
    d = ImageDraw.Draw(img)
    y = nameplate(img, d, when, issue_no)
    d = ImageDraw.Draw(img)
    y += 6
    y = lead_block(d, posts[0], y)
    y += 24
    d.line([(M, y), (W - M, y)], fill=LINE, width=2)
    y += 20
    rtl(d, (W // 2, y), "في هذا العدد", cairo(38, "Bold"), BLUE, anchor="ma")
    y += 58
    STRIP = 190
    rest = []
    for p in posts[1:]:
        h = box_height(d, p)
        if y + h + 20 > FOOT - 40 - STRIP - 16:
            rest.append(p)
            continue
        y = box_block(d, p, y) + 20
    promo_strip(d, y + 6, FOOT - 40)
    footer(d, 1)
    return img, rest


def news_page(posts, when, num, dd, all_posts=None, section="أخبار المحافظات والوزارات"):
    img = new_page()
    d = ImageDraw.Draw(img)
    all_posts = all_posts or posts
    y = page_strip(d, when, section) + 10
    placed, rest = [], []
    for p in posts:
        h = box_height(dd, p)
        if y + h > FOOT - 40:
            rest.append(p)
            continue
        y = box_block(d, p, y) + 20
        placed.append(p)
    if not placed:
        y = box_block(d, posts[0], y) + 20
        placed = [posts[0]]
        rest = [p for p in rest if p is not posts[0]]
    tail_panel(d, placed, all_posts, y + 4, FOOT - 40)
    footer(d, num)
    return img, rest


def editorial_page(posts, by_sec, when, num, issue_no):
    img = new_page()
    d = ImageDraw.Draw(img)
    y = page_strip(d, when, "افتتاحية العدد")
    y += 6
    rtl(d, (W // 2, y), "لماذا هذا العدد", cairo(56, "Bold"), INK, anchor="ma")
    y += 96
    d.line([(W // 2 - 130, y), (W // 2 + 130, y)], fill=RED, width=3)
    y += 44
    inner = W - 2 * M
    gap = 40
    colw = (inner - gap) // 2
    fb = naskh(30)
    flat = []
    for t in editorial_for(posts, when):
        flat += para_lines(d, t, fb, colw)
        flat.append(([], True))
    rows = -(-len(flat) // 2)
    top = y
    for c in range(2):
        chunk = flat[c * rows:(c + 1) * rows]
        x_right = W - M - c * (colw + gap)
        cy = top
        for words, is_last in chunk:
            if not words:
                cy += 28
                continue
            cy = justified(d, [(words, is_last)], x_right, cy, colw, fb, INK, 56)
    y = top + rows * 56 + 30

    bottom = FOOT - 40
    quote = ""
    for p in posts[1:]:
        for b in (p.get("body") or []):
            for sentence in ad(b).split("."):
                w = sentence.split()
                if len(w) >= 8 and ("أكد" in sentence or "قال" in sentence):
                    quote = sentence.strip() + "."
                    break
            if quote:
                break
        if quote:
            break
    if not quote:
        for p in posts:
            for b in (p.get("body") or []):
                first = ad(b).split(".")
                if first and len(first[0].split()) >= 8:
                    quote = first[0].strip() + "."
                    break
            if quote:
                break
    qf = naskh(40, True)
    qlines = wrap(d, quote, qf, inner - 200) if quote else []
    q_min = (len(qlines) * 64 + 150) if qlines else 0
    n = len(posts)
    idx_min = 58 + 26 + n * 76 + 24
    pol_min = 58 + 26 + len(POLICY_LINES) * 58 + 24
    gapn = 28
    boxes = 3 if qlines else 2
    spare = max(0, bottom - y - (q_min + idx_min + pol_min) - (boxes - 1) * gapn)
    qh = q_min + (spare // 4 if qlines else 0)
    idx_h = idx_min + (spare // 4 if qlines else spare // 2)
    pol_h = 0

    if qlines:
        d.rectangle([M, y, W - M, y + qh], outline=INK, width=2)
        d.rectangle([M, y, M + 16, y + qh], fill=RED)
        qy = y + max(20, (qh - (len(qlines) * 64 + 40)) // 2)
        for ln in qlines:
            rtl(d, (W - M - 70, qy), " ".join(ln), qf, INK)
            qy += 64
        rtl(d, (W - M - 70, qy + 8), "من أخبار هذا العدد", naskh(24), GRAY)
        y += qh + gapn

    cy0 = panel_frame(d, y, y + idx_h, "فهرس العدد")
    rowh = max(52, (y + idx_h - 30 - cy0) // max(n, 1))
    ry = cy0
    for i, p in enumerate(posts, 1):
        rtl(d, (W - M - 40, ry), ar_n(i), cairo(28, "Bold"), RED)
        lines = wrap(d, ad(p["title"]), naskh(28), inner - 160)
        ty = ry + 2
        for ln in lines[:2]:
            rtl(d, (W - M - 104, ty), " ".join(ln), naskh(28), INK)
            ty += 40
        if i < n:
            d.line([(M + 40, ry + rowh - 16), (W - M - 40, ry + rowh - 16)], fill=LINE, width=1)
        ry += rowh
    y += idx_h + gapn

    pol_h = bottom - y
    py = panel_frame(d, y, y + pol_h, "كيف ننشر الخبر", RED)
    lead = max(52, (y + pol_h - 30 - py) // len(POLICY_LINES))
    for t in POLICY_LINES:
        for ln in wrap(d, ad(t), naskh(28), inner - 90):
            rtl(d, (W - M - 45, py), " ".join(ln), naskh(28), INK)
            py += min(lead, 50)
        py += max(0, lead - 50)
    footer(d, num)
    return img


def listen_card(d, top, bottom):
    """بطاقة الاستماع: زر تشغيل كبير وروابط النشرة."""
    if bottom - top < 200:
        return
    d.rectangle([M, top, W - M, bottom], fill=(247, 247, 249), outline=INK, width=2)
    cx = W // 2
    big = bottom - top > 520
    r = 130 if big else 84
    content = 2 * r + (46 if big else 30) + (76 if big else 60) + 58 + (90 if big else 70)
    cy = top + max(24, (bottom - top - content) // 2)
    d.ellipse([cx - r, cy, cx + r, cy + 2 * r], fill=RED)
    t = int(r * 0.5)
    d.polygon([(cx - int(t * 0.5), cy + r - t), (cx - int(t * 0.5), cy + r + t),
               (cx + int(t * 0.8), cy + r)], fill=PAPER)
    cy += 2 * r + (46 if big else 30)
    rtl(d, (cx, cy), "اسمع النشرة كاملة", cairo(44 if big else 36, "Bold"), INK, anchor="ma")
    cy += 76 if big else 60
    rtl(d, (cx, cy), "sada-algomhuriya.github.io/studio", cairo(28, "Regular"), BLUE, anchor="ma")
    cy += 58
    if bottom - cy > 46:
        rtl(d, (cx, cy), "الصوت والفيديو مع كل دفعة أخبار، أربع مرات يوميًا", naskh(26), GRAY, anchor="ma")


def slots_strip(d, top, bottom):
    """شريط مواعيد النشرات الأربع في سطر واحد."""
    d.rectangle([M, top, W - M, bottom], outline=INK, width=2)
    d.rectangle([M, top, W - M, top + 58], fill=BLUE)
    rtl(d, (W - M - 24, top + 10), "مواعيد النشر", cairo(32, "Bold"), PAPER)
    n = len(SLOTS)
    cw = (W - 2 * M) // n
    for i, (name, at) in enumerate(SLOTS):
        x_right = W - M - i * cw
        x_left = x_right - cw
        if i:
            d.line([(x_left, top + 72), (x_left, bottom - 14)], fill=LINE, width=1)
        rtl(d, (x_right - 22, top + 84), ad(name), cairo(28, "Bold"), RED)
        rtl(d, (x_right - 22, top + 138), ad(at), naskh(26), INK)


def bulletin_page(script, when, num, label):
    img = new_page()
    d = ImageDraw.Draw(img)
    y = page_strip(d, when, "نشرة صدى الجمهورية")
    y += 6
    rtl(d, (W // 2, y), label, cairo(50, "Bold"), INK, anchor="ma")
    y += 108
    d.line([(W // 2 - 130, y), (W // 2 + 130, y)], fill=RED, width=3)
    y += 34
    rtl(d, (W // 2, y), "نص النشرة كاملًا كما يُقرأ في الفيديو", naskh(26), GRAY, anchor="ma")
    y += 56
    inner = W - 2 * M
    gap = 40
    colw = (inner - gap) // 2
    fb = naskh(32)
    flat = []
    for line in [l.strip() for l in script.splitlines() if l.strip()]:
        flat += para_lines(d, ad(line), fb, colw)
        flat.append(([], True))
    rows = -(-len(flat) // 2)
    top = y
    for c in range(2):
        chunk = flat[c * rows:(c + 1) * rows]
        x_right = W - M - c * (colw + gap)
        cy = top
        for words, is_last in chunk:
            if not words:
                cy += 30
                continue
            cy = justified(d, [(words, is_last)], x_right, cy, colw, fb, INK, 60)
    y = top + rows * 60 + 28
    strip_h = 214
    listen_card(d, y + 10, FOOT - 40 - strip_h - 26)
    slots_strip(d, FOOT - 40 - strip_h, FOOT - 40)
    footer(d, num)
    return img


def back_page(when, num, issue_no):
    img = new_page()
    d = ImageDraw.Draw(img)
    y = nameplate(img, d, when, issue_no, small=True)
    d = ImageDraw.Draw(img)
    lg = mark(300)
    d.rectangle([M, 700, W - M, 1080], fill=RED)
    img.paste(lg, ((W - lg.width) // 2, 700 + (380 - lg.height) // 2), lg)
    d = ImageDraw.Draw(img)
    rtl(d, (W // 2, 1170), "الخبر من مصدره", cairo(64, "Bold"), INK, anchor="ma")
    d.line([(W // 2 - 190, 1310), (W // 2 + 190, 1310)], fill=RED, width=3)
    rtl(d, (W // 2, 1330), "sada-algomhuriya.github.io", cairo(36, "Regular"), BLUE, anchor="ma")
    rtl(d, (W // 2, 1404), "نشرة بالصوت والفيديو مع كل دفعة أخبار، أربع مرات يوميًا", naskh(28), GRAY, anchor="ma")
    rtl(d, (W // 2, 1470), "صدى الجمهورية، أخبار مصر والمحافظات", naskh(30, True), RED, anchor="ma")
    d.line([(M, 1830), (W - M, 1830)], fill=LINE, width=2)
    colo = [f"صدر هذا العدد في {ar_n(num)} صفحات: الغلاف، صفحة الأخبار، الافتتاحية وفهرس العدد، صفحة النشرة، والغلاف الخلفي.",
            "كل خبر في العدد منشور على موقع إخباري مصري، ومصدره مطبوع مع الخبر، والملخص من كتابة «صدى الجمهورية».",
            "العدد الإلكتروني يصدر يوميًا، ومع كل دفعة أخبار نشرة بالصوت والفيديو على الموقع."]
    cy = 1868
    for t in colo:
        rtl(d, (W // 2, cy), ad(t), naskh(25), GRAY, anchor="ma")
        cy += 46
    footer(d, num)
    return img


def editorial_for(posts, when):
    """افتتاحية العدد: تُبنى من أخبار اليوم نفسه، بلا أرقام أو تصريحات مخترعة."""
    lead = posts[0]
    govs = []
    for p in posts:
        g = p.get("governorate")
        if g and g != "مصر" and g not in govs:
            govs.append(g)
    secs = []
    for p in posts:
        sec = p.get("section")
        if sec and sec not in secs:
            secs.append(sec)
    first = f"يبدأ «صدى الجمهورية» عدده الإلكتروني لهذا اليوم بخبر «{ad(lead['title'])}»، وهو الخبر الرئيسي في العدد."
    if lead.get("dek"):
        first += f" {ad(lead['dek'])}."
    if govs:
        second = (f"ويضم العدد {ar_n(len(posts))} أخبار من محافظات: " + "، ".join(govs) + "، "
                  "كل خبر منشور على الموقع بمصدره وتاريخه، ونص نشرة الصبح كاملة في صفحة النشرة.")
    else:
        second = (f"ويضم العدد {ar_n(len(posts))} أخبار، "
                  "كل خبر منشور على الموقع بمصدره وتاريخه، ونص نشرة الصبح كاملة في صفحة النشرة.")
    if secs:
        second += " وتوزعت الأخبار على أبواب: " + "، ".join(secs) + "."
    return [first, second]


def build_pdf(pages, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    pages[0].convert("RGB").save(out, "PDF", resolution=200.0, save_all=True,
                                 append_images=[p.convert("RGB") for p in pages[1:]])
    return out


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

    first_img, rest = cover(posts, when, issue_no)
    pages = [first_img]
    # الأخبار الباقية على صفحة أو صفحتين
    page_no = 2
    probe = new_page()
    dd = ImageDraw.Draw(probe)
    while rest:
        img, rest = news_page(rest, when, page_no, dd, posts)
        pages.append(img)
        page_no += 1
    pages.append(editorial_page(posts, by_sec, when, page_no, issue_no))
    page_no += 1
    if script.strip():
        pages.append(bulletin_page(script, when, page_no, f"نشرة الصبح، {ar_date(when)}"))
        page_no += 1
    pages.append(back_page(when, page_no, issue_no))

    out_pdf = ROOT / "assets" / "issues" / f"{ds}.pdf"
    if not a.no_pdf:
        build_pdf(pages, out_pdf)
    prev = ROOT / "assets" / "issues" / "preview"
    prev.mkdir(parents=True, exist_ok=True)
    for i, pg in enumerate(pages, 1):
        pg.save(prev / f"{ds}-p{i}.png", "PNG")
    # نظّف صور الصفحات القديمة الزائدة
    for old in prev.glob(f"{ds}-p*.png"):
        n = int(old.stem.rsplit("-p", 1)[1])
        if n > len(pages):
            old.unlink()

    web_pages = [f"/assets/issues/preview/{ds}-p{i}.png" for i in range(1, len(pages) + 1)]
    issue_web.write_web(posts, by_sec, when, issue_no, script, ds, ar_n, ar_date, ad,
                        editorial_for, pages=web_pages)
    print(f"pages: {len(pages)}  issue_no: {issue_no}")
    if out_pdf.exists():
        print(f"pdf: {out_pdf}  ({out_pdf.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
