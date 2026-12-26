#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site builder for صدى الجمهورية. Stdlib only."""
import json, re, html, shutil, datetime, unicodedata
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import data as D

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
CONTENT = SRC / "content" / "posts.json"
BASE = D.BASE_URL

AR_DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
MONTHS = ["يناير","فبراير","مارس","أبريل","مايو","يونيو","يوليو","أغسطس","سبتمبر","أكتوبر","نوفمبر","ديسمبر"]
WEEKDAYS = ["الاثنين","الثلاثاء","الأربعاء","الخميس","الجمعة","السبت","الأحد"]

def ar_num(s):
    return str(s).translate(AR_DIGITS)

def ar_date(dt):
    return f"{WEEKDAYS[dt.weekday()]} {ar_num(dt.day)} {MONTHS[dt.month-1]} {ar_num(dt.year)}"

def ar_time(dt):
    h = dt.hour % 12 or 12
    suffix = "ص" if dt.hour < 12 else "م"
    return f"{ar_num(h)}:{ar_num(f'{dt.minute:02d}')} {suffix}"

def esc(s):
    return html.escape(s or "", quote=True)

def parse_dt(s):
    dt = datetime.datetime.fromisoformat(s)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=2)))
    return dt

# ---------- markdown-lite ----------
def inline(t):
    t = esc(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener nofollow">\1</a>', t)
    return t

def render_body(paras):
    out, mode, buf = [], None, []
    def flush():
        nonlocal buf, mode
        if not buf:
            mode = None
            return
        if mode == "ul":
            out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in buf) + "</ul>")
        elif mode == "ol":
            out.append("<ol>" + "".join(f"<li>{inline(x)}</li>" for x in buf) + "</ol>")
        elif mode == "quote":
            out.append("<blockquote>" + "".join(f"<p>{inline(x)}</p>" for x in buf) + "</blockquote>")
        buf = []
        mode = None
    for raw in paras:
        line = raw.strip()
        if not line:
            flush(); continue
        if line.startswith("::"):
            tag, _, src = line.partition(" ")
            src = src.strip()
            if tag == "::صوت" and src:
                flush()
                out.append('<audio controls preload="none" style="width:100%;margin:14px 0" src="' + esc(src) + '"></audio>')
                out.append('<p class="media-dl"><a href="' + esc(src) + '" target="_blank" rel="noopener">تحميل ملف الصوت (mp3)</a></p>')
                continue
            if tag == "::فيديو" and src:
                flush()
                out.append('<video controls preload="none" playsinline style="width:100%;max-width:560px;display:block;margin:14px auto;background:#000;border-radius:6px" src="' + esc(src) + '"></video>')
                out.append('<p class="media-dl"><a href="' + esc(src) + '" target="_blank" rel="noopener">تحميل الفيديو (mp4)</a></p>')
                continue
        if line.startswith("- ") or line.startswith("* "):
            if mode != "ul": flush(); mode = "ul"
            buf.append(line[2:].strip()); continue
        if re.match(r"^\d+[.)]\s+", line):
            if mode != "ol": flush(); mode = "ol"
            buf.append(re.sub(r"^\d+[.)]\s+", "", line)); continue
        if line.startswith(">"):
            if mode != "quote": flush(); mode = "quote"
            buf.append(line.lstrip("> ").strip()); continue
        flush()
        if line.startswith("### "):
            out.append(f"<h3>{inline(line[4:])}</h3>")
        elif line.startswith("## "):
            out.append(f"<h2>{inline(line[3:])}</h2>")
        elif line.startswith("# "):
            out.append(f"<h2>{inline(line[2:])}</h2>")
        else:
            out.append(f"<p>{inline(line)}</p>")
    flush()
    return "\n".join(out)

def plain(text):
    t = re.sub(r"[*_#>`\[\]]", "", text or "")
    t = re.sub(r"\((https?://[^)]+)\)", "", t)
    return re.sub(r"\s+", " ", t).strip()

