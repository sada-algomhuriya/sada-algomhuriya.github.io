#!/usr/bin/env python3
"""Render a square (1:1) bulletin video from the day's audio + headlines.

  python3 _src/bulletin_video.py --audio assets/bulletin/2026-12-19-0745.mp3 \
      --date 2026-12-19 --out assets/bulletin/2026-12-19-0745.mp4

Gold-on-black cards, brand mark on every card, site address at the end.
Card durations follow the spoken weight of each item so the picture tracks the voice.
"""
import argparse
import datetime
import json
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "_src"))
import data as D  # noqa: E402
from build import load_posts, parse_dt, ar_date, SLOT_LABELS  # noqa: E402

W = H = 1080
FPS = 15
GOLD = (201, 162, 39)
GOLD2 = (243, 217, 138)
INK = (9, 9, 11)
WHITE = (238, 238, 241)
MUTED = (152, 152, 160)
FONT_PATH = ROOT / "_src" / "fonts" / "Cairo-VF.ttf"
LOGO = ROOT / "assets" / "logo-mark.png"
SITE = "sada-algomhuriya.github.io"
AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def ard(t):
    """كل الأرقام على الكارت عربية، حتى لو النص جاي بأرقام لاتينية."""
    return str(t).translate(AR_DIGITS)


ORD_AR = ["", "الأول", "الثاني", "الثالث", "الرابع", "الخامس", "السادس", "السابع", "الثامن", "التاسع", "العاشر"]
NUM_AR = ["", "واحد", "اثنين", "ثلاثة", "أربعة", "خمسة", "ستة", "سبعة", "ثمانية", "تسعة", "عشرة"]


def counter_label(idx, total):
    """عدّاد بالكلام: «الثاني من خمسة» — لأن الرقم ٥ بالهندي بيتقري صفر في الخط ده."""
    try:
        i, t = int(idx), int(total)
    except Exception:
        return ""
    if i <= 0 or t <= 0:
        return ""
    a = ORD_AR[i] if 0 < i < len(ORD_AR) else str(i)
    b = NUM_AR[t] if 0 < t < len(NUM_AR) else str(t)
    return f"{a} من {b}"


def font(size, weight="Bold"):
    f = ImageFont.truetype(str(FONT_PATH), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def rtl(d, xy, text, f, fill, anchor="ra"):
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


def background():
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    for y in range(H):
        k = y / H
        d.line([(0, y), (W, y)], fill=(int(12 - 4 * k), int(12 - 4 * k), int(15 - 4 * k)))
    glow = Image.new("L", (W, H), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * 0.35, -H * 0.35, W * 1.25, H * 0.45], fill=70)
    glow = glow.filter(ImageFilter.GaussianBlur(120))
    img.paste(Image.new("RGB", (W, H), (58, 46, 14)), (0, 0), glow)
    return img


def logo_img(h):
    lg = Image.open(LOGO).convert("RGBA")
    r = h / lg.height
    return lg.resize((int(lg.width * r), h), Image.LANCZOS)


def paste_logo(img, h, center=None, right=None, top=60):
    lg = logo_img(h)
    x = center - lg.width // 2 if center is not None else W - right - lg.width
    img.paste(lg, (x, top), lg)


