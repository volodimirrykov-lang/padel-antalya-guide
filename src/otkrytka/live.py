"""Живые данные «Открытки»: игры недели и цены берутся из источника, руками не вписываются.

Игры — тот же снимок racket.id, что у страницы турниров (tournaments_page.load_events).
Цены — clubs_data.json (синк из registry, sync_registry.py), как у таблицы цен гида.
Дни недели и строка «обновлено» считаются из дат, а не пишутся текстом.
"""
import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SRC))
import tournaments_page as tp  # noqa: E402

DOCS = SRC.parent / "docs"
# крупные лица в кадре: по умолчанию не ставим, пока нет согласия (Настя); OTK_FACES=1 — включить
FACES = os.environ.get("OTK_FACES") == "1"
# дата, когда факты главных (часы, корты, адреса, ссылки клубов) правда сверяли с источниками:
# предвыпускная проверка 26.12.2026 (Hub). Менять ТОЛЬКО после новой сверки, не днём сборки (Hub 26.12 17:32).
FACTS_CHECKED = "26.12.2026"
from build import WA_PHONE  # noqa: E402  телефон клуба — один источник с гидом
WA = f"https://wa.me/{WA_PHONE}"
LG = ["en", "tr", "ru", "de", "es", "fr", "uk", "pl"]

# Особые дни клуба V7 (Демид 26.12 17:46; «да» Hub 17:57): строка рядом с часами, видна с SHOW_FROM
# по сам день включительно, потом исчезает при очередной пересборке (крон 7:05/12:05/17:05).
# Только про V7; 31.12 — не писать, пока нет решения.
CLOSED = {"2027-01-01": {"show_from": "2026-12-28", "text": {
    "en": "Closed on 1 January.", "tr": "1 Ocak'ta kapalıyız.", "ru": "1 января клуб закрыт.",
    "de": "Am 1. Januar geschlossen.", "es": "Cerrado el 1 de enero.", "fr": "Fermé le 1er janvier.",
    "uk": "1 січня клуб зачинено.", "pl": "1 stycznia nieczynne."}}}


def closed_note(lang, today=None):
    """Текст «закрыто» на сегодня или ''. today — date или 'YYYY-MM-DD' (для тестов)."""
    d = str(today or os.environ.get("OTK_TODAY") or dt.date.today())  # OTK_TODAY — только для просмотра
    return " ".join(v["text"][lang] for day, v in sorted(CLOSED.items()) if v["show_from"] <= d <= day)
# префикс языка на padelantalya.org: английский в корне
PREFIX = {l: ("" if l == "en" else l + "/") for l in LG}

_WD = {  # пн..вс
    "en": "Mon Tue Wed Thu Fri Sat Sun", "tr": "Pzt Sal Çar Per Cum Cmt Paz",
    "ru": "Пн Вт Ср Чт Пт Сб Вс", "de": "Mo Di Mi Do Fr Sa So",
    "es": "Lun Mar Mié Jue Vie Sáb Dom", "fr": "Lun Mar Mer Jeu Ven Sam Dim",
    "uk": "Пн Вт Ср Чт Пт Сб Нд", "pl": "Pon Wt Śr Czw Pt Sob Nd"}
WD = {l: v.split() for l, v in _WD.items()}
WD_TR_FULL = "Pazartesi Salı Çarşamba Perşembe Cuma Cumartesi Pazar".split()
_UPD = {"en": "updated {d}, {t}", "tr": "güncellendi: {d}, {t}", "ru": "обновлено {d}, {t}",
        "de": "Stand: {d}., {t}", "es": "actualizado {d}, {t}", "fr": "mis à jour {d}, {t}",
        "uk": "оновлено {d}, {t}", "pl": "aktualizacja {d}, {t}"}
_EMOJI = re.compile(r"[^\w\s&+/().,:'’-]+", re.UNICODE)


def games(days=5):
    """Игры ближайших `days` дней в формате макета: date, from, to, title, free, label, url."""
    if os.environ.get("OTK_SNAP"):  # тесты подменяют снимок
        tp.SNAP = Path(os.environ["OTK_SNAP"])
    events, gen, _ = tp.load_events()
    first = dt.datetime.now(tp.ANTALYA).date()
    out = []
    for e in events:
        if (e["start"].date() - first).days >= days:
            continue
        known = e["slots"] > 0
        out.append({
            "date": e["start"].strftime("%Y-%m-%d"), "from": e["start"].strftime("%H:%M"),
            "to": e["end"] or "", "title": re.sub(r"\s+", " ", _EMOJI.sub("", e["title"])).strip(),
            # мест не знаем — «запись открыта», не «нет мест»
            "free": e["free"] if known else 1, "label": str(e["free"]) if known else "",
            "url": e["link"] or WA,  # нет ссылки записи — WhatsApp клуба
        })
    return out, gen.astimezone(tp.ANTALYA)