# ---------- css ----------
CSS = """
:root{
  --bg:#0a0a0b; --panel:#121214; --panel2:#17171a; --line:#2b2b30;
  --text:#ededed; --muted:#a0a0a8; --gold:#c9a227; --gold2:#e6c568; --gold-dim:#8a6f1f;
  --wrap:1180px;
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--text);
  font-family:"Cairo","Segoe UI",Tahoma,"Noto Naskh Arabic",system-ui,sans-serif;
  font-size:17px;line-height:1.85;text-rendering:optimizeLegibility}
img{max-width:100%;display:block}
a{color:inherit;text-decoration:none}
a:hover{color:var(--gold2)}
.wrap{max-width:var(--wrap);margin:0 auto;padding:0 18px}
.topbar{background:#000;color:var(--gold);font-size:13px;border-bottom:1px solid var(--line)}
.topbar .wrap{display:flex;justify-content:space-between;gap:12px;align-items:center;min-height:38px;flex-wrap:wrap}
.topbar .brandline{color:var(--gold2);letter-spacing:.04em}
.masthead{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px 0 10px;border-bottom:2px solid var(--gold)}
.brand img{height:72px;width:auto}
.brand{display:flex;flex-direction:column;gap:3px}
.brand .ar{font-family:"Tajawal","Cairo",serif;font-size:36px;font-weight:800;line-height:1.15;color:#fff}
.brand .ar b{color:var(--gold);font-weight:800}
.brand .en{font-size:10.5px;letter-spacing:.24em;color:var(--muted);text-transform:uppercase}
.brand-cover{display:none}
.brand-side{text-align:left;font-size:12.5px;color:var(--muted);line-height:1.7}
nav.main{border-bottom:1px solid var(--line);background:#0a0a0b;position:sticky;top:0;z-index:20}
.navrow{display:flex;align-items:center;gap:10px;min-height:52px}
.menubtn{background:transparent;border:1px solid var(--line);color:var(--gold2);font-family:inherit;font-size:16px;font-weight:700;padding:9px 16px;border-radius:2px;cursor:pointer;display:inline-flex;align-items:center;gap:8px}
.menubtn:hover{border-color:var(--gold)}
.menubtn .bars{font-size:19px;line-height:1}
.navhome{padding:11px 6px;font-size:16px;font-weight:700;border-bottom:2px solid transparent}
.navhome.on,.navhome:hover{border-bottom-color:var(--gold);color:var(--gold2)}
.drawer{position:fixed;inset:0;background:#08080a;z-index:90;overflow-y:auto;padding:18px 18px 60px}
.drawer-head{display:flex;align-items:center;justify-content:space-between;border-bottom:2px solid var(--gold);padding-bottom:14px;margin-bottom:8px}
.drawer-head span{font-family:"Tajawal","Cairo",sans-serif;font-size:22px;font-weight:800;color:var(--gold)}
.drawer-head button{background:transparent;border:1px solid var(--line);color:#fff;font-size:20px;width:46px;height:46px;border-radius:2px;cursor:pointer}
.drawer-list{display:flex;flex-direction:column}
.drawer-list a{display:block;padding:16px 4px;font-size:20px;font-weight:600;border-bottom:1px solid var(--line);color:#ececec}
.drawer-list a:hover,.drawer-list a.on{color:var(--gold2)}
.ticker{background:#000;border-bottom:1px solid var(--line);overflow:hidden;position:relative}
.ticker-inner{display:flex;align-items:center;gap:0;overflow:hidden}
.ticker-label{flex:0 0 auto;background:var(--gold);color:#0a0a0b;font-weight:800;font-size:13px;padding:8px 14px;z-index:2}
.ticker-view{overflow:hidden;flex:1 1 auto}
.ticker-track{display:flex;width:max-content;animation:tick 75s linear infinite;direction:ltr}
.ticker:hover .ticker-track,.ticker:focus-within .ticker-track{animation-play-state:paused}
.ticker-track span{display:inline-block;padding:8px 0;font-size:14.5px;color:#e8e8ea;white-space:nowrap}
.ticker-track span:after{content:"●";color:var(--gold);margin:0 18px;font-size:9px;vertical-align:middle}
@keyframes tick{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@media(prefers-reduced-motion:reduce){.ticker-track{animation:none}}
.homeflow{display:flex;flex-direction:column}.homeflow .hero{order:1}.homeflow .studiobanner{order:2;margin-top:16px}
@media(min-width:701px){.homeflow .studiobanner{order:1;margin:14px 0 4px}.homeflow .hero{order:2}}
.studiobanner{display:flex;align-items:center;gap:14px;margin:14px 0 4px;padding:14px 16px;border:1px solid rgba(201,162,39,.45);border-radius:3px;background:linear-gradient(90deg,rgba(201,162,39,.10),rgba(201,162,39,.02))}
.studiobanner .sbi{flex:0 0 auto;width:42px;height:42px;border-radius:50%;background:var(--gold);color:#0a0a0b;display:flex;align-items:center;justify-content:center;font-size:16px;padding-inline-start:3px}
.studiobanner .sbt{display:flex;flex-direction:column;gap:3px}
.studiobanner .sbt b{font-size:16px;color:var(--gold2)}
.studiobanner .sbt span{font-size:13px;color:var(--ink-2)}
.studio-page{padding:16px 0 70px}
.studio-h1{font-family:"Tajawal","Cairo",sans-serif;font-size:26px;font-weight:800;color:#fff;margin:0 0 4px;border-inline-start:3px solid var(--gold);padding-inline-start:10px;line-height:1.4}
.studio-sub{font-size:13.5px;color:var(--ink-2);margin:0 0 14px}
.stage{position:relative;background:radial-gradient(115% 85% at 50% 0%,#171219 0%,#0a0a0d 55%,#050506 100%);border:1px solid var(--line);border-radius:4px;overflow:hidden;aspect-ratio:16/9;max-height:420px;margin:0 auto}
.stage-glow{position:absolute;left:50%;top:-30%;width:70%;height:80%;transform:translateX(-50%);background:radial-gradient(closest-side,rgba(201,162,39,.28),transparent 70%);pointer-events:none}
.stage-top{position:absolute;top:0;right:0;left:0;display:flex;align-items:center;justify-content:space-between;padding:12px 14px;z-index:3}
.stage-brand img{height:38px;width:auto;display:block}
.onair{display:inline-flex;align-items:center;gap:7px;font-size:12px;font-weight:700;color:#f3d98a;border:1px solid rgba(201,162,39,.5);border-radius:2px;padding:5px 10px;background:rgba(0,0,0,.35)}
.onair i{width:8px;height:8px;border-radius:50%;background:#d22f2f;animation:blip 1.8s ease-in-out infinite}
@keyframes blip{0%,100%{opacity:1}50%{opacity:.25}}
.presenter{position:absolute;left:0;right:0;bottom:0;height:88%;display:flex;align-items:flex-end;justify-content:center;z-index:2}
.presenter svg{height:100%;width:auto;display:block}
.presenter .fig{animation:breathe 5.5s ease-in-out infinite;transform-origin:200px 300px}
@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-2.5px)}}
.presenter .eye{animation:blink 6.5s infinite;transform-origin:center}
@keyframes blink{0%,95%,100%{transform:scaleY(1)}97%{transform:scaleY(.08)}}
.eq{position:absolute;left:14px;bottom:56px;display:flex;align-items:flex-end;gap:3px;height:30px;z-index:3;background:rgba(0,0,0,.45);border:1px solid rgba(201,162,39,.25);border-radius:2px;padding:5px 7px}
.eq span{width:4px;height:22%;background:var(--gold);border-radius:1px;animation:eqbar .85s ease-in-out infinite alternate;animation-play-state:paused;opacity:.75}
.eq.playing span{animation-play-state:running;opacity:1}
.eq span:nth-child(2n){animation-duration:1.05s}.eq span:nth-child(3n){animation-duration:.7s}
.eq span:nth-child(1){height:55%;animation-delay:0s}.eq span:nth-child(2){height:35%}.eq span:nth-child(3){height:70%}.eq span:nth-child(4){height:45%}.eq span:nth-child(5){height:85%}.eq span:nth-child(6){height:40%}.eq span:nth-child(7){height:65%}.eq span:nth-child(8){height:50%}.eq span:nth-child(9){height:80%}.eq span:nth-child(10){height:38%}.eq span:nth-child(11){height:60%}.eq span:nth-child(12){height:48%}.eq span:nth-child(1){animation-delay:0s}.eq span:nth-child(2){animation-delay:.15s}.eq span:nth-child(3){animation-delay:.3s}.eq span:nth-child(4){animation-delay:.05s}.eq span:nth-child(5){animation-delay:.25s}.eq span:nth-child(6){animation-delay:.4s}.eq span:nth-child(7){animation-delay:.1s}.eq span:nth-child(8){animation-delay:.35s}.eq span:nth-child(9){animation-delay:.2s}.eq span:nth-child(10){animation-delay:.45s}.eq span:nth-child(11){animation-delay:.08s}.eq span:nth-child(12){animation-delay:.3s}
@keyframes eqbar{from{height:16%}to{height:100%}}
.stage-cap{position:absolute;bottom:0;left:0;right:0;text-align:center;font-size:12px;color:#cfcfd4;background:linear-gradient(0deg,rgba(0,0,0,.85),transparent);padding:16px 10px 8px;z-index:3}
.cap-live{color:var(--gold);font-weight:700}
.player{display:flex;flex-direction:column;align-items:center;gap:10px;margin:18px 0 6px}
.playbtn{background:var(--gold);color:#0a0a0b;border:0;border-radius:3px;font-family:inherit;font-size:17px;font-weight:800;padding:14px 28px;cursor:pointer;width:100%;max-width:420px}
.playbtn:disabled{cursor:not-allowed}
.playbtn.pending{background:transparent;color:var(--gold2);border:1px solid rgba(201,162,39,.55);font-weight:700}
.playbtn.pending:before{content:"●";color:#d22f2f;margin-inline-end:8px;font-size:11px;vertical-align:middle;animation:blip 1.8s ease-in-out infinite}
.pstate{font-size:13.5px;color:var(--ink-2);text-align:center}
.studio-block{margin-top:26px}
.studio-heads li{border-bottom:1px solid var(--line);padding:12px 0;font-size:15px;line-height:1.8}
.studio-heads li a{color:#ececec}
.studio-heads li a:hover{color:var(--gold2)}
.bd-archive{list-style:none;padding:0;margin:0}
.bd-archive li{border-bottom:1px solid var(--line)}
.bd-archive a{display:flex;justify-content:space-between;align-items:center;padding:14px 2px;font-size:15px}
.bd-archive a:hover{color:var(--gold2)}
.bd-archive .dur{font-size:12.5px;color:var(--ink-2)}
.studio-block video{width:100%;max-width:520px;display:block;margin:0 auto;border:1px solid var(--line);border-radius:3px;background:#000}
.vnote{text-align:center;font-size:13px;color:var(--ink-2);margin:10px 0 0}
.vnote a{color:var(--gold2)}
.studio-note{margin-top:26px;font-size:12.5px;color:var(--ink-2);line-height:1.9;border-top:1px solid var(--line);padding-top:14px}
@media(max-width:700px){.masthead .brand,.masthead .brand-side{display:none}.brand-cover{display:block;width:100%}.brand-cover img{width:100%;height:auto;display:block}}
@media(max-width:640px){.stage{aspect-ratio:4/3}.stage-brand img{height:30px}.studio-page{padding-top:10px}}
nav.main ul{display:flex;flex-wrap:wrap;gap:2px;margin:0;padding:0;list-style:none}
nav.main a{display:block;padding:11px 12px;font-size:14.5px;font-weight:600;white-space:nowrap;border-bottom:2px solid transparent;color:#dcdce0}
nav.main a:hover,nav.main a.on{border-bottom-color:var(--gold);color:var(--gold2)}
main{padding:28px 0 44px}
.sitecover{margin:0 0 26px;border:1px solid var(--line);border-radius:2px;overflow:hidden;background:#0a0a0b}
@media(max-width:700px){.sitecover{display:none}}
.sitecover img{width:100%;height:240px;object-fit:cover;object-position:center}
.chip{display:inline-block;background:var(--gold);color:#0a0a0b;font-size:12px;font-weight:700;padding:3px 11px;border-radius:2px;letter-spacing:.01em}
.chip.gray{background:var(--panel2);color:var(--text);border:1px solid var(--line)}
.meta{color:var(--muted);font-size:13px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}
.meta .dot{width:4px;height:4px;border-radius:50%;background:var(--gold);display:inline-block}
.kindtag{display:inline-block;margin-inline-start:8px;padding:2px 8px;border:1px solid var(--gold-dim);border-radius:999px;color:var(--gold2);font-size:12px;font-weight:700;vertical-align:middle;white-space:nowrap}
.gallery{display:grid;grid-template-columns:1fr;gap:14px;margin:18px 0;justify-items:center}.gallery figure{margin:0;background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow:hidden;max-width:680px;width:100%;text-align:center}.gallery img{width:auto;max-width:100%;max-height:70vh;height:auto;display:inline-block;margin:0 auto}
.hero{display:grid;grid-template-columns:1.9fr 1fr;gap:24px;padding-bottom:28px;border-bottom:1px solid var(--line)}
.lead{display:block}
.lead .cover{margin-top:14px;aspect-ratio:16/8.5;overflow:hidden;background:var(--panel);border:1px solid var(--line);border-radius:2px}
.lead .cover img{width:100%;height:100%;object-fit:cover;transition:transform .4s}
.lead:hover .cover img{transform:scale(1.02)}
.lead h1{font-family:"Tajawal","Cairo",sans-serif;font-size:clamp(24px,3.1vw,38px);line-height:1.38;margin:10px 0 8px;font-weight:800;color:#fff}
.lead p{color:#c9c9cf;margin:0 0 10px;font-size:16px}
.side-list{display:flex;flex-direction:column;gap:16px}
.side-item{display:grid;grid-template-columns:112px 1fr;gap:12px;align-items:start;padding-bottom:16px;border-bottom:1px solid var(--line)}
.side-item:last-child{border-bottom:0;padding-bottom:0}
.side-item .thumb{aspect-ratio:1/1;overflow:hidden;background:var(--panel);border:1px solid var(--line);border-radius:2px}
.side-item .thumb img{width:100%;height:100%;object-fit:cover}
.side-item h3{font-size:15.5px;line-height:1.55;margin:0 0 6px;font-weight:700;color:#fff}
.cols{display:grid;grid-template-columns:1fr 320px;gap:36px;padding-top:30px}
.sec-title{display:flex;align-items:center;gap:10px;font-size:20px;font-weight:800;margin:0 0 18px;font-family:"Tajawal","Cairo",sans-serif;color:#fff}
.sec-title:before{content:"";width:4px;height:22px;background:var(--gold);display:block;border-radius:1px}
.list{list-style:none;margin:0;padding:0}
.list li{display:grid;grid-template-columns:1fr 150px;gap:16px;padding:18px 0;border-bottom:1px solid var(--line);align-items:start}
.list li:first-child{padding-top:0}
.list h3{margin:0 0 6px;font-size:18px;line-height:1.6;font-weight:700;color:#fff}
.list p{margin:0 0 8px;color:var(--muted);font-size:14.5px;line-height:1.75}
.list .thumb{aspect-ratio:4/3;overflow:hidden;border-radius:2px;background:var(--panel);border:1px solid var(--line)}
.list .thumb img{width:100%;height:100%;object-fit:cover}
.panel{background:var(--panel);border:1px solid var(--line);border-radius:2px;padding:16px 16px 18px;margin-bottom:20px}
.panel h3{margin:0 0 12px;font-size:16px;font-weight:800;display:flex;align-items:center;gap:8px;color:#fff}
.panel h3:before{content:"";width:3px;height:16px;background:var(--gold);display:block}
.gov-grid{display:flex;flex-wrap:wrap;gap:7px}
.gov-grid a{background:var(--panel2);border:1px solid var(--line);border-radius:2px;padding:5px 10px;font-size:13.5px;color:#dcdce0}
.gov-grid a:hover{border-color:var(--gold);color:var(--gold2)}
.cat-list{list-style:none;margin:0;padding:0}
.cat-list li{display:flex;justify-content:space-between;padding:8px 0;border-bottom:1px dashed var(--line);font-size:14.5px}
.cat-list li:last-child{border-bottom:0}
.cat-list span{color:var(--muted);font-size:13px}
article.head{padding-bottom:8px}
article.head h1{font-family:"Tajawal","Cairo",sans-serif;font-size:clamp(26px,3.4vw,42px);line-height:1.36;margin:10px 0 8px;font-weight:800;color:#fff}
article.head .dek{font-size:19px;color:#c9c9cf;margin:0 0 14px;line-height:1.8}
article.head .byline{color:var(--gold2);font-weight:700;font-size:16.5px}
.crumbs{font-size:13px;color:var(--muted);display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding-top:2px}
.crumbs a{color:var(--gold)}
figure.cover{margin:14px 0 22px;background:var(--panel);border:1px solid var(--line);border-radius:2px;text-align:center;padding:10px 0}
figure.cover img{width:auto;max-width:100%;max-height:82vh;height:auto;display:inline-block;border:0;border-radius:0}
figure.cover figcaption{font-size:12.5px;color:var(--muted);margin-top:8px}
.article-body{max-width:760px;margin-top:6px;font-size:18.5px;line-height:2.05;color:#e8e8ea}
.article-body p{margin:0 0 20px}
.article-body h2{font-family:"Tajawal","Cairo",sans-serif;font-size:24px;margin:34px 0 14px;line-height:1.4;color:var(--gold2)}
.article-body h3{font-size:20px;margin:26px 0 12px;color:var(--gold2)}
.article-body ul,.article-body ol{margin:0 0 20px;padding-inline-start:24px}
.article-body li{margin-bottom:8px}
.article-body blockquote{margin:0 0 20px;padding:8px 18px;border-inline-start:3px solid var(--gold);background:var(--panel);font-size:17px;color:#dcdce0}
.article-body a{color:var(--gold2);text-decoration:underline;text-underline-offset:3px}
.sources{max-width:760px;margin:36px 0 0;border-top:1px solid var(--line);padding-top:18px}
.sources h3{font-size:15px;margin:0 0 10px;color:var(--gold)}
.sources ol{margin:0;padding-inline-start:20px;font-size:14.5px;color:var(--muted);line-height:1.9}
.sources a{color:#dcdce0;text-decoration:underline;text-underline-offset:3px;word-break:break-word}
.share{max-width:760px;margin:24px 0 0;display:flex;gap:10px;flex-wrap:wrap}
.share a{font-size:13.5px;border:1px solid var(--line);border-radius:2px;padding:8px 15px;color:#dcdce0}
.share a:hover{border-color:var(--gold);color:var(--gold2)}
.related{margin-top:44px;border-top:2px solid var(--gold);padding-top:22px}
.related .grid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.artstrip{margin-top:38px;border-top:1px solid var(--line);padding-top:20px}
.artgrid{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}
.artcard{display:block}
.artcard .thumb{aspect-ratio:16/9;overflow:hidden;border-radius:2px;background:var(--panel);border:1px solid var(--line);margin-bottom:10px}
.artcard .thumb img{width:100%;height:100%;object-fit:cover}
.artcard h3{font-size:16.5px;line-height:1.65;margin:0 0 6px;color:#fff;font-weight:700}
.artcard:hover h3{color:var(--gold2)}
.artcard .ameta{font-size:12.5px;color:var(--muted)}
.related h3{font-size:16px;margin:0 0 8px;line-height:1.6;color:#fff}
.related .thumb{aspect-ratio:16/9;overflow:hidden;border-radius:2px;background:var(--panel);margin-bottom:8px;border:1px solid var(--line)}
.related .thumb img{width:100%;height:100%;object-fit:cover}
.gov-index{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.gov-card{border:1px solid var(--line);border-radius:2px;padding:16px;background:var(--panel)}
.gov-card:hover{border-color:var(--gold)}
.gov-card b{display:block;font-size:18px;margin-bottom:4px;color:#fff}
.gov-card span{font-size:13px;color:var(--muted)}
.region-title{font-size:15px;color:var(--gold);margin:32px 0 12px;font-weight:700}
.empty{color:var(--muted);padding:24px 0}
footer.site{background:#000;color:#b9b9c0;margin-top:24px;padding:36px 0 22px;font-size:14px;border-top:2px solid var(--gold)}
footer.site .cols3{display:grid;grid-template-columns:1.4fr 1fr 1fr;gap:30px}
footer.site h4{color:var(--gold);font-size:15px;margin:0 0 12px}
footer.site a{color:#b9b9c0}
footer.site a:hover{color:var(--gold2)}
footer.site ul{list-style:none;margin:0;padding:0;line-height:2}
footer .bottom{border-top:1px solid #222226;margin-top:28px;padding-top:16px;font-size:12.5px;color:#7d7d86;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
@media(max-width:960px){
  .hero{grid-template-columns:1fr}
  .cols{grid-template-columns:1fr}
  .related .grid{grid-template-columns:1fr 1fr}
  .artgrid{grid-template-columns:1fr 1fr}
  .gov-index{grid-template-columns:repeat(2,1fr)}
  footer.site .cols3{grid-template-columns:1fr}
}
@media(max-width:620px){
  body{font-size:16px}
  .brand img{height:54px}
  .sitecover img{height:130px}
  .lead .cover{aspect-ratio:2/1}
  nav.main ul{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
  nav.main ul::-webkit-scrollbar{display:none}
  nav.main a{padding:12px 14px;font-size:15px}
  .lead h1{font-size:26px}
  .brand-side{display:none}
  .list li{grid-template-columns:1fr 96px;gap:10px}
  .list h3{font-size:16px}
  .side-item{grid-template-columns:92px 1fr}
  .related .grid{grid-template-columns:1fr}
  .artgrid{grid-template-columns:1fr}
  .article-body{font-size:17.5px;line-height:1.95}
}
"""

