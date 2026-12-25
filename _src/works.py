#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قسم «أعمال صدى الجمهورية» — يولّد صفحات ثابتة من _src/content/works.json.

  python3 _src/works.py

الناتج: /works/ + /works/team/<id>/ + /works/program/<id>/ + /works/coverage/<id>/ + /works/interview/<id>/
هوية بصرية خاصة: أسود وذهبي، RTL، موبايل أولًا. لا يمسّ باقي الموقع.
"""
import html
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = HERE / "content" / "works.json"
OUT = ROOT / "works"
BASE = "https://sada-algomhuriya.github.io"

AR = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
          "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def esc(t):
    return html.escape(str(t or ""), quote=True)


def ar_date(iso):
    try:
        y, m, d = [int(x) for x in iso.split("-")]
        return f"{d} {MONTHS[m - 1]} {y}".translate(AR)
    except Exception:
        return esc(iso)


CSS = """
:root{--bg:#08080a;--bg2:#0f0f12;--card:#131317;--line:#26262c;--gold:#c9a227;--gold2:#e8c65c;--txt:#f2f2f4;--mut:#a9a9b2}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{background:radial-gradient(1200px 600px at 80% -10%,#1a1508 0%,transparent 60%),var(--bg);color:var(--txt);
font-family:Cairo,Tajawal,"Segoe UI",Tahoma,sans-serif;line-height:1.85;-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}
.wrap{max-width:1080px;margin:0 auto;padding:0 16px}
header.top{position:sticky;top:0;z-index:30;background:rgba(8,8,10,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.toprow{display:flex;align-items:center;justify-content:space-between;gap:12px;min-height:60px}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:17px}
.brand .dot{width:10px;height:10px;border-radius:50%;background:linear-gradient(135deg,var(--gold),var(--gold2));box-shadow:0 0 12px rgba(201,162,39,.7)}
.brand small{display:block;font-weight:500;font-size:11.5px;color:var(--mut);letter-spacing:.5px}
.back{font-size:13.5px;color:var(--gold2);border:1px solid var(--line);padding:7px 12px;border-radius:999px}
.back:hover{border-color:var(--gold);background:#161307}
nav.sec{display:flex;gap:6px;overflow-x:auto;padding:10px 0 12px;border-bottom:1px solid var(--line);scrollbar-width:none}
nav.sec::-webkit-scrollbar{display:none}
nav.sec a{white-space:nowrap;font-size:14px;padding:8px 14px;border-radius:999px;border:1px solid var(--line);color:#dcdce2}
nav.sec a.on{background:linear-gradient(135deg,var(--gold),var(--gold2));color:#120e02;border-color:transparent;font-weight:700}
nav.sec a:hover{border-color:var(--gold);color:var(--gold2)}
.hero{padding:34px 0 10px}
.hero h1{font-family:Tajawal,Cairo,sans-serif;font-size:clamp(26px,7vw,44px);margin:0 0 8px;line-height:1.3}
.hero h1 span{background:linear-gradient(135deg,var(--gold),var(--gold2));-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{margin:0;color:var(--mut);font-size:15px}
h2.sect{font-family:Tajawal,Cairo,sans-serif;font-size:20px;margin:34px 0 14px;display:flex;align-items:center;gap:10px}
h2.sect:before{content:"";width:22px;height:2px;background:linear-gradient(90deg,var(--gold),transparent)}
.grid{display:grid;gap:14px;grid-template-columns:1fr}
@media(min-width:640px){.grid{grid-template-columns:1fr 1fr}}
@media(min-width:980px){.grid.three{grid-template-columns:repeat(3,1fr)}}
.card{background:linear-gradient(180deg,var(--card),#0d0d10);border:1px solid var(--line);border-radius:16px;padding:16px;transition:.18s}
.card:hover{border-color:rgba(201,162,39,.55);transform:translateY(-2px);box-shadow:0 12px 30px rgba(0,0,0,.45)}
.ava{width:64px;height:64px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:22px;color:#120e02;
background:linear-gradient(135deg,var(--gold),var(--gold2));margin-bottom:10px}
.card h3{margin:0 0 4px;font-size:17px}
.card .role{color:var(--gold2);font-size:13px;margin:0 0 8px}
.card p{margin:0;color:var(--mut);font-size:14px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}
.chip{font-size:12.5px;border:1px solid var(--line);border-radius:999px;padding:5px 11px;color:#e7e7ea}
.chip:hover{border-color:var(--gold);color:var(--gold2)}
.tag{display:inline-block;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px;
background:rgba(201,162,39,.14);color:var(--gold2);border:1px solid rgba(201,162,39,.35)}
.tag.alt{background:rgba(120,160,255,.10);color:#a9c1ff;border-color:rgba(120,160,255,.3)}
.meta{color:var(--mut);font-size:13px;margin:6px 0 0}
.player{position:relative;width:100%;aspect-ratio:16/9;background:#000;border:1px solid var(--line);border-radius:14px;overflow:hidden}
.player iframe{position:absolute;inset:0;width:100%;height:100%;border:0}
.ep{display:flex;gap:14px;align-items:flex-start;padding:14px 0;border-bottom:1px solid var(--line)}
.ep:last-child{border-bottom:0}
.ep .num{flex:0 0 44px;height:44px;border-radius:12px;display:grid;place-items:center;font-weight:800;
background:#15140d;border:1px solid rgba(201,162,39,.4);color:var(--gold2)}
.ep h3{margin:0 0 3px;font-size:16px}
.ep p{margin:0;color:var(--mut);font-size:13.5px}
.crumb{color:var(--mut);font-size:13px;margin:18px 0 0}
.crumb a{color:var(--gold2)}
.photos{display:grid;grid-template-columns:repeat(2,1fr);gap:10px;margin-top:14px}
@media(min-width:700px){.photos{grid-template-columns:repeat(3,1fr)}}
.ph{aspect-ratio:4/3;border-radius:12px;border:1px solid var(--line);
background:linear-gradient(135deg,#171712,#0c0c0f);display:grid;place-items:center;color:#4b4b52;font-size:12.5px}
footer.bot{margin:44px 0 0;border-top:1px solid var(--line);padding:22px 0 40px;color:var(--mut);font-size:13px;text-align:center}
footer.bot a{color:var(--gold2)}
.btn{display:inline-block;margin-top:14px;padding:10px 18px;border-radius:999px;font-weight:700;font-size:14px;
background:linear-gradient(135deg,var(--gold),var(--gold2));color:#120e02}
"""

NAV = [("الفريق", "/works/"), ("تغطيات", "/works/#coverage"), ("لقاءات", "/works/#interviews")]


def shell(title, desc, path, body, active=None, section_meta=""):
    url = BASE + path
    navlinks = "".join(
        '<a href="%s"%s>%s</a>' % (href, ' class="on"' if name == active else '', esc(name))
        for name, href in NAV)
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="noindex,follow">
<meta name="theme-color" content="#08080a">
<meta property="og:site_name" content="أعمال صدى الجمهورية">
<meta property="og:locale" content="ar_EG">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&family=Tajawal:wght@500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
{section_meta}
</head>
<body>
<header class="top"><div class="wrap">
  <div class="toprow">
    <a class="brand" href="/works/"><span class="dot"></span><span>أعمال صدى الجمهورية<small>فريق · برامج · تغطيات · لقاءات</small></span></a>
    <a class="back" href="/">الموقع الرئيسي</a>
  </div>
  <nav class="sec">{navlinks}</nav>
</div></header>
<main class="wrap">
{body}
</main>
<footer class="bot">
  <div>أعمال صدى الجمهورية — قسم تابع لموقع <a href="/">صدى الجمهورية</a></div>
  <div style="margin-top:6px">كل الفيديوهات تُعرض من يوتيوب ولا تُرفع على الموقع.</div>
</footer>
</body>
</html>
"""


def initials(name):
    parts = [p for p in name.split() if p and p[0] not in "—ـ"]
    return (parts[0][0] if parts else "ص")


def build():
    d = json.loads(DATA.read_text(encoding="utf-8"))
    people = {p["id"]: p for p in d["people"]}
    programs = {p["id"]: p for p in d["programs"]}
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    # ---------- landing ----------
    ppl_cards = ""
    for p in d["people"]:
        progs = "".join(
            f'<a class="chip" href="/works/program/{pid}/">{esc(programs[pid]["title"])}</a>'
            for pid in p.get("programs", []) if pid in programs)
        count = sum(len(programs[pid].get("episodes", [])) for pid in p.get("programs", []) if pid in programs)
        ppl_cards += f"""<div class="card">
  <div class="ava">{esc(initials(p['name']))}</div>
  <h3><a href="/works/team/{esc(p['id'])}/">{esc(p['name'])}</a></h3>
  <p class="role">{esc(p.get('role',''))}</p>
  <p>{esc(p.get('bio',''))}</p>
  <p class="meta">عدد الأعمال: {str(count).translate(AR)} · البرامج: {str(len(p.get('programs',[]))).translate(AR)}</p>
  <div class="chips">{progs}</div>
  <a class="btn" href="/works/team/{esc(p['id'])}/">صفحة الشخص</a>
</div>"""

    cov_cards = ""
    for c in d["coverage"]:
        tagcls = "tag" if c.get("tag") == "من إنتاجنا" else "tag alt"
        cov_cards += f"""<div class="card">
  <span class="{tagcls}">{esc(c.get('tag',''))}</span>
  <h3 style="margin-top:10px"><a href="/works/coverage/{esc(c['id'])}/">{esc(c['title'])}</a></h3>
  <p class="meta">{ar_date(c.get('date',''))} · {esc(c.get('place',''))}</p>
  <p style="margin-top:8px">{esc(c.get('desc',''))}</p>
  <a class="btn" href="/works/coverage/{esc(c['id'])}/">صفحة التغطية</a>
</div>"""

    int_cards = ""
    for it in d["interviews"]:
        int_cards += f"""<div class="card">
  <h3><a href="/works/interview/{esc(it['id'])}/">{esc(it['person'])}</a></h3>
  <p class="role">{esc(it.get('role',''))}</p>
  <p class="meta">{ar_date(it.get('date',''))}</p>
  <p style="margin-top:8px">{esc(it.get('desc',''))}</p>
  <a class="btn" href="/works/interview/{esc(it['id'])}/">صفحة اللقاء</a>
</div>"""

    body = f"""<section class="hero">
  <h1>أعمال <span>صدى الجمهورية</span></h1>
  <p>فريقنا، وبرامجه، وتغطياتنا الميدانية، ولقاءاتنا — في مكان واحد.</p>
</section>

<h2 class="sect">الفريق</h2>
<div class="grid">{ppl_cards}</div>

<h2 class="sect" id="coverage">تغطيات</h2>
<div class="grid">{cov_cards}</div>

<h2 class="sect" id="interviews">لقاءات</h2>
<div class="grid">{int_cards}</div>
"""
    (OUT / "index.html").write_text(shell(
        "أعمال صدى الجمهورية — الفريق والبرامج والتغطيات واللقاءات",
        "قسم أعمال صدى الجمهورية: فريق التحرير والإعداد، والبرامج وحلقاتها، والتغطيات الميدانية، واللقاءات مع المسؤولين.",
        "/works/", body, active="الفريق"), encoding="utf-8")

    # ---------- person ----------
    for p in d["people"]:
        rows = ""
        for pid in p.get("programs", []):
            pr = programs.get(pid)
            if not pr:
                continue
            rows += f"""<div class="card" style="margin-bottom:12px">
  <h3><a href="/works/program/{esc(pid)}/">{esc(pr['title'])}</a></h3>
  <p>{esc(pr.get('desc',''))}</p>
  <p class="meta">عدد الحلقات: {str(len(pr.get('episodes',[]))).translate(AR)}</p>
  <a class="btn" href="/works/program/{esc(pid)}/">صفحة البرنامج</a>
</div>"""
        body = f"""<p class="crumb"><a href="/works/">أعمال صدى الجمهورية</a> ← {esc(p['name'])}</p>
<section class="hero">
  <div class="ava" style="width:80px;height:80px;font-size:28px">{esc(initials(p['name']))}</div>
  <h1>{esc(p['name'])}</h1>
  <p>{esc(p.get('role',''))} — {esc(p.get('bio',''))}</p>
</section>
<h2 class="sect">البرامج</h2>
{rows}"""
        dest = OUT / "team" / p["id"]
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(shell(
            f"{p['name']} — أعمال صدى الجمهورية",
            f"صفحة {p['name']} ({p.get('role','')}) في أعمال صدى الجمهورية: برامجه وحلقاته.",
            f"/works/team/{p['id']}/", body, active="الفريق"), encoding="utf-8")

    # ---------- program ----------
    for pr in d["programs"]:
        eps = ""
        for e in pr.get("episodes", []):
            eps += f"""<div class="ep">
  <div class="num">{str(e['n']).translate(AR)}</div>
  <div>
    <h3>{esc(e['title'])}</h3>
    <p class="meta">{ar_date(e.get('date',''))}</p>
    <p>{esc(e.get('desc',''))}</p>
    <p style="margin-top:8px"><a class="chip" href="https://www.youtube.com/watch?v={esc(e.get('youtube',''))}" target="_blank" rel="noopener">مشاهدة على يوتيوب</a></p>
  </div>
</div>"""
        first = (pr.get("episodes") or [{}])[0]
        player = ""
        if first.get("youtube"):
            player = f"""<div class="player"><iframe src="https://www.youtube-nocookie.com/embed/{esc(first['youtube'])}" title="{esc(first['title'])}" loading="lazy" allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture" allowfullscreen></iframe></div>"""
        host = people.get(pr.get("host", ""), {})
        hostlink = f'<p class="meta">تقديم: <a href="/works/team/{esc(host["id"])}/" style="color:var(--gold2)">{esc(host["name"])}</a></p>' if host else ""
        body = f"""<p class="crumb"><a href="/works/">أعمال صدى الجمهورية</a> ← {esc(pr['title'])}</p>
<section class="hero">
  <h1>{esc(pr['title'])}</h1>
  <p>{esc(pr.get('desc',''))}</p>
  {hostlink}
</section>
{player}
<h2 class="sect">الحلقات ({str(len(pr.get('episodes',[]))).translate(AR)})</h2>
{eps}"""
        dest = OUT / "program" / pr["id"]
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(shell(
            f"{pr['title']} — أعمال صدى الجمهورية",
            f"{pr.get('desc','')} — حلقات البرنامج بالترتيب مع روابط المشاهدة.",
            f"/works/program/{pr['id']}/", body, active="الفريق"), encoding="utf-8")

    # ---------- coverage ----------
    for c in d["coverage"]:
        tagcls = "tag" if c.get("tag") == "من إنتاجنا" else "tag alt"
        photos = "".join('<div class="ph">صورة نموذجية</div>' for _ in range(3))
        body = f"""<p class="crumb"><a href="/works/">أعمال صدى الجمهورية</a> ← تغطيات ← {esc(c['title'])}</p>
<section class="hero">
  <span class="{tagcls}">{esc(c.get('tag',''))}</span>
  <h1>{esc(c['title'])}</h1>
  <p class="meta">التاريخ: {ar_date(c.get('date',''))} · المكان: {esc(c.get('place',''))}</p>
  <p>{esc(c.get('desc',''))}</p>
</section>
<div class="player"><iframe src="https://www.youtube-nocookie.com/embed/{esc(c.get('youtube',''))}" title="{esc(c['title'])}" loading="lazy" allowfullscreen></iframe></div>
<h2 class="sect">صور من التغطية</h2>
<div class="photos">{photos}</div>"""
        dest = OUT / "coverage" / c["id"]
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(shell(
            f"{c['title']} — تغطية | أعمال صدى الجمهورية",
            f"{c.get('desc','')} — تغطية {c.get('tag','')} بتاريخ {ar_date(c.get('date',''))} في {c.get('place','')}.",
            f"/works/coverage/{c['id']}/", body, active="تغطيات"), encoding="utf-8")

    # ---------- interview ----------
    for it in d["interviews"]:
        body = f"""<p class="crumb"><a href="/works/">أعمال صدى الجمهورية</a> ← لقاءات ← {esc(it['person'])}</p>
<section class="hero">
  <h1>{esc(it['person'])}</h1>
  <p class="role" style="color:var(--gold2)">{esc(it.get('role',''))}</p>
  <p class="meta">تاريخ اللقاء: {ar_date(it.get('date',''))}</p>
  <p>{esc(it.get('desc',''))}</p>
</section>
<div class="player"><iframe src="https://www.youtube-nocookie.com/embed/{esc(it.get('youtube',''))}" title="{esc(it['person'])}" loading="lazy" allowfullscreen></iframe></div>
<p style="margin-top:16px"><a class="chip" href="https://www.youtube.com/watch?v={esc(it.get('youtube',''))}" target="_blank" rel="noopener">مشاهدة اللقاء على يوتيوب</a></p>"""
        dest = OUT / "interview" / it["id"]
        dest.mkdir(parents=True, exist_ok=True)
        (dest / "index.html").write_text(shell(
            f"لقاء {it['person']} — أعمال صدى الجمهورية",
            f"لقاء مع {it['person']} ({it.get('role','')}) بتاريخ {ar_date(it.get('date',''))}.",
            f"/works/interview/{it['id']}/", body, active="لقاءات"), encoding="utf-8")

    n = sum(1 for _ in OUT.rglob("index.html"))
    print(f"works: {n} pages → {OUT}")


if __name__ == "__main__":
    build()
