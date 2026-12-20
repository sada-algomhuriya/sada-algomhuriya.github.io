# -*- coding: utf-8 -*-
"""صفحة الويب للعدد الإلكتروني (تُستخدم من issue.py)."""
import datetime
import html as H
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
import build  # noqa: E402


def write_web(posts, by_sec, when, issue_no, script, ds, ar_n, ar_date, ad, editorial_for, pages=None):
    pdf = f"/assets/issues/{ds}.pdf"
    pv = f"/assets/issues/preview/{ds}-p1.png"

    rows = ""
    for sec, items in by_sec.items():
        links = "".join(
            f'<li style="margin:0 0 12px"><a href="/news/{p["slug"]}/">{H.escape(ad(p["title"]))}</a></li>'
            for p in items)
        rows += (f'<h3 style="color:#e6c568;font-size:20px;margin:26px 0 12px">{H.escape(sec)}</h3>'
                 f'<ul style="margin:0;padding:0 18px 0 0">{links}</ul>')

    ed = "".join(f'<p style="margin:0 0 16px">{H.escape(x)}</p>' for x in editorial_for(posts, when))

    gallery = ""
    if pages:
        gallery = ('<h2 style="margin:6px 0 10px;font-size:22px;color:#c9a227">صفحات العدد</h2>'
                   + "".join(
                       f'<a href="{u}" target="_blank" style="display:block;margin:0 0 14px">'
                       f'<img src="{u}" alt="صفحة {ar_n(i)}" loading="lazy" '
                       'style="width:100%;height:auto;display:block;border:1px solid #2b2b30;border-radius:4px"></a>'
                       for i, u in enumerate(pages, 1))
                   + '<div style="height:8px"></div>')

    body = (
        '<div class="wrap" style="padding:22px 18px 40px">'
        '<div style="text-align:center;margin:10px 0 18px">'
        '<div style="color:#c9a227;letter-spacing:.18em;font-size:13px">العدد الإلكتروني</div>'
        f'<h1 style="margin:8px 0 6px;font-size:30px">صدى الجمهورية — العدد رقم {ar_n(issue_no)}</h1>'
        f'<div style="color:#a0a0a8;font-size:15px">{ar_date(when)}</div>'
        '</div>'
        f'<a href="{pdf}" download style="display:block;background:#c9a227;color:#0a0a0b;text-align:center;'
        'font-weight:800;font-size:20px;padding:18px;border-radius:6px;margin:18px 0">تحميل العدد PDF (A4 للطباعة)</a>'
        f'<a href="{pv}" target="_blank" style="display:block;text-align:center;color:#e6c568;font-size:15px;'
        'margin:-6px 0 22px">معاينة الغلاف</a>'
        f'{gallery}'
        '<div style="background:#121214;border:1px solid #2b2b30;border-radius:4px;padding:18px;margin-bottom:22px">'
        '<h2 style="margin:0 0 14px;font-size:22px;color:#c9a227">افتتاحية العدد</h2>'
        f'<div style="line-height:1.95">{ed}</div></div>'
        '<h2 style="margin:6px 0 8px;font-size:22px;color:#c9a227">محتويات العدد</h2>'
        f'{rows}'
        '<div style="background:#121214;border:1px solid #2b2b30;border-radius:4px;padding:18px;margin:26px 0">'
        '<h2 style="margin:0 0 10px;font-size:22px;color:#c9a227">استوديو صدى الجمهورية</h2>'
        '<p style="margin:0 0 12px">نشرة الصبح بالصوت — نص النشرة كامل في العدد، والصوت والفيديو على صفحة الاستوديو.</p>'
        '<a href="/studio/" style="color:#e6c568;font-weight:700">اسمع النشرة وشوف الفيديو ←</a></div>'
        '<p style="color:#a0a0a8;font-size:14px">كل خبر في هذا العدد منشور على الموقع بمصدره وتاريخه.</p>'
        '</div>'
    )

    build.page(f"/issue/{ds}/", f"العدد الإلكتروني — {ar_date(when)} | {build.D.SITE_NAME}",
               f"العدد الإلكتروني لصدى الجمهورية — {ar_date(when)}: أخبار اليوم مع مصادرها، ونص نشرة الصبح، ونسخة PDF للطباعة.",
               body, og_type="article", image=pv, active="/issue/")

    reg_path = HERE / "content" / "issues.json"
    try:
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
    except Exception:
        reg = {}
    items = ""
    for d, n in sorted(reg.items(), reverse=True):
        dt = datetime.date.fromisoformat(d)
        items += (f'<li style="margin:0 0 14px"><a href="/issue/{d}/" style="font-size:19px">'
                  f'العدد {ar_n(n)} — {ar_date(dt)}</a> '
                  f'<a href="/assets/issues/{d}.pdf" download style="color:#a0a0a8;font-size:14px">PDF</a></li>')

    build.page("/issue/", f"العدد الإلكتروني | {build.D.SITE_NAME}",
               "أعداد صدى الجمهورية الإلكترونية: نسخة ويب ونسخة PDF بمقاس A4 للطباعة.",
               '<div class="wrap" style="padding:24px 18px 40px">'
               '<h1 style="font-size:28px;color:#c9a227">العدد الإلكتروني</h1>'
               '<p>عدد يومي يجمع أخبار اليوم في صفحة واحدة، مع نسخة PDF جاهزة للمشاركة والطباعة.</p>'
               f'<ul style="list-style:none;padding:0">{items}</ul></div>', active="/issue/")