ALL_SECTIONS = []
TICKER_HTML = ""

# أقسام قديمة اتدمجت: الرابط القديم يفضل يشتغل كتحويل بدل ٤٠٤
RETIRED_SECTIONS = {"opinion": ("mqalat", "المقالات الصحفية")}

def set_sections(posts):
    global ALL_SECTIONS
    seen = list(D.SECTIONS)
    names = {n for n, s in seen}
    for p in posts:
        n = p.get("section")
        if n and n not in names:
            seen.append((n, p.get("section_slug") or D.slugify(n)))
            names.add(n)
    ALL_SECTIONS = seen

def section_slug(name):
    for n, s in ALL_SECTIONS:
        if n == name:
            return s
    return D.slugify(name) or "news"

def nav_items():
    return [("الرئيسية", "/")] + [(n, f"/section/{s}/") for n, s in ALL_SECTIONS] + [("المحافظات", "/governorates/")]

def head(title, desc, path, og_type="website", image=None, extra="", published=None, section=None):
    url = BASE + path
    img = BASE + (image or "/assets/og-default.jpg")
    pub = f'<meta property="article:published_time" content="{published}">' if published else ""
    sec = f'<meta property="article:section" content="{esc(section)}">' if section else ""
    return f"""<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#0a0a0b">
<meta property="og:site_name" content="{esc(D.SITE_NAME)}">
<meta property="og:locale" content="ar_EG">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:type" content="image/jpeg">
{pub}{sec}
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{img}">
<link rel="alternate" type="application/rss+xml" title="{esc(D.SITE_NAME)}" href="{BASE}/rss.xml">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&family=Tajawal:wght@500;700;800&display=swap" rel="stylesheet">
<style>{CSS}</style>
{extra}
</head>
<body>"""