def card_intro(bg, when, label=""):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, 230, center=W // 2, top=300)
    f_t = font(74)
    rtl(d, (W // 2, 640), "نشرة صدى الجمهورية", f_t, WHITE, anchor="ma")
    bb = d.textbbox((W // 2, 640), "نشرة صدى الجمهورية", font=f_t, anchor="ma", direction="rtl", language="ar")
    d.line([(W // 2 - 130, bb[3] + 30), (W // 2 + 130, bb[3] + 30)], fill=GOLD, width=4)
    title_line = (label + " — " + ar_date(when)) if label else ar_date(when)
    rtl(d, (W // 2, 780), title_line, font(40), GOLD2, anchor="ma")
    rtl(d, (W // 2, 860), "أخبار مصر والمحافظات — كل خبر بمصدره", font(34), MUTED, anchor="ma")
    return img


def card_item(bg, post, when, idx, total):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, 62, right=70, top=58)
    rtl(d, (70, 88), ar_date(when), font(30), MUTED, anchor="la")
    d.line([(70, 156), (W - 70, 156)], fill=(46, 46, 52), width=2)
    d.line([(W - 70 - 210, 156), (W - 70, 156)], fill=GOLD, width=2)

    sec = post.get("section") or "أخبار"
    f_chip = font(32)
    cw = d.textlength(sec, font=f_chip) + 56
    top = 236
    d.rounded_rectangle([W - 70 - cw, top, W - 70, top + 62], radius=3, fill=GOLD)
    rtl(d, (W - 70 - 28, top + 12), sec, f_chip, (10, 10, 11))
    if post.get("kind") == "article":
        # علامة «مقال» جنب شريط القسم
        f_k = font(30)
        kw = d.textlength("مقال", font=f_k) + 44
        kx2 = W - 70 - cw - 14
        d.rounded_rectangle([kx2 - kw, top, kx2, top + 62], radius=3, outline=GOLD2, width=3, fill=(26, 24, 14))
        rtl(d, (kx2 - 22, top + 14), "مقال", f_k, GOLD2)

    f_h = font(62)
    lines = wrap(d, ard(post["title"]), f_h, W - 150)[:5]
    y = top + 130
    for ln in lines:
        rtl(d, (W - 70, y), ln, f_h, WHITE)
        y += 88

    if post.get("dek"):
        f_d = font(34)
        dlines = wrap(d, ard(post["dek"]), f_d, W - 170)[:3]
        y += 26
        for ln in dlines:
            rtl(d, (W - 70, y), ln, f_d, (188, 188, 196))
            y += 56

    d.line([(70, H - 170), (W - 70, H - 170)], fill=(40, 40, 46), width=2)
    rtl(d, (W - 70, H - 150), SITE, font(30), GOLD2)
    lbl = counter_label(idx, total)
    if lbl:
        rtl(d, (70, H - 150), lbl, font(30), MUTED, anchor="la")
    return img


def card_outro(bg):
    img = bg.copy()
    d = ImageDraw.Draw(img)
    paste_logo(img, 210, center=W // 2, top=310)
    f_o = font(66)
    rtl(d, (W // 2, 640), "الخبر من مصدره", f_o, GOLD2, anchor="ma")
    bb = d.textbbox((W // 2, 640), "الخبر من مصدره", font=f_o, anchor="ma", direction="rtl", language="ar")
    d.line([(W // 2 - 130, bb[3] + 30), (W // 2 + 130, bb[3] + 30)], fill=GOLD, width=4)
    rtl(d, (W // 2, 780), SITE, font(46), WHITE, anchor="ma")
    rtl(d, (W // 2, 860), "صدى الجمهورية — أخبار كل محافظات مصر", font(32), MUTED, anchor="ma")
    return img


def weight(p):
    return max(8, len((p.get("title", "") + " " + p.get("dek", "")).split()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--audio", required=True)
    ap.add_argument("--date", default=None)
    ap.add_argument("--out", required=True)
    ap.add_argument("--top", type=int, default=6)
    ap.add_argument("--before", default=None, help="ISO datetime: only posts published at or before this moment")
    ap.add_argument("--intro", type=float, default=3.2)
    ap.add_argument("--outro", type=float, default=4.0)
    ap.add_argument("--slot", default="", help="morning/noon/evening/night — اسم النشرة على الكارت الافتتاحي")
    ap.add_argument("--lead", default="", help="جزء من عنوان يتحط أول كارت (الخبر الأقرب للجمهور)")
    a = ap.parse_args()

    audio = Path(a.audio)
    if not audio.exists():
        sys.exit("audio not found: " + str(audio))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "default=nw=1:nk=1", str(audio)],
                               capture_output=True, text=True).stdout.strip())
    tz = datetime.timezone(datetime.timedelta(hours=2))
    when = datetime.datetime.fromisoformat(a.date).replace(tzinfo=tz) if a.date else datetime.datetime.now(tz)
    cut = datetime.datetime.fromisoformat(a.before).replace(tzinfo=tz) if a.before else None
    posts = [p for p in load_posts()
             if parse_dt(p["date"]).astimezone(tz).date() == when.date()
             and (cut is None or parse_dt(p["date"]).astimezone(tz) <= cut)][: a.top]
    if not posts:
        sys.exit("no posts for that date")
    if a.lead:
        idx = next((i for i, p in enumerate(posts) if a.lead in p["title"]), None)
        if idx is not None:
            posts.insert(0, posts.pop(idx))

    total_w = sum(weight(p) for p in posts)
    body = max(10.0, dur - a.intro - a.outro)
    intro_label = SLOT_LABELS.get(a.slot, "") if a.slot else ""
    segs = [(card_intro(bg := background(), when, intro_label), a.intro)]
    for i, p in enumerate(posts, 1):
        segs.append((card_item(bg, p, when, i, len(posts)), body * weight(p) / total_w))
    segs.append((card_outro(bg), a.outro))

    tmp = Path(tempfile.mkdtemp(prefix="bdvideo-"))
    n = 0
    # Frame budget comes from the real audio length, rounded UP so the picture is
    # never shorter than the voice (with -shortest a short video would clip the tail).
    bar_total = max(1, int(math.ceil(sum(s[1] for s in segs) * FPS)))
    acc = 0.0
    for seg_i, (img, sdur) in enumerate(segs):
        acc += sdur
        # The last segment must land exactly on the ceil'd frame budget, otherwise
        # rounding the final boundary can leave the video a frame short of the audio.
        is_last = seg_i == len(segs) - 1
        target = bar_total if is_last else min(bar_total, int(round(acc * FPS)))
        frames = max(1, target - n)
        for k in range(frames):
            fr = img.copy()
            d = ImageDraw.Draw(fr)
            prog = min(1.0, (n + 1) / bar_total)
            d.rectangle([0, H - 8, W, H], fill=(26, 26, 30))
            d.rectangle([0, H - 8, int(W * prog), H], fill=GOLD)
            fr.save(tmp / f"f{n:05d}.jpg", quality=90)
            n += 1
    print(f"frames: {n}  ({n / FPS:.1f}s)")

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-framerate", str(FPS), "-i", str(tmp / "f%05d.jpg"),
           "-i", str(audio),
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p",
           "-r", "30", "-c:a", "aac", "-b:a", "128k", "-shortest",
           "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    size = out.stat().st_size
    print(f"video: {out}  {size/1e6:.2f} MB  {dur:.1f}s")


if __name__ == "__main__":
    main()
