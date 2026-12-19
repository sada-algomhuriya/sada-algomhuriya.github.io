# -*- coding: utf-8 -*-
"""Shared data: site constants, governorates, sections."""
import json, re
from pathlib import Path

SITE_NAME = "صدى الجمهورية"
SITE_NAME_EN = "Sada Al-Gomhuriya"
SITE_TAGLINE = "أخبار مصر والمحافظات"
SITE_DESC = "صدى الجمهورية: موقع إخباري مصري يتابع أخبار المحافظات والأحداث المحلية في جميع محافظات مصر."
BASE_URL = "https://sada-algomhuriya.github.io"
EDITOR_EMAIL = "nabdeljomhoria@gmail.com"

GOVERNORATES = [
    ("القاهرة", "cairo", "القاهرة الكبرى"),
    ("الجيزة", "giza", "القاهرة الكبرى"),
    ("القليوبية", "qalyubia", "القاهرة الكبرى"),
    ("الإسكندرية", "alexandria", "الدلتا"),
    ("الدقهلية", "dakahlia", "الدلتا"),
    ("الشرقية", "sharqia", "الدلتا"),
    ("الغربية", "gharbia", "الدلتا"),
    ("المنوفية", "menoufia", "الدلتا"),
    ("البحيرة", "beheira", "الدلتا"),
    ("كفر الشيخ", "kafr-el-sheikh", "الدلتا"),
    ("دمياط", "damietta", "الدلتا"),
    ("بورسعيد", "port-said", "القناة"),
    ("الإسماعيلية", "ismailia", "القناة"),
    ("السويس", "suez", "القناة"),
    ("شمال سيناء", "north-sinai", "سيناء"),
    ("جنوب سيناء", "south-sinai", "سيناء"),
    ("الفيوم", "fayoum", "الصعيد"),
    ("بني سويف", "beni-suef", "الصعيد"),
    ("المنيا", "minya", "الصعيد"),
    ("أسيوط", "assiut", "الصعيد"),
    ("سوهاج", "sohag", "الصعيد"),
    ("قنا", "qena", "الصعيد"),
    ("الأقصر", "luxor", "الصعيد"),
    ("أسوان", "aswan", "الصعيد"),
    ("البحر الأحمر", "red-sea", "الصعيد"),
    ("الوادي الجديد", "new-valley", "الصعيد"),
    ("مطروح", "matrouh", "الساحل الغربي"),
]
GOV_BY_NAME = {g[0]: g for g in GOVERNORATES}
GOV_BY_SLUG = {g[1]: g for g in GOVERNORATES}

GOV_ALIASES = {
    "المنصورة": "الدقهلية", "المنصوره": "الدقهلية", "ميت غمر": "الدقهلية",
    "طلخا": "الدقهلية", "دكرنس": "الدقهلية", "المنزلة": "الدقهلية",
    "دمنهور": "البحيرة", "الغردقة": "البحر الأحمر", "الغردقه": "البحر الأحمر",
    "شرم الشيخ": "جنوب سيناء", "طابا": "جنوب سيناء", "دهب": "جنوب سيناء",
    "العريش": "شمال سيناء", "بئر العبد": "شمال سيناء",
    "مدينة السادات": "المنوفية", "شبين الكوم": "المنوفية",
    "المحلة": "الغربية", "المحلة الكبرى": "الغربية", "طنطا": "الغربية",
    "بنها": "القليوبية", "شبرا الخيمة": "القليوبية",
    "الزقازيق": "الشرقية", "بلبيس": "الشرقية", "العاشر من رمضان": "الشرقية",
    "الاسماعيلية": "الإسماعيلية", "اسوان": "أسوان", "الاقصر": "الأقصر",
    "اسيوط": "أسيوط", "الاسكندرية": "الإسكندرية", "بنى سويف": "بني سويف",
    "6 أكتوبر": "الجيزة", "السادس من أكتوبر": "الجيزة", "الشيخ زايد": "الجيزة",
    "مدينة نصر": "القاهرة", "مصر": "مصر", "عام": "مصر", "أخبار مصر": "مصر",
}

_DEFAULT_SECTIONS = [
    ("أخبار المحافظات", "governorates-news"),
    ("الأخبار المحلية", "local"),
    ("أخبار الحوادث", "accidents"),
    ("أخبار الوفيات", "obituaries"),
    ("أخبار الوزارات", "ministries"),
    ("الأخبار الدولية والعالمية", "world"),
    ("التقارير الإخبارية", "news-reports"),
    ("التقارير الصحفية", "press-reports"),
    ("المقالات الصحفية", "opinion"),
    ("الحوارات الصحفية", "interviews"),
    ("التحقيقات الصحفية", "investigations"),
    ("أخبار المشاهير والفن", "arts-celebrities"),
    ("أخبار الرياضة", "sports"),
]