def header(active=None):
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=2)))
    links = [("الرئيسية", "/"), ("استوديو الأخبار", "/studio/"), ("أعمال صدى الجمهورية", "/works/")] + [(n, f"/section/{s}/") for n, s in ALL_SECTIONS] + [("أخبار المحافظات", "/governorates/")]
    parts = []
    for name, href in links:
        cls = ' class="on"' if href == active else ""
        parts.append(f'<a href="{href}"{cls}>{esc(name)}</a>')
    items = "".join(parts)
    return f"""<header>
  <div class="topbar"><div class="wrap">
    <span class="brandline">{esc(D.SITE_TAGLINE)}</span>
    <span>{ar_date(today)}</span>
  </div></div>
  <div class="wrap masthead">
    <a class="brand" href="/"><img src="/assets/logo-mark.png" alt="صدى الجمهورية" height="72" width="118"></a>
    <a class="brand-cover" href="/"><img src="/assets/cover-mobile.jpg" alt="صدى الجمهورية" width="780" height="270"></a>
    <div class="brand-side">أخبار المحافظات والأحداث المحلية<br>في جميع محافظات مصر</div>
  </div>
  {TICKER_HTML}
  <nav class="main"><div class="wrap navrow">
    <button class="menubtn" id="menuBtn" aria-expanded="false" aria-controls="drawer"><span class="bars">☰</span> الأقسام</button>
    <a class="navhome{" on" if active == "/" else ""}" href="/">الرئيسية</a>
  </div></nav>
</header>
<div class="drawer" id="drawer" hidden>
  <div class="drawer-head"><span>الأقسام</span><button id="closeBtn" aria-label="إغلاق">✕</button></div>
  <div class="drawer-list">{items}</div>
</div>
<script>
(function(){{
  var b=document.getElementById('menuBtn'), d=document.getElementById('drawer'), c=document.getElementById('closeBtn');
  if(!b||!d) return;
  function open(){{ d.hidden=false; b.setAttribute('aria-expanded','true'); document.body.style.overflow='hidden'; }}
  function close(){{ d.hidden=true; b.setAttribute('aria-expanded','false'); document.body.style.overflow=''; }}
  b.addEventListener('click', open);
  if(c) c.addEventListener('click', close);
  d.addEventListener('click', function(e){{ if(e.target.tagName==='A') close(); }});
}})();
</script>"""

AR_MONTHS = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو",
             "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]


def latest_issue():
    """أحدث عدد إلكتروني منشور (تاريخ ISO) أو None."""
    try:
        reg = json.loads((Path(__file__).resolve().parent / "content" / "issues.json").read_text(encoding="utf-8"))
        return max(reg) if reg else None
    except Exception:
        return None


def footer():
    li = latest_issue()
    issue_link = ""
    if li:
        try:
            d = datetime.date.fromisoformat(li)
            issue_link = (f'<span><a href="/issue/{li}/">عدد اليوم — {ar_num(d.day)} '
                          f'{AR_MONTHS[d.month - 1]} {ar_num(d.year)}</a></span>')
        except Exception:
            issue_link = ""
    govs = "".join(f'<li><a href="/gov/{s}/">{esc(n)}</a></li>' for n,s,_ in D.GOVERNORATES[:9])
    govs2 = "".join(f'<li><a href="/gov/{s}/">{esc(n)}</a></li>' for n,s,_ in D.GOVERNORATES[9:18])
    govs3 = "".join(f'<li><a href="/gov/{s}/">{esc(n)}</a></li>' for n,s,_ in D.GOVERNORATES[18:])
    return f"""<footer class="site"><div class="wrap">
  <div class="cols3">
    <div>
      <img src="/assets/logo-mark.png" alt="صدى الجمهورية" height="56" style="height:56px;width:auto;margin-bottom:12px">
      <h4>صدى الجمهورية</h4>
      <p style="margin:0 0 12px;line-height:1.9">موقع إخباري مصري يتابع أخبار المحافظات والأحداث المحلية في جميع محافظات مصر، وينشر الأخبار مع ذكر مصادرها.</p>
      <p style="margin:0"><a href="/about/">من نحن</a> · <a href="/governorates/">أخبار المحافظات</a> · <a href="/issue/">العدد الإلكتروني</a> · <a href="/studio/">الاستوديو</a> · <a href="/rss.xml">RSS</a></p>
    </div>
    <div><h4>محافظات</h4><ul>{govs}</ul></div>
    <div><h4>&nbsp;</h4><ul>{govs2}</ul></div>
  </div>
  <div class="bottom">
    <span>© {ar_num(datetime.datetime.now().year)} صدى الجمهورية — جميع الحقوق محفوظة</span>
    {issue_link}
    <span>{esc(D.SITE_NAME_EN)}</span>
  </div>
</div></footer>
</body></html>"""

