#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة «نور»: مركز تحميل (أعداد + نشرات) — لا تُفهرس ولا تُربط من الموقع.

قاعدة ثابتة: الصفحة دي بتعرض ملفات منشورة للعامة بس (أعداد الموقع ونشراته).
المفتاح في اللينك إخفاء بصري مش حماية، فأي حاجة خاصة متتحطش هنا
من غير طريقة حماية حقيقية وبعد موافقة المستخدم.


تُبنى تلقائيًا مع كل rebuild، وتتحدث مع كل عدد جديد.
الرابط: https://sada-algomhuriya.github.io/nour/?k=<KEY>
"""
import datetime
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = ROOT / "nour" / "index.html"
KEY = "nour7x4q"

MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
          "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]
AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")


def ar_n(x):
    return str(x).translate(AR)


def ar_date(ds):
    try:
        d = datetime.date.fromisoformat(ds)
    except Exception:
        return ds
    return f"{DAYS[d.weekday()]} {ar_n(d.day)} {MONTHS[d.month - 1]} {ar_n(d.year)}"


def ar_time(hm):
    h, m = int(hm[:2]), int(hm[2:])
    suffix = "صباحًا" if h < 12 else "ظهرًا" if h < 16 else "مساءً" if h < 21 else "ليلًا"
    h12 = h if 1 <= h <= 12 else (h - 12 if h > 12 else 12)
    return f"{ar_n(h12)}:{ar_n(f'{m:02d}')} {suffix}"


def slot_name(hm):
    h = int(hm[:2])
    return "نشرة الصبح" if h < 11 else "نشرة الظهر" if h < 16 else "نشرة المساء" if h < 21 else "آخر اليوم"


def issues():
    """كل الأعداد المنشورة (الأحدث أولًا) اللي ليها PDF موجود فعلًا."""
    try:
        reg = json.loads((HERE / "content" / "issues.json").read_text(encoding="utf-8"))
    except Exception:
        reg = {}
    out = []
    for ds, no in reg.items():
        pdf = ROOT / "assets" / "issues" / f"{ds}.pdf"
        if pdf.exists() and pdf.stat().st_size > 0:
            out.append({"date": ds, "no": no, "pdf": f"/assets/issues/{ds}.pdf",
                        "page": f"/issue/{ds}/"})
    out.sort(key=lambda r: r["date"], reverse=True)
    return out


def bulletins():
    """كل النشرات (فيديو وصوت) من مجلد assets/bulletin، الأحدث أولًا."""
    bdir = ROOT / "assets" / "bulletin"
    found = {}
    if bdir.exists():
        for f in sorted(bdir.iterdir()):
            m = re.match(r"^(\d{4}-\d{2}-\d{2})-(\d{4})\.(mp4|mp3)$", f.name)
            if not m or f.stat().st_size == 0:
                continue
            found.setdefault((m.group(1), m.group(2)), {})[m.group(3)] = f"/assets/bulletin/{f.name}"
    out = []
    for (ds, hm), v in found.items():
        out.append({"date": ds, "time": hm, "slot": slot_name(hm),
                    "video": v.get("mp4"), "audio": v.get("mp3")})
    out.sort(key=lambda r: (r["date"], r["time"]), reverse=True)
    return out


CSS = """
:root{--bg:#070b14;--card:#111c31;--card2:#0d1626;--ink:#ffffff;--muted:#b9c6dd;
--gold:#ffd166;--gold-ink:#1a1204;--blue:#7fb2ff;--line:#22304a}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--ink)}
body{font-family:"Noto Naskh Arabic","Amiri","Segoe UI",Tahoma,Arial,sans-serif;
font-size:22px;line-height:1.7;-webkit-text-size-adjust:100%}
.wrap{max-width:760px;margin:0 auto;padding:22px 18px 60px}
header.top{text-align:center;padding:18px 0 10px}
.logo{font-size:64px;font-weight:800;color:var(--gold);letter-spacing:.02em;line-height:1.1}
.tag{font-size:22px;color:var(--muted);margin:6px 0 0}
h2.sec{font-size:32px;margin:38px 0 14px;padding-bottom:10px;border-bottom:3px solid var(--line)}
h2.sec span{color:var(--gold)}
.card{background:var(--card);border:2px solid var(--line);border-radius:18px;padding:20px;margin:0 0 16px}
.card.today{border-color:var(--gold);background:var(--card2)}
.date{font-size:30px;font-weight:800}
.num{font-size:22px;color:var(--muted);margin:4px 0 16px}
.btn{display:block;text-align:center;text-decoration:none;font-weight:800;font-size:27px;
min-height:78px;line-height:78px;border-radius:14px;margin:10px 0 0;border:2px solid transparent}
.btn.primary{background:var(--gold);color:var(--gold-ink)}
.btn.ghost{background:transparent;color:var(--blue);border-color:var(--blue)}
.btn:active{transform:scale(.99)}
.row{display:flex;gap:12px;flex-wrap:wrap}
.row .btn{flex:1 1 220px;margin-top:8px}
.meta{font-size:20px;color:var(--muted)}
.meta b{color:var(--ink);font-size:22px}
.empty{color:var(--muted);font-size:20px}
footer.f{color:var(--muted);font-size:18px;text-align:center;margin-top:44px;border-top:2px solid var(--line);padding-top:18px}
#gate{display:none;text-align:center;padding:60px 10px}
#gate .logo{font-size:52px}
@media(max-width:420px){.logo{font-size:52px}h2.sec{font-size:27px}.date{font-size:26px}
.btn{font-size:24px;min-height:72px;line-height:72px}body{font-size:21px}}
"""


def card_issue(it, today=False):
    return (f'<div class="card{" today" if today else ""}">'
            f'<div class="date">{ar_date(it["date"])}</div>'
            f'<div class="num">العدد رقم {ar_n(it["no"])}</div>'
            f'<a class="btn primary" href="{it["pdf"]}" download>تحميل العدد PDF</a>'
            f'<a class="btn ghost" href="{it["page"]}">قراءة العدد على الموقع</a>'
            f'</div>')


def card_bulletin(b):
    btns = ""
    if b["video"]:
        btns += f'<a class="btn primary" href="{b["video"]}" download>تحميل الفيديو</a>'
    if b["audio"]:
        btns += f'<a class="btn ghost" href="{b["audio"]}" download>تحميل الصوت</a>'
    if not btns:
        return ""
    return (f'<div class="card"><div class="date">{b["slot"]}</div>'
            f'<div class="meta"><b>{ar_date(b["date"])}</b> — {ar_time(b["time"])}</div>'
            f'<div class="row">{btns}</div></div>')


def build():
    iss = issues()
    bul = bulletins()
    today = iss[0] if iss else None
    rest = iss[1:]

    parts = [
        '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        '<meta name="robots" content="noindex,nofollow,noarchive,noimageindex">',
        '<meta name="googlebot" content="noindex,nofollow">',
        '<meta name="referrer" content="no-referrer">',
        '<meta name="theme-color" content="#070b14">',
        '<title>نور</title>',
        f'<style>{CSS}</style></head><body><div class="wrap">',
        '<div id="gate"><div class="logo">نور</div>'
        '<p class="tag">الصفحة دي خاصة. افتحها من اللينك اللي وصلك.</p></div>',
        '<div id="app" hidden>',
        '<header class="top"><div class="logo">نور</div>'
        '<p class="tag">مركز تحميل الأعداد والنشرات</p></header>',
    ]

    parts.append('<h2 class="sec">عدد <span>اليوم</span></h2>')
    parts.append(card_issue(today, True) if today else '<p class="empty">مفيش عدد منشور لحد الآن.</p>')

    parts.append('<h2 class="sec">أرشيف <span>الأعداد</span></h2>')
    if rest:
        parts.extend(card_issue(it) for it in rest)
    else:
        parts.append('<p class="empty">لسه مفيش أعداد قديمة. كل عدد جديد بيظهر هنا لوحده.</p>')

    parts.append('<h2 class="sec">النشرات <span>بالصوت والفيديو</span></h2>')
    if bul:
        parts.extend(card_bulletin(b) for b in bul[:8])
    else:
        parts.append('<p class="empty">لسه مفيش نشرات مرفوعة.</p>')

    parts.append('<footer class="f">صدى الجمهورية — صفحة خاصة، مش بتظهر في جوجل ومش مربوطة من الموقع.</footer>')
    parts.append('</div></div>')
    parts.append(
        '<script>(function(){var K="' + KEY + '";'
        'var k=new URLSearchParams(location.search).get("k");'
        'if(k===K){document.getElementById("app").hidden=false;'
        'document.getElementById("gate").style.display="none";}'
        'else{document.getElementById("gate").style.display="block";}})();</script>')
    parts.append('</body></html>')

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(parts), encoding="utf-8")
    return {"issues": len(iss), "bulletins": len(bul)}


if __name__ == "__main__":
    print(build())
