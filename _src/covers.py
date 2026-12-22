# -*- coding: utf-8 -*-
"""Generate branded 1200x675 cover images for articles."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
FONT_VF = HERE / "fonts" / "Cairo-VF.ttf"
LOGO_MARK = HERE.parent / "assets" / "logo-mark.png"

_MARK = None

def _mark(height):
    global _MARK
    if _MARK is None:
        _MARK = Image.open(LOGO_MARK).convert("RGBA")
    h = int(height)
    w = int(_MARK.width * h / _MARK.height)
    return _MARK.resize((w, h), Image.LANCZOS)

def _paste_mark(img, x_right, y_top, height):
    m = _mark(height)
    img.paste(m, (x_right - m.width, y_top), m)
    return m

INK = (8, 8, 9)
INK2 = (20, 20, 22)
RED = (201, 162, 39)
GOLD = (214, 178, 62)
WHITE = (255, 255, 255)
MUTED = (170, 170, 178)
DARK = (10, 10, 11)

try:
    from PIL import features
    _RAQM = features.check("raqm")
except Exception:
    _RAQM = False

if not _RAQM:
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        def _shape(t):
            return get_display(arabic_reshaper.reshape(t))
    except Exception:
        def _shape(t):
            return t
else:
    def _shape(t):
        return t

def _font(weight, size):
    f = ImageFont.truetype(str(FONT_VF), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f

def _wrap(draw, text, font, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(_shape(t), font=font) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def _right(d, x_right, y, text, font, fill):
    t = _shape(text)
    tw = d.textlength(t, font=font)
    d.text((x_right - tw, y), t, font=font, fill=fill)
    return tw

def make_cover(out_path, title, gov="", section="", date_str="", w=1200, h=675, with_title=False):
    img = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=(
            int(INK[0] + (INK2[0]-INK[0])*t),
            int(INK[1] + (INK2[1]-INK[1])*t),
            int(INK[2] + (INK2[2]-INK[2])*t)))
    # soft gold glow (top-right) for a premium, intentional surface
    glow = Image.new("L", (w, h), 0)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([w-620, -360, w+240, 500], fill=54)
    gd.ellipse([w-300, -180, w+120, 240], fill=46)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    img = Image.composite(Image.new("RGB", (w, h), GOLD), img, glow)
    d = ImageDraw.Draw(img)
    # fine gold hairlines
    d.line([(w*0.30, h*0.80), (w-60, h*0.80)], fill=(120, 96, 26), width=1)
    d.line([(w*0.52, h*0.845), (w-60, h*0.845)], fill=(78, 62, 18), width=1)
    d.rectangle([w-10, 0, w, h], fill=RED)
    _paste_mark(img, w-52, 26, 76)
    d = ImageDraw.Draw(img)
    if date_str:
        d.text((60, 48), _shape(date_str), font=_font("Regular", 22), fill=MUTED)
    y = 118
    if section:
        fc = _font("SemiBold", 23)
        tw = d.textlength(_shape(section), font=fc)
        d.rounded_rectangle([w-60-tw-34, y, w-60, y+44], radius=2, fill=RED)
        d.text((w-60-tw-17, y+7), _shape(section), font=fc, fill=DARK)
        y += 70
    max_w = w - 120 - 14
    if with_title:
        size = 62
        while size > 32:
            ft = _font("Bold", size)
            if len(_wrap(d, title, ft, max_w)) <= 4:
                break
            size -= 4
        ft = _font("Bold", size)
        lines = _wrap(d, title, ft, max_w)[:5]
        line_h = int(size * 1.5)
        total = line_h * len(lines)
        start_y = y + max(0, (h - y - 110 - total) // 2)
        for i, line in enumerate(lines):
            _right(d, w-60, start_y + i*line_h, line, ft, WHITE)
    else:
        big = gov or "مصر"
        size = 92
        while size > 40:
            fb = _font("Bold", size)
            if d.textlength(_shape(big), font=fb) <= max_w:
                break
            size -= 6
        fb = _font("Bold", size)
        _right(d, w-60, h//2 - 135, big, fb, WHITE)
        d.rectangle([w-60-120, h//2 + 30, w-60, h//2 + 36], fill=RED)
        _right(d, w-60, h//2 + 50, "أخبار المحافظات", _font("SemiBold", 26), MUTED)
    _right(d, w-60, h-56, gov or "", _font("SemiBold", 22), MUTED)
    d.rectangle([w-60-84, h-86, w-60, h-82], fill=RED)
    img.save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
    return out_path


def _crop_cover(img, w, h):
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = int((nh - h) * 0.35)
    return img.crop((left, top, left + w, top + h))

def photo_crop(out_path, src_path, w, h, focus=0.35):
    """قص حقيقي لصورة فوتوغرافية (cover crop) — من غير بلوكات مموّهة ولا شريط فاضي."""
    img = Image.open(src_path).convert("RGB")
    sw, sh = img.size
    scale = max(w / sw, h / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    img = img.resize((nw, nh), Image.LANCZOS)
    left = (nw - w) // 2
    top = int((nh - h) * focus)
    img.crop((left, top, left + w, top + h)).save(out_path, quality=88, optimize=True)


def make_card(out_path, photo_path, title, gov="", section="", date_str="", w=1200, h=630):
    """Facebook card: the item's own photo with a scrim, headline and house branding."""
    photo = Image.open(photo_path).convert("RGB")
    img = _crop_cover(photo, w, h)
    # dark scrim, strongest at the bottom
    scrim = Image.new("RGB", (w, h), (0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    for y in range(h):
        t = max(0.0, (y - h * 0.18) / (h * 0.82))
        md.line([(0, y), (w, y)], fill=int(235 * (t ** 1.25)))
    img = Image.composite(scrim, img, mask)
    d = ImageDraw.Draw(img)
    d.rectangle([w-12, 0, w, h], fill=GOLD)
    _paste_mark(img, w-38, 18, 64)
    d = ImageDraw.Draw(img)
    if date_str:
        d.text((46, 32), _shape(date_str), font=_font("Regular", 19), fill=(215, 215, 220))
    if section:
        fc = _font("SemiBold", 20)
        tw = d.textlength(_shape(section), font=fc)
        d.rounded_rectangle([w-46-tw-28, 86, w-46, 86+38], radius=2, fill=GOLD)
        d.text((w-46-tw-14, 92), _shape(section), font=fc, fill=DARK)
    max_w = w - 92
    size = 56
    while size > 30:
        ft = _font("Bold", size)
        if len(_wrap(d, title, ft, max_w)) <= 3:
            break
        size -= 3
    ft = _font("Bold", size)
    lines = _wrap(d, title, ft, max_w)[:3]
    line_h = int(size * 1.42)
    total = line_h * len(lines)
    start_y = h - 78 - total
    for i, line in enumerate(lines):
        _right(d, w-46, start_y + i*line_h, line, ft, WHITE)
    if gov:
        _right(d, w-46, h-40, gov, _font("SemiBold", 20), GOLD)
    img.save(out_path, "JPEG", quality=87, optimize=True, progressive=True)
    return out_path

def make_logo(out_path, size=512):
    img = Image.new("RGB", (size, size), INK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size, 10], fill=GOLD)
    d.rectangle([0, size-10, size, size], fill=GOLD)
    f1 = _font("Bold", int(size*0.40))
    t1 = _shape("صدى")
    w1 = d.textlength(t1, font=f1)
    d.text(((size-w1)/2, size*0.16), t1, font=f1, fill=WHITE)
    f2 = _font("Bold", int(size*0.24))
    t2 = _shape("الجمهورية")
    w2 = d.textlength(t2, font=f2)
    d.text(((size-w2)/2, size*0.62), t2, font=f2, fill=GOLD)
    img.save(out_path, "PNG")
    return out_path

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--title", default="صدى الجمهورية")
    ap.add_argument("--gov", default="")
    ap.add_argument("--section", default="أخبار المحافظات")
    ap.add_argument("--date", default="")
    a = ap.parse_args()
    print(make_cover(a.out, a.title, a.gov, a.section, a.date))


def frame_poster(out_path, src_path, w=1200, h=675):
    """Place a supplied poster whole in a wide frame: blurred, darkened sides, gold hairline."""
    from PIL import ImageFilter
    poster = Image.open(src_path).convert("RGB")
    bg = _crop_cover(poster, w, h).filter(ImageFilter.GaussianBlur(28))
    bg = Image.eval(bg, lambda v: int(v * 0.42))
    ph = h - 40
    pw = int(round(poster.width * ph / poster.height))
    if pw > w - 80:
        pw = w - 80
        ph = int(round(poster.height * pw / poster.width))
    small = poster.resize((pw, ph), Image.LANCZOS)
    bg.paste(small, ((w - pw) // 2, (h - ph) // 2))
    d = ImageDraw.Draw(bg)
    x0, y0 = (w - pw) // 2, (h - ph) // 2
    d.rectangle([x0, y0, x0 + pw - 1, y0 + ph - 1], outline=GOLD, width=2)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    bg.save(out_path, "JPEG", quality=90, optimize=True, progressive=True)
    return out_path