_SECTIONS_FILE = Path(__file__).resolve().parent / "content" / "sections.json"

def load_sections():
    try:
        raw = json.loads(_SECTIONS_FILE.read_text(encoding="utf-8"))
        out = [(x["name"], x["slug"]) for x in raw if x.get("name") and x.get("slug")]
        if out:
            return out
    except Exception:
        pass
    return list(_DEFAULT_SECTIONS)

SECTIONS = load_sections()
SECTION_BY_NAME = {s[0]: s for s in SECTIONS}
SECTION_BY_SLUG = {s[1]: s for s in SECTIONS}

SECTION_ALIASES = {
    "محليات": "الأخبار المحلية", "محلي": "الأخبار المحلية", "أخبار محلية": "الأخبار المحلية",
    "حوادث": "أخبار الحوادث", "أمن": "أخبار الحوادث", "جريمة": "أخبار الحوادث",
    "وفيات": "أخبار الوفيات", "الوفيات": "أخبار الوفيات",
    "وزارات": "أخبار الوزارات", "الوزارات": "أخبار الوزارات",
    "دولية": "الأخبار الدولية والعالمية", "عالمية": "الأخبار الدولية والعالمية",
    "الأخبار الدولية": "الأخبار الدولية والعالمية", "اخبار دوليه": "الأخبار الدولية والعالمية",
    "تقارير": "التقارير الإخبارية", "تقارير اخبارية": "التقارير الإخبارية",
    "تقارير صحفية": "التقارير الصحفية", "التقارير الصفيه": "التقارير الصحفية",
    "مقالات": "المقالات الصحفية", "مقال": "المقالات الصحفية",
    "حوارات": "الحوارات الصحفية", "حوار": "الحوارات الصحفية",
    "تحقيقات": "التحقيقات الصحفية", "تحقيق": "التحقيقات الصحفية",
    "فن": "أخبار المشاهير والفن", "مشاهير": "أخبار المشاهير والفن",
    "رياضة": "أخبار الرياضة", "كورة": "أخبار الرياضة",
    "محافظات": "أخبار المحافظات", "اخبار المحافظات": "أخبار المحافظات",
    "أخبار": "أخبار المحافظات", "سياسة": "أخبار الوزارات", "اقتصاد": "أخبار الوزارات",
}

_TRANSLIT = {
    "ا":"a","أ":"a","إ":"e","آ":"aa","ب":"b","ت":"t","ث":"th","ج":"j","ح":"h","خ":"kh",
    "د":"d","ذ":"dh","ر":"r","ز":"z","س":"s","ش":"sh","ص":"s","ض":"d","ط":"t","ظ":"z",
    "ع":"a","غ":"gh","ف":"f","ق":"q","ك":"k","ل":"l","م":"m","ن":"n","ه":"h","و":"w",
    "ي":"y","ى":"a","ة":"a","ء":"","ئ":"","ؤ":"","لا":"la","پ":"p","چ":"j","ڤ":"v","گ":"g",
}

def slugify(text, maxlen=60):
    text = (text or "").strip()
    out = []
    for ch in text:
        if ch in _TRANSLIT:
            out.append(_TRANSLIT[ch])
        elif ch.isascii() and (ch.isalnum()):
            out.append(ch.lower())
        elif ch in " -_/":
            out.append("-")
    s = re.sub(r"-+", "-", "".join(out)).strip("-")
    s = s[:maxlen].strip("-")
    return s

def norm_gov(value):
    v = (value or "").strip()
    if not v:
        return "مصر"
    if v in GOV_BY_NAME:
        return v
    if v in GOV_ALIASES:
        return GOV_ALIASES[v]
    for name in GOV_BY_NAME:
        if name.replace("أ","ا").replace("إ","ا") == v.replace("أ","ا").replace("إ","ا"):
            return name
    return v

def norm_section(value):
    v = (value or "").strip()
    if not v:
        return SECTIONS[0][0]
    if v in SECTION_BY_NAME:
        return v
    if v in SECTION_ALIASES:
        return SECTION_ALIASES[v]
    for name in SECTION_BY_NAME:
        if name.replace("أ","ا").replace("إ","ا") == v.replace("أ","ا").replace("إ","ا"):
            return name
    return v