def write(path, text):
    rel = path.lstrip("/")
    if rel == "" or rel.endswith("/"):
        rel = rel + "index.html"
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")

def page(path, title, desc, body, og_type="website", image=None, extra="", published=None, section=None, active=None):
    write(path, head(title, desc, path, og_type, image, extra, published, section) + header(active) + body + footer())

def govs_of(p):
    gs = p.get("governorates") or [p.get("governorate") or "مصر"]
    return [g for g in gs if g]

def gov_chips(p, link=True):
    out = []
    for g in govs_of(p):
        name, slug, _ = D.GOV_BY_NAME.get(g, ("مصر", "egypt", ""))
        out.append(f'<a class="chip" href="/gov/{slug}/">{esc(name)}</a>' if link else f'<span class="chip">{esc(name)}</span>')
    return "".join(out)

import hashlib

_VER_CACHE = {}

def asset_url(rel):
    """Append a content hash so a rebuilt image is never served from cache."""
    if not rel:
        return ""
    if rel in _VER_CACHE:
        return _VER_CACHE[rel]
    fp = ROOT / rel.lstrip("/")
    try:
        h = hashlib.md5(fp.read_bytes()).hexdigest()[:8]
    except Exception:
        h = "0"
    url = f"{rel}?v={h}"
    _VER_CACHE[rel] = url
    return url

def cover_of(post):
    return asset_url(post.get("image") or "")

def card_of(post):
    # thumbnails in lists/related: prefer a landscape card image so nothing gets cropped awkwardly
    return asset_url(post.get("card_image") or post.get("image") or "")

def og_of(post):
    # unique file per article: no cache-buster needed, and crawlers get a clean URL
    return post.get("og_image") or cover_of(post)

def fmt_ts(post):
    dt = parse_dt(post["date"])
    return f'{ar_date(dt)} — {ar_time(dt)}'

def post_url(p):
    """رابط الخبر أو المقال: المقالات لها مسار مستقل."""
    return f"/articles/{p['slug']}/" if p.get("kind") == "article" else f"/news/{p['slug']}/"


def load_posts():
    if not CONTENT.exists():
        return []
    posts = json.loads(CONTENT.read_text(encoding="utf-8"))
    posts.sort(key=lambda p: parse_dt(p["date"]), reverse=True)
    return posts

def kind_badge(p):
    """علامة صغيرة «مقال» في القوايم — الأخبار العادية من غير أي علامة."""
    return '<span class="kindtag">مقال</span>' if p.get("kind") == "article" else ""


def card_li(p, show_thumb=True):
    gov_name, gov_slug, _ = D.GOV_BY_NAME.get(p.get("governorate"), ("مصر","egypt",""))
    thumb = f'<div class="thumb"><img src="{esc(card_of(p))}" alt="{esc(p["title"])}" loading="lazy" width="600" height="450"></div>' if (show_thumb and card_of(p)) else ""
    dek = p.get("dek") or ""
    return f"""<li>
  <div>
    <div class="meta" style="margin-bottom:6px"><a class="chip" href="/gov/{gov_slug}/">{esc(gov_name)}</a><span class="dot"></span><span>{fmt_ts(p)}</span></div>
    <h3><a href="{post_url(p)}">{esc(p['title'])}</a>{kind_badge(p)}</h3>
    <p>{esc(dek)}</p>
  </div>
  {thumb}
</li>"""

def build_home(posts):
    # المقالات ليها شريط صغير تحت الأخبار، مش في الليد
    arts = [p for p in posts if p.get("kind") == "article"][:3]
    posts = [p for p in posts if p.get("kind") != "article"]
    if not posts:
        body = f"""<main><div class="wrap"><h1 class="sec-title">صدى الجمهورية</h1><p class="empty">لا توجد أخبار منشورة بعد.</p></div></main>"""
        page("/", f"{D.SITE_NAME} — {D.SITE_TAGLINE}", D.SITE_DESC, body)
        return
    lead = posts[0]
    rest = posts[1:]
    gov_name, gov_slug, _ = D.GOV_BY_NAME.get(lead.get("governorate"), ("مصر","egypt",""))
    hero = f"""<section class="hero">
  <a class="lead" href="{post_url(lead)}">
    <span class="chip">{esc(gov_name)}</span>
    <h1>{esc(lead['title'])}</h1>
    <p>{esc(lead.get('dek',''))}</p>
    <div class="meta"><span>{fmt_ts(lead)}</span><span class="dot"></span><span>{esc(lead.get('section','أخبار'))}</span></div>
    <div class="cover"><img src="{esc(card_of(lead))}" alt="{esc(lead['title'])}" width="1200" height="675"></div>
  </a>
  <div class="side-list">"""
    for p in rest[:4]:
        g = D.GOV_BY_NAME.get(p.get("governorate"), ("مصر","egypt",""))[0]
        hero += f"""<a class="side-item" href="{post_url(p)}">
      <div class="thumb"><img src="{esc(card_of(p))}" alt="{esc(p['title'])}" loading="lazy" width="300" height="300"></div>
      <div><div class="meta" style="margin-bottom:4px"><span>{esc(g)}</span><span class="dot"></span><span>{fmt_ts(p).split(' — ')[0]}</span></div>
      <h3>{esc(p['title'])}</h3></div>
    </a>"""
    hero += "</div></section>"

    latest = "".join(card_li(p) for p in posts[:18])
    govchips = "".join(f'<a href="/gov/{s}/">{esc(n)}</a>' for n,s,_ in D.GOVERNORATES)
    cats = "".join(f'<li><a href="/section/{s}/">{esc(n)}</a><span>{ar_num(sum(1 for p in posts if p.get("section")==n))}</span></li>' for n,s in ALL_SECTIONS)
    if arts:
        parts = []
        for x in arts:
            parts.append(
                '<a class="artcard" href="' + post_url(x) + '">'
                '<div class="thumb"><img src="' + esc(card_of(x)) + '" alt="' + esc(x["title"]) +
                '" loading="lazy" width="600" height="338"></div>'
                '<h3>' + esc(x["title"]) + '</h3>'
                '<div class="ameta">' + esc(x.get("section", "المقالات")) + ' · ' + fmt_ts(x) + '</div>'
                '</a>'
            )
        artstrip = ('<section class="artstrip"><h2 class="sec-title">مقالات</h2>'
                    '<div class="artgrid">' + "".join(parts) + '</div></section>')
    else:
        artstrip = ""
    body = f"""<main><div class="wrap">
  <div class="sitecover"><img src="/assets/cover-strip.jpg" alt="صدى الجمهورية — أخبار مصر والمحافظات" width="1600" height="400"></div>
  <div class="homeflow">
  {hero}
  <a class="studiobanner" href="/studio/"><span class="sbi">▶</span><span class="sbt"><b>استوديو صدى الجمهورية</b><span>{esc(BULLETIN_BANNER)}</span></span></a>
  </div>
  <div class="cols">
    <section>
      <h2 class="sec-title">آخر الأخبار</h2>
      <ul class="list">{latest}</ul>
    </section>
    <aside>
      <div class="panel"><h3>أخبار المحافظات</h3><div class="gov-grid">{govchips}</div>
        <p style="margin:14px 0 0"><a href="/governorates/" style="font-size:13.5px;color:var(--red)">كل المحافظات ←</a></p></div>
      <div class="panel"><h3>الأقسام</h3><ul class="cat-list">{cats}</ul></div>
      <div class="panel"><h3>عن الموقع</h3><p style="margin:0;font-size:14px;color:var(--ink-2);line-height:1.9">صدى الجمهورية يتابع أخبار محافظات مصر يوميًا وينشرها مع مصادرها.</p></div>
    </aside>
  </div>
  {artstrip}
</div></main>"""
    ld = {
        "@context":"https://schema.org","@type":"WebSite","name":D.SITE_NAME,
        "alternateName":D.SITE_NAME_EN,"url":BASE+"/","inLanguage":"ar",
        "publisher":{"@type":"Organization","name":D.SITE_NAME,"url":BASE+"/",
                     "logo":{"@type":"ImageObject","url":BASE+"/assets/logo.png","width":512,"height":512}}
    }
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    page("/", f"{D.SITE_NAME} — {D.SITE_TAGLINE}", D.SITE_DESC, body, extra=extra, active="/")

