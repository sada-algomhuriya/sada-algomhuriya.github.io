# -*- coding: utf-8 -*-
"""Generate branded 1200x675 cover images for articles."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_VF = HERE / "fonts" / "Cairo-VF.ttf"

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
    for x in range(-h, w, 52):
        d.line([(x, h), (x + h, 0)], fill=(255, 255, 255), width=1)
    d.rectangle([w-14, 0, w, h], fill=RED)
    _right(d, w-60, 38, "صدى الجمهورية", _font("Bold", 36), GOLD)
    if date_str:
        d.text((60, 48), _shape(date_str), font=_font("Regular", 22), fill=MUTED)
    y = 116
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
    _right(d, w-60, h-58, " · ".join([x for x in [gov, "صدى الجمهورية"] if x]), _font("SemiBold", 22), MUTED)
    d.rectangle([w-60-84, h-86, w-60, h-82], fill=RED)
    img.save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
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
