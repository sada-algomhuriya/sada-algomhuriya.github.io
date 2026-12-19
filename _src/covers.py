# -*- coding: utf-8 -*-
"""Generate branded 1200x675 cover images for articles."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_VF = HERE / "fonts" / "Cairo-VF.ttf"

INK = (13, 27, 42)
INK2 = (24, 46, 69)
RED = (165, 18, 26)
GOLD = (200, 168, 92)
WHITE = (255, 255, 255)
MUTED = (176, 191, 208)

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
    d.text((w-60, 40), _shape("صدى الجمهورية"), font=_font("Bold", 36), fill=GOLD, anchor="ra")
    if date_str:
        d.text((60, 48), _shape(date_str), font=_font("Regular", 22), fill=MUTED, anchor="la")
    y = 120
    if section:
        fc = _font("SemiBold", 23)
        label = _shape(section)
        tw = d.textlength(label, font=fc)
        d.rounded_rectangle([w-60-tw-34, y, w-60, y+44], radius=2, fill=RED)
        d.text((w-60-tw-17, y+7), label, font=fc, fill=WHITE, anchor="la")
        y += 70
    max_w = w - 120 - 14
    if with_title:
        size = 64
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
            d.text((w-60, start_y + i*line_h), _shape(line), font=ft, fill=WHITE, anchor="ra")
    else:
        big = gov or "مصر"
        size = 104
        while size > 48:
            fb = _font("Bold", size)
            if d.textlength(_shape(big), font=fb) <= max_w:
                break
            size -= 6
        d.text((w-60, h//2 - 46), _shape(big), font=_font("Bold", size), fill=WHITE, anchor="ra")
        d.rectangle([w-60-120, h//2 + 40, w-60, h//2 + 46], fill=RED)
        d.text((w-60, h//2 + 66), _shape("أخبار المحافظات"), font=_font("SemiBold", 26), fill=MUTED, anchor="ra")
    bottom = " · ".join([x for x in [gov, "صدى الجمهورية"] if x])
    d.text((w-60, h-54), _shape(bottom), font=_font("SemiBold", 23), fill=MUTED, anchor="ra")
    d.rectangle([w-60-84, h-60, w-60, h-56], fill=RED)
    img.save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
    return out_path

def make_logo(out_path, size=512):
    img = Image.new("RGB", (size, size), INK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size, 12], fill=RED)
    d.rectangle([0, size-12, size, size], fill=RED)
    d.text((size//2, size//2 - int(size*0.10)), _shape("صدى"), font=_font("Bold", int(size*0.42)), fill=WHITE, anchor="mm")
    d.text((size//2, size//2 + int(size*0.22)), _shape("الجمهورية"), font=_font("Bold", int(size*0.26)), fill=GOLD, anchor="mm")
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