def build_article(p, posts):
    dt = parse_dt(p["date"])
    gov_name, gov_slug, _ = D.GOV_BY_NAME.get(p.get("governorate"), ("مصر","egypt",""))
    sec_name = p.get("section","أخبار")
    sec_slug = section_slug(sec_name)
    path = post_url(p)
    url = BASE + path
    desc = p.get("meta_desc") or p.get("dek") or plain(" ".join(p.get("body", []))[:200])
    sources = p.get("sources") or []
    src_html = ""
    if sources:
        items = "".join(f'<li>{esc(s.get("title") or s["url"])} — <a href="{esc(s["url"])}" target="_blank" rel="noopener nofollow">{esc(s["url"])}</a></li>' for s in sources)
        src_html = f'<div class="sources"><h3>المصادر</h3><ol>{items}</ol></div>'
    rel = [x for x in posts if x["slug"] != p["slug"] and (x.get("governorate")==p.get("governorate") or x.get("section")==sec_name)][:3]
    rel_html = ""
    if rel:
        cards = "".join(f"""<div><a href="{post_url(x)}"><div class="thumb"><img src="{esc(card_of(x))}" alt="{esc(x['title'])}" loading="lazy" width="600" height="338"></div><h3><a href="{post_url(x)}">{esc(x['title'])}</a></h3></a></div>""" for x in rel)
        rel_html = f'<div class="related"><h2 class="sec-title">اقرأ أيضًا</h2><div class="grid">{cards}</div></div>'
    from urllib.parse import quote
    enc = quote(url, safe="")
    share_url = "https://t.me/share/url?url=" + enc + "&text=" + quote(p["title"], safe="")
    fb_url = "https://www.facebook.com/sharer/sharer.php?u=" + enc
    wa_url = "https://wa.me/?text=" + quote(p["title"] + " " + url, safe="")
    _gal = p.get("gallery") or []
    gallery_html = ('<div class="gallery">' + "".join(
        f'<figure><img src="{esc(g)}" alt="{esc(p["title"])}" loading="lazy" width="1200" height="675"></figure>'
        for g in _gal) + "</div>") if _gal else ""

    cw, ch = 1200, 675
    try:
        from PIL import Image as _Img
        _cf = ROOT / (p.get("image") or "").lstrip("/")
        if p.get("image") and _cf.exists():
            cw, ch = _Img.open(_cf).size
    except Exception:
        pass
    body = f"""<main><div class="wrap">
  <div class="crumbs"><a href="/">الرئيسية</a> › <a href="/gov/{gov_slug}/">{esc(gov_name)}</a> › <a href="/section/{sec_slug}/">{esc(sec_name)}</a></div>
  <article class="head">
    <div style="margin-top:14px">{gov_chips(p)}</div>
    <h1>{esc(p['title'])}</h1>
    {f'<p class="dek">{esc(p["dek"])}</p>' if p.get('dek') else ''}
    <div class="meta">{f'<span class="byline">{esc(p["byline"])}</span><span class="dot"></span>' if p.get('byline') else ''}<span>{ar_date(dt)}</span><span class="dot"></span><span>{ar_time(dt)}</span><span class="dot"></span><span>{esc(sec_name)}</span><span class="dot"></span><span>قراءة {ar_num(max(1, round(len(plain(' '.join(p.get('body',[]))).split())/200)))} دقيقة</span></div>
  </article>
  {f'<figure class="cover"><img src="{esc(cover_of(p))}" alt="{esc(p["title"])}" width="{cw}" height="{ch}"><figcaption>{esc(p["title"])} — صدى الجمهورية</figcaption></figure>' if cover_of(p) else ''}
  <div class="article-body">{render_body(p.get('body', []))}</div>
  {gallery_html}
  {src_html}
  <div class="share">
    <a href="{fb_url}" target="_blank" rel="noopener">شارك على فيسبوك</a>
    <a href="{wa_url}" target="_blank" rel="noopener">واتساب</a>
    <a href="{share_url}" target="_blank" rel="noopener">تيليجرام</a>
    <a href="/gov/{gov_slug}/">المزيد عن {esc(gov_name)}</a>
  </div>
  {rel_html}
</div></main>"""
    ld = {
        "@context":"https://schema.org","@type":"NewsArticle",
        "headline": p["title"], "description": desc,
        "datePublished": dt.isoformat(), "dateModified": dt.isoformat(),
        "inLanguage":"ar","isAccessibleForFree":True,
        "mainEntityOfPage":{"@type":"WebPage","@id":url},
        "url": url,
        "image":[BASE+og_of(p)] if og_of(p) else [BASE+"/assets/og-default.jpg"],
        "articleSection": sec_name,
        "contentLocation":[{"@type":"Place","name":g,"address":{"@type":"PostalAddress","addressCountry":"EG","addressRegion":g}} for g in govs_of(p)],
        "author":{"@type":"Organization","name":D.SITE_NAME,"url":BASE+"/"},
        "publisher":{"@type":"Organization","name":D.SITE_NAME,"url":BASE+"/",
                     "logo":{"@type":"ImageObject","url":BASE+"/assets/logo.png","width":512,"height":512}}
    }
    if p.get("byline"):
        ld["author"] = {"@type":"Person","name":p["byline"]}
    crumb = {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"الرئيسية","item":BASE+"/"},
        {"@type":"ListItem","position":2,"name":gov_name,"item":f"{BASE}/gov/{gov_slug}/"},
        {"@type":"ListItem","position":3,"name":p["title"],"item":url}]}
    extra = ('<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
             + '<script type="application/ld+json">' + json.dumps(crumb, ensure_ascii=False) + '</script>')
    if p.get("readable"):
        extra += '<style>.article-body{font-size:21.5px;line-height:2.15;color:#f2f2f4}.article-body p{margin:0 0 24px}article.head h1{font-size:clamp(30px,4vw,46px);line-height:1.3}article.head .dek{font-size:22px;color:#dcdce0;line-height:1.7;margin-bottom:12px}figure.cover{margin:18px 0 26px}@media(max-width:620px){.article-body{font-size:20px;line-height:2.1}article.head .dek{font-size:19.5px}article.head h1{font-size:29px}}</style>'
    page(path, f"{p['title']} — {D.SITE_NAME}", desc[:160], body, og_type="article",
         image=og_of(p), extra=extra, published=dt.isoformat(), section=sec_name)
    if p.get("kind") == "article":
        # المسار القديم /news/<slug>/ يحوّل للمقال بدل ما يبقى ٤٠٤
        old = f"/news/{p['slug']}/"
        write(old, '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
                   f'<link rel="canonical" href="{url}">'
                   f'<meta http-equiv="refresh" content="0;url={path}">'
                   f'<title>{esc(p["title"])}</title></head><body>'
                   f'<a href="{path}">{esc(p["title"])}</a></body></html>')

