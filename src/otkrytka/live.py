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
# Только про V7. 31.12 — сокращённый день 08–17 (Демид 30.12 11:16, «да» Hub 17:43, 261230-1746-ea5a16): opens/closes в записи.
def _closed():
    """Особые дни — ОДНО место: src/clubs_data.json → V7 closed_days {дата: {show_from, text{язык}}} (Dev 26.12)."""
    cd = json.loads((SRC / "clubs_data.json").read_text(encoding="utf-8"))
    return next(c for c in cd["clubs"] if c.get("primary")).get("closed_days") or {}


CLOSED = _closed()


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
        if e.get("closed"):  # запись закрыта (V7 Open после signup_until): на главных не приглашаем вовсе (Codex P2 #127731)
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


def _pricing():
    if os.environ.get("OTK_PRICING"):  # только тесты: подменённые цены, как OTK_SNAP для игр
        return json.loads(Path(os.environ["OTK_PRICING"]).read_text(encoding="utf-8"))
    clubs = json.loads((SRC / "clubs_data.json").read_text(encoding="utf-8"))
    clubs = clubs.get("clubs", clubs) if isinstance(clubs, dict) else clubs
    return next(c for c in clubs if c.get("primary"))["pricing"]


def _rows(pr, s=""):
    rows = [(m, pr[f"court_{m}{s}_pp"], pr[f"court_{m}{s}"]) for m in (60, 90, 120)]
    for m, pp, court in rows:
        assert pp * 4 == court, (m, s, pp, court)  # цена с человека — ровно корт на четверых
    return rows


def prices():
    """[(минуты, с человека, корт)] из clubs_data.pricing; нет цен — исключение, страницу не собираем.
    Главная (крупная) цена на главных — вечер будней и выходные, пара владельца «600 с человека · 2 400 корт»
    (02.01.2027: 550 без времени читалось как цена на любой час). Одна цена в данных — она."""
    return _rows(_pricing())


def prices_day():
    """Дневная цена будней (до 17:00, при трёх ценах — 10:00–17:00) [(минуты, с человека, корт)]; одна цена — None."""
    pr = _pricing()
    return _rows(pr, "_day") if court_prices.two_prices(pr) else None


def prices_early():
    """Цена до 10:00 каждый день [(минуты, с человека, корт)] (с 01.01.2027, Демид 28.12); нет утренней — None."""
    pr = _pricing()
    return _rows(pr, "_early") if court_prices.three_prices(pr) else None


# Подписи двух цен на главной: (крупная цена, строка ниже). Слова — как в таблице цен гида (build.PRICE_PERIODS)
# и в per_person.LINE_TWO; es/fr — из LINE_TWO, ждут сверки CMO.
PERIODS = {
    "en": ("Weekdays before 17:00", "From 17:00, at weekends"),
    "tr": ("Hafta içi 17:00'ye kadar", "Hafta içi 17:00'den itibaren, hafta sonları"),
    "ru": ("Будни до 17:00", "С 17:00, в выходные"),
    "uk": ("Будні до 17:00", "З 17:00, у вихідні"),
    "de": ("Mo–Fr vor 17:00 Uhr", "Ab 17:00 Uhr, am Wochenende"),
    "pl": ("Dni robocze do 17:00", "Od 17:00, w weekendy"),
    "es": ("De lunes a viernes antes de las 17:00", "A partir de las 17:00, fines de semana"),
    "fr": ("En semaine avant 17\u00a0h", "À partir de 17\u00a0h, le week-end"),
}


# Подпись утренней цены (третья цена, с 01.01.2027): одинакова во все дни
EARLY = {"en": "Before 10:00, every day", "tr": "Her gün 10:00'a kadar", "ru": "До 10:00, каждый день",
         "uk": "До 10:00, щодня", "de": "Täglich vor 10:00 Uhr", "pl": "Codziennie do 10:00",
         "es": "Todos los días antes de las 10:00", "fr": "Tous les jours avant 10\u00a0h"}
# при трёх ценах дневная — с 10:00, остальное время — вечер будней и весь день выходных с 10:00
PERIODS_THREE = {
    "en": ("Weekdays 10:00–17:00", "Other times"),
    "tr": ("Hafta içi 10:00–17:00", "Diğer saatlerde"),
    "ru": ("Будни 10:00–17:00", "В остальное время"),
    "uk": ("Будні 10:00–17:00", "В інший час"),
    "de": ("Mo–Fr 10:00–17:00 Uhr", "Zu allen anderen Zeiten"),
    "pl": ("Dni robocze 10:00–17:00", "W pozostałych godzinach"),
    "es": ("De lunes a viernes de 10:00 a 17:00", "El resto del tiempo"),
    "fr": ("En semaine de 10\u00a0h à 17\u00a0h", "Le reste du temps"),
}