def day_names(dates, lang, full=False):
    names = WD_TR_FULL if full else WD[lang]
    return {d: names[dt.date.fromisoformat(d).weekday()] for d in dates}


def updated(gen, lang):
    return _UPD[lang].format(d=gen.strftime("%d.%m"), t=gen.strftime("%H:%M"))


def prices():
    """[(минуты, с человека, корт)] из clubs_data.pricing; нет цен — исключение, страницу не собираем."""
    clubs = json.loads((SRC / "clubs_data.json").read_text(encoding="utf-8"))
    clubs = clubs.get("clubs", clubs) if isinstance(clubs, dict) else clubs
    pr = next(c for c in clubs if c.get("primary"))["pricing"]
    rows = [(m, pr[f"court_{m}_pp"], pr[f"court_{m}"]) for m in (60, 90, 120)]
    for m, pp, court in rows:
        assert pp * 4 == court, (m, pp, court)  # цена с человека — ровно корт на четверых
    return rows


def lesson_price():
    """Цена урока 60 минут из того же clubs_data.pricing, что и корт (ключ lesson_60). Ключа нет — None: на странице «цену скажем в WhatsApp»."""
    clubs = json.loads((SRC / "clubs_data.json").read_text(encoding="utf-8"))
    clubs = clubs.get("clubs", clubs) if isinstance(clubs, dict) else clubs
    return next(c for c in clubs if c.get("primary"))["pricing"].get("lesson_60")


def guide_href(slug, lang):
    """Ссылка на статью гида: на языке страницы, если она есть в docs/, иначе английская."""
    if (DOCS / PREFIX[lang] / slug / "index.html").exists():
        return f"https://padelantalya.org/{PREFIX[lang]}{slug}/", True
    return f"https://padelantalya.org/{slug}/", lang == "en"


def page_url(lang):
    return f"https://padelantalya.org/{PREFIX[lang]}"


def rel(src, dst):
    """Ссылка между главными по относительному пути: работает и на проверочном адресе."""
    up = "" if src == "en" else "../"
    return up + PREFIX[dst] if PREFIX[dst] or up else "./"


import build as _gb  # noqa: E402  разметка клубов и og — та же, что у действующей главной (правка 9)
CLUB = next(c for c in _gb.CLUBS if c.get("primary"))
MAPS = "https://www.google.com/maps/search/?api=1&query=" + __import__("urllib.parse").parse.quote_plus("V7 Padel Antalya, " + CLUB["address"])  # точной ссылки на карточку ещё нет (факт у клуба)


def head_extra(lang, title, desc, h1):
    """og и JSON-LD (Article + ItemList клубов) как на действующей главной гида."""
    from html import escape as e
    u = page_url(lang)
    og = (f'<meta property="og:title" content="{e(title)}"><meta property="og:type" content="website"><meta property="og:url" content="{u}">'
          '<meta property="og:image" content="https://padelantalya.org/og-banner.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">'
          f'<meta property="og:description" content="{e(desc)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://padelantalya.org/og-banner.png">')
    pp = dict(name="Padel Park Lara", primary=False, area="Lara · Muratpaşa", address="Padel Park Lara, Lara, Muratpaşa, Antalya", website="https://padelpark.tr/padel-park-lara/")
    pe = dict(name="Padel Park Efeler", primary=False, area="Kepez", address="Padel Park Efeler, Kepez, Antalya", website="https://padelpark.tr/padel-park-efeler/")
    keep = _gb.CLUBS
    try:  # слово владельца 26.12 10:33: на новой главной V7, Padel Park Lara, Padel Park Efeler; живой гид не трогаем
        _gb.CLUBS = [CLUB, pp, pe]
        js = _gb.schema_jsonld({"h1": h1}).replace("\n", "")
    finally:
        _gb.CLUBS = keep
    return og + js


def contact_line():
    """Подвал (правка 4): адрес, телефон ссылкой tel:, Instagram — из clubs_data, как в гиде."""
    tel = "+" + WA_PHONE
    ph = re.sub(r"(\+90) (\d{3}) (\d{3}) (\d{2})(\d{2})", r"\1 \2 \3 \4 \5", CLUB["phone"])
    ig = CLUB["instagram"]
    return (f'V7 Padel Antalya · {CLUB["address"]} · <a href="tel:{tel}">{ph}</a> · '
            f'<a href="https://www.instagram.com/{ig}/">@{ig}</a>')