def build_gov(gov, posts):
    name, slug, region = gov
    mine = [p for p in posts if name in govs_of(p)]
    latest = "".join(card_li(p) for p in mine[:24])
    others = "".join(f'<a href="/gov/{s}/">{esc(n)}</a>' for n,s,_ in D.GOVERNORATES if s != slug)
    body = f"""<main><div class="wrap">
  <div class="crumbs"><a href="/">الرئيسية</a> › <a href="/governorates/">المحافظات</a> › {esc(name)}</div>
  <h1 class="sec-title" style="font-size:28px;margin-top:14px">أخبار {esc(name)}</h1>
  <div class="cols">
    <section><ul class="list">{latest or '<p class="empty">لا توجد أخبار منشورة عن هذه المحافظة بعد.</p>'}</ul></section>
    <aside><div class="panel"><h3>محافظات أخرى</h3><div class="gov-grid">{others}</div></div></aside>
  </div>
</div></main>"""
    title = f"أخبار {name} — {D.SITE_NAME}"
    desc = f"آخر أخبار محافظة {name}: أخبار المحليات والخدمات والأحداث في {name}، منشورة على صدى الجمهورية."
    extra = f'<script type="application/ld+json">{json.dumps({"@context":"https://schema.org","@type":"CollectionPage","name":title,"url":BASE+f"/gov/{slug}/","inLanguage":"ar"}, ensure_ascii=False)}</script>'
    page(f"/gov/{slug}/", title, desc, body, extra=extra, active="/governorates/")

def build_section(sec, posts):
    name, slug = sec
    mine = [p for p in posts if p.get("section") == name]
    latest = "".join(card_li(p) for p in mine[:24])
    body = f"""<main><div class="wrap">
  <div class="crumbs"><a href="/">الرئيسية</a> › {esc(name)}</div>
  <h1 class="sec-title" style="font-size:28px;margin-top:14px">{esc(name)}</h1>
  <ul class="list">{latest or '<p class="empty">لا توجد أخبار في هذا القسم بعد.</p>'}</ul>
</div></main>"""
    page(f"/section/{slug}/", f"{name} — {D.SITE_NAME}", f"أخبار {name} في محافظات مصر من {D.SITE_NAME}.", body, active=f"/section/{slug}/")

def build_gov_index(posts):
    counts = {}
    for p in posts:
        for g in govs_of(p):
            counts[g] = counts.get(g, 0) + 1
    regions = {}
    for g in D.GOVERNORATES:
        regions.setdefault(g[2], []).append(g)
    html_parts = []
    for region, govs in regions.items():
        cards = "".join(f'<a class="gov-card" href="/gov/{s}/"><b>{esc(n)}</b><span>{ar_num(counts.get(n,0))} خبر</span></a>' for n,s,_ in govs)
        html_parts.append(f'<div class="region-title">{esc(region)}</div><div class="gov-index">{cards}</div>')
    body = f"""<main><div class="wrap">
  <div class="crumbs"><a href="/">الرئيسية</a> › المحافظات</div>
  <h1 class="sec-title" style="font-size:28px;margin-top:14px">أخبار المحافظات</h1>
  <p style="color:var(--muted);margin:0 0 20px">اختر المحافظة لعرض آخر أخبارها.</p>
  {''.join(html_parts)}
</div></main>"""
    page("/governorates/", f"أخبار المحافظات — {D.SITE_NAME}",
         "أخبار جميع محافظات مصر مرتبة حسب المحافظة على صدى الجمهورية.", body, active="/governorates/")

SLOT_LABELS = {"morning": "نشرة الصبح", "noon": "نشرة الضهر",
               "evening": "نشرة المغرب", "night": "آخر اليوم"}


def slot_of(dt):
    h = dt.hour
    if h < 11:
        return "morning"
    if h < 16:
        return "noon"
    if h < 20:
        return "evening"
    return "night"


def load_bulletins():
    f = CONTENT.parent / "bulletins.json"
    if not f.exists():
        return []
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return []
    tz = datetime.timezone(datetime.timedelta(hours=2))

    def key(b):
        if b.get("at"):
            try:
                return datetime.datetime.fromisoformat(b["at"])
            except Exception:
                pass
        return datetime.datetime.fromisoformat(b.get("date", "2000-01-01")).replace(tzinfo=tz)
    d.sort(key=key, reverse=True)
    return d


def bulletin_at(b, tz):
    if b.get("at"):
        try:
            return datetime.datetime.fromisoformat(b["at"]).astimezone(tz)
        except Exception:
            pass
    return datetime.datetime.fromisoformat(b["date"]).replace(tzinfo=tz)


def bulletin_title(b, tz):
    dt = bulletin_at(b, tz)
    return f"{SLOT_LABELS.get(b.get('slot') or slot_of(dt), 'نشرة')} — {ar_date(dt)}"


BULLETIN_BANNER = "نشرة صدى الجمهورية بالصوت — عناوين الأخبار بصوت المذيع"


def set_bulletin_banner():
    global BULLETIN_BANNER
    tz = datetime.timezone(datetime.timedelta(hours=2))
    today = datetime.datetime.now(tz).date().isoformat()
    bds = load_bulletins()
    if not bds:
        return
    cur = bds[0]
    if cur.get("date") == today:
        dt = bulletin_at(cur, tz)
        BULLETIN_BANNER = f"نشرة صدى الجمهورية جاهزة — آخر تحديث {ar_time(dt)} — اضغط للاستماع"
    else:
        BULLETIN_BANNER = "النشرة قيد الإعداد — اسمع آخر نشرة من الأرشيف"


def build_studio(posts):
    tz = datetime.timezone(datetime.timedelta(hours=2))
    now = datetime.datetime.now(tz)
    today_iso = now.date().isoformat()
    bds = load_bulletins()
    todays = [b for b in bds if b.get("date") == today_iso]
    cur = bds[0] if bds else None
    heads = [p for p in posts if parse_dt(p["date"]).astimezone(tz).date() == now.date()]
    if not heads:
        heads = posts[:8]
    hl = "".join(f'<li><a href="{post_url(p)}">{esc(p["title"])}</a></li>' for p in heads[:8])
    if not hl:
        hl = '<li><span class="empty">لا توجد عناوين منشورة اليوم بعد.</span></li>'

    arch = ""
    for b in bds[:24]:
        dt = bulletin_at(b, tz)
        dur = f'<span class="dur">{esc(b["duration"])}</span>' if b.get("duration") else ""
        arch += (f'<li><a href="/studio/?d={esc(b["date"])}&amp;t={esc(dt.strftime("%H%M"))}">'
                 f'<span>{esc(bulletin_title(b, tz))} · {ar_time(dt)}</span>{dur}</a></li>')
    if not arch:
        arch = '<li><span class="empty">لم تُسجَّل نشرة بعد. أول نشرة تظهر هنا بعد نشرها.</span></li>'

    nxt = {"morning": "٧:٠٠ صباحًا", "noon": "١:٠٠ ظهرًا",
           "evening": "٦:٠٠ مساءً", "night": "١٠:٠٠ مساءً"}[slot_of(now)]
    if cur is not None and cur.get("date") == today_iso:
        dt = bulletin_at(cur, tz)
        state = f"نشرة صدى الجمهورية جاهزة — آخر تحديث {ar_time(dt)}. اضغط للتشغيل."
        src = "/assets/bulletin/" + cur["file"]
        disabled = ""
        btn_class = ""
        btn_text = "▶ تشغيل النشرة"
        cur_label = bulletin_title(cur, tz)
    elif cur is not None:
        dt = bulletin_at(cur, tz)
        state = f"النشرة الجاية {nxt} بتوقيت القاهرة. أحدث نشرة متاحة: {bulletin_title(cur, tz)} — {ar_time(dt)}."
        src = "/assets/bulletin/" + cur["file"]
        disabled = ""
        btn_class = ""
        btn_text = "▶ تشغيل أحدث نشرة"
        cur_label = bulletin_title(cur, tz)
    else:
        state = "النشرة بتتسجل مع كل دفعة أخبار — ٧:٠٠ صباحًا، ١:٠٠ ظهرًا، ٦:٠٠ مساءً، ١٠:٠٠ مساءً بتوقيت القاهرة، وتظهر هنا فور جاهزيتها."
        src = ""
        disabled = "disabled"
        btn_class = "pending"
        btn_text = "النشرة قيد الإعداد"
        cur_label = f"نشرة صدى الجمهورية — {ar_date(now)}"

    vid_src = "/assets/bulletin/" + cur["video"] if (cur and cur.get("video")) else ""
    data = json.dumps([{"date": b.get("date"), "file": b.get("file"),
                        "video": b.get("video") or "",
                        "time": bulletin_at(b, tz).strftime("%H%M"),
                        "label": bulletin_title(b, tz)} for b in bds], ensure_ascii=False)
    tpl = (CONTENT.parent.parent / "studio_template.html").read_text(encoding="utf-8")
    body = (tpl.replace("%%CUR_SRC%%", esc(src))
              .replace("%%CUR_LABEL%%", esc(cur_label))
              .replace("%%STATE%%", esc(state))
              .replace("%%BTN_DISABLED%%", disabled)
              .replace("%%BTN_CLASS%%", btn_class)
              .replace("%%BTN_TEXT%%", esc(btn_text))
              .replace("%%HEADLINES%%", hl)
              .replace("%%ARCHIVE%%", arch)
              .replace("%%VIDEO_SRC%%", esc(vid_src))
              .replace("%%VIDEO_HIDDEN%%", "" if vid_src else 'style="display:none"')
              .replace("%%BD_JSON%%", data))
    page("/studio/", f"استوديو صدى الجمهورية — نشرة اليوم | {D.SITE_NAME}",
         "استوديو صدى الجمهورية: نشرة الأخبار بالصوت، تتجدد مع كل دفعة أخبار، مع عناوين اليوم وأرشيف النشرات.",
         body, active="/studio/")