# корт и налог рядом с обеими ценами (CMO 27.12, условия Legal: «вчетвером», цена корта тем же размером, KDV)
COURT_W = {"en": "court", "tr": "kort", "ru": "корт", "uk": "корт", "de": "Platz", "pl": "kort", "es": "pista", "fr": "terrain"}
VAT = {"en": "VAT included", "tr": "KDV dahil", "ru": "С KDV", "uk": "З KDV", "de": "Inkl. MwSt", "pl": "Z VAT",
       "es": "IVA incluido", "fr": "TVA comprise"}


# подпись крупной цены при трёх ценах (CMO 02.01 09:55): «с 17:00, в выходные» читалось как «все выходные 600»,
# а до 10:00 в выходные — утренняя цена. При двух ценах утра нет — там PERIODS[lang][1].
MAIN_THREE = {
    "en": "Weekdays from 17:00, weekends from 10:00",
    "tr": "Hafta içi 17:00'den, hafta sonu 10:00'dan itibaren",
    "ru": "Будни с 17:00, выходные с 10:00",
    "uk": "Будні з 17:00, вихідні з 10:00",
    "de": "Mo–Fr ab 17:00 Uhr, am Wochenende ab 10:00 Uhr",
    "pl": "Dni robocze od 17:00, weekendy od 10:00",
    "es": "De lunes a viernes desde las 17:00, fines de semana desde las 10:00",
    "fr": "En semaine à partir de 17\u00a0h, le week-end à partir de 10\u00a0h",
}


def main_label(lang):
    """Подпись времени у крупной цены: три цены — MAIN_THREE, две — «с 17:00, в выходные»; одна цена — пусто."""
    if not prices_day():
        return ""
    return MAIN_THREE[lang] if prices_early() else PERIODS[lang][1]


def hero_pair(lang, after_stamp=True):
    """Первый экран главной: к крупной цене с человека — корт и время; ниже мелко утро и день со своим временем.
    Одна цена в данных — пусто (страница как раньше). Числа статичны: в первом экране длительность не меняется.
    after_stamp: на 7 языках строка идёт за штампом цены (order:3, как у .pst); у турецкой штампа нет."""
    day = prices_day()
    if not day:
        return ""
    (_, mp, mc), (_, dp, dc), early = prices()[0], day[0], prices_early()
    k = COURT_W[lang]
    small = (f'{EARLY[lang]}: {early[0][1]}&nbsp;₺ ({k} {early[0][2]}&nbsp;₺) · ' if early else '')
    small += f'{(PERIODS_THREE if early else PERIODS)[lang][0]}: {dp}&nbsp;₺ ({k} {dc}&nbsp;₺)'
    return (f'<p class="pst2" style="{"order:3;" if after_stamp else ""}margin:8px 0 0;font-size:15px;line-height:1.3;font-weight:700">'
            f'{main_label(lang)} · {k} {mc}&nbsp;₺<br><span style="font-weight:600;font-size:13px">{small}</span></p>')


def two_line(lang):
    """Строка под крупной ценой при двух ценах: каждая цена со своим временем, с человека и корт; одна цена — пусто.
    Крупно — вечер (data-q/data-c, как у крупной цены); дневная — data-e/data-ec, утро — data-a/data-ac;
    все метки обновляет общий JS при смене длительности."""
    day = prices_day()
    if not day:
        return ""
    (_, mp, mc), (_, dp, dc) = prices()[0], day[0]
    early = prices_early()
    dlab, rest = (PERIODS_THREE if early else PERIODS)[lang]
    k = COURT_W[lang]
    a = (f'{EARLY[lang]}: <b><span data-a>{early[0][1]}</span>&nbsp;₺</b> ({k} <span data-ac>{early[0][2]}</span>&nbsp;₺). '
         if early else '')
    return (f'<p class="pr2" style="margin:0 0 14px">{a}{dlab}: <b><span data-e>{dp}</span>&nbsp;₺</b> ({k} <span data-ec>{dc}</span>&nbsp;₺). '
            f'{rest}: <b><span data-q>{mp}</span>&nbsp;₺</b> ({k} <span data-c>{mc}</span>&nbsp;₺). {VAT[lang]}.</p>')


def two_js(idx):
    """Кусок JS: при смене длительности обновить дневную цену и корт (data-e), утро (data-a); одна цена — пусто."""
    return ((f";$('[data-e]',e=>e.textContent=P[{idx}][3]);$('[data-ec]',e=>e.textContent=P[{idx}][4])"
             if prices_day() else "")
            + (f";$('[data-a]',e=>e.textContent=P[{idx}][5]);$('[data-ac]',e=>e.textContent=P[{idx}][6])"
               if prices_early() else ""))


def pj_rows():
    """Строки калькулятора: (минуты, с человека, корт, день с человека, день корт, утро с человека, утро корт);
    первая пара — крупная цена (вечер при двух-трёх ценах); нет второй или третьей цены — соответствующие None."""
    day, early = prices_day(), prices_early()
    return [(m, pp, c, *(day[i][1:] if day else (None, None)), *(early[i][1:] if early else (None, None)))
            for i, (m, pp, c) in enumerate(prices())]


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


import court_prices  # noqa: E402  две цены корта: условие то же, что в темах гида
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