def build_about():
    body = f"""<main><div class="wrap">
  <div class="crumbs"><a href="/">الرئيسية</a> › من نحن</div>
  <h1 class="sec-title" style="font-size:28px;margin-top:14px">من نحن</h1>
  <div class="article-body" style="max-width:760px">
    <p>«صدى الجمهورية» موقع إخباري مصري يتابع أخبار المحافظات والأحداث المحلية في جميع محافظات مصر، وينشر الأخبار اليومية مع ذكر مصادرها.</p>
    <p>يعتمد الموقع على الأخبار المنشورة في المصادر الصحفية والمحلية، ويذكر رابط المصدر في نهاية كل خبر حتى يستطيع القارئ الرجوع إليه.</p>
    <p>للتواصل: <a href="mailto:{D.EDITOR_EMAIL}">{D.EDITOR_EMAIL}</a></p>
  </div>
</div></main>"""
    page("/about/", f"من نحن — {D.SITE_NAME}", "عن موقع صدى الجمهورية وأسلوب تحريره للأخبار.", body)

def build_sitemap(posts):
    urls = [("/", posts[0]["date"] if posts else None, "daily", "1.0"),
            ("/governorates/", posts[0]["date"] if posts else None, "daily", "0.8"),
            ("/about/", None, "monthly", "0.3"),
            ("/studio/", posts[0]["date"] if posts else None, "daily", "0.7")]
    urls += [(f"/section/{s}/", None, "daily", "0.6") for _,s in ALL_SECTIONS]
    urls += [(f"/gov/{s}/", None, "daily", "0.6") for _,s,_ in D.GOVERNORATES]
    urls += [(post_url(p), p["date"], "weekly", "0.9") for p in posts]
    items = []
    for path, lastmod, freq, pri in urls:
        lm = f"<lastmod>{parse_dt(lastmod).date().isoformat()}</lastmod>" if lastmod else ""
        items.append(f"<url><loc>{BASE}{path}</loc>{lm}<changefreq>{freq}</changefreq><priority>{pri}</priority></url>")
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{"".join(items)}</urlset>'
    write("/sitemap.xml", xml)

def build_rss(posts):
    items = ""
    for p in posts[:40]:
        dt = parse_dt(p["date"])
        link = BASE + post_url(p)
        items += f"""<item><title>{esc(p['title'])}</title><link>{link}</link><guid isPermaLink="true">{link}</guid>
<pubDate>{dt.strftime('%a, %d %b %Y %H:%M:%S %z')}</pubDate><description>{esc(p.get('meta_desc') or p.get('dek') or plain(' '.join(p.get('body',[]))[:180]))}</description></item>"""
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>{esc(D.SITE_NAME)}</title><link>{BASE}/</link>
<description>{esc(D.SITE_DESC)}</description><language>ar</language>{items}</channel></rss>"""
    write("/rss.xml", xml)

def build_robots():
    write("/robots.txt", f"User-agent: *\nAllow: /\nDisallow: /nour/\n\nSitemap: {BASE}/sitemap.xml\n")

def build_404():
    body = """<main><div class="wrap" style="text-align:center;padding:60px 0">
  <h1 class="sec-title" style="justify-content:center;font-size:30px">الصفحة غير موجودة</h1>
  <p style="color:var(--muted)">الصفحة التي تبحث عنها غير متاحة. <a href="/" style="color:var(--red)">العودة للرئيسية</a></p>
</div></main>"""
    page("/404.html", f"الصفحة غير موجودة — {D.SITE_NAME}", "الصفحة غير موجودة.", body)

def build_ticker(posts):
    global TICKER_HTML
    if not posts:
        TICKER_HTML = ""
        return
    tz = datetime.timezone(datetime.timedelta(hours=2))
    today = datetime.datetime.now(tz).date()
    todays = [p for p in posts if parse_dt(p["date"]).astimezone(tz).date() == today]
    chosen = todays[:8] if len(todays) >= 3 else (todays + [p for p in posts if p not in todays])[:8]
    if not chosen:
        TICKER_HTML = ""
        return
    items = "".join(f'<span dir="rtl">{esc(p["title"])}</span>' for p in reversed(chosen))
    TICKER_HTML = (f'<div class="ticker"><div class="ticker-inner">'
                   f'<div class="ticker-label">عاجل</div><div class="ticker-view">'
                   f'<div class="ticker-track">{items}{items}</div></div></div></div>')

def main():
    posts = load_posts()
    for p in posts:
        if "section" not in p:
            p["section"] = "أخبار"
        if "governorate" not in p:
            p["governorate"] = "مصر"
    set_sections(posts)
    build_ticker(posts)
    set_bulletin_banner()
    build_home(posts)
    for p in posts:
        build_article(p, posts)
    for g in D.GOVERNORATES:
        build_gov(g, posts)
    for s in ALL_SECTIONS:
        build_section(s, posts)
    live = {s for _, s in ALL_SECTIONS}
    for old, (new, name) in RETIRED_SECTIONS.items():
        if old in live:
            continue
        write(f"/section/{old}/",
              '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">'
              f'<link rel="canonical" href="{BASE}/section/{new}/">'
              f'<meta http-equiv="refresh" content="0;url=/section/{new}/">'
              f'<meta name="robots" content="noindex,follow">'
              f'<title>{esc(name)} — {esc(D.SITE_NAME)}</title></head><body>'
              f'<p><a href="/section/{new}/">انتقل إلى قسم مقالات</a></p></body></html>')
    build_gov_index(posts)
    build_studio(posts)
    build_about()
    build_sitemap(posts)
    build_rss(posts)
    build_robots()
    build_404()
    try:
        import nour
        nour.build()
    except Exception as e:
        print(f"nour: {e}")
    print(f"built {len(posts)} posts")

if __name__ == "__main__":
    main()
