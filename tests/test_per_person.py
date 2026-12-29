"""Цена с человека первой, корт ниже; сумма с человека — ровно корт / 4 (владелец 25.12 20:57)."""
import json
import re
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import court_prices as cp  # noqa: E402
import per_person as pp  # noqa: E402

ONE = {"court_60": 2000, "court_60_pp": 500, "court_90": 3000, "court_90_pp": 750, "court_120": 4000, "court_120_pp": 1000}
TWO = {**ONE, "court_60": 2500, "court_60_pp": 625, "court_60_day": 2200, "court_60_day_pp": 550,
       "court_90_day": 3300, "court_90_day_pp": 825, "court_120_day": 4400, "court_120_day_pp": 1100,
       "valid_from": "01.01.2027"}
LANGS = ["en", "tr", "ru", "uk", "de", "pl", "es", "fr"]


def strings(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from strings(v)
    elif isinstance(x, str):
        yield x


TOPICS = list(strings(json.loads((SRC / "topics.json").read_text(encoding="utf-8"))))


@pytest.mark.parametrize("key", ["court_60_pp", "court_90_pp", "court_120_pp", "court_60_day_pp"])
def test_wrong_per_person_stops_build(key):
    with pytest.raises(SystemExit):
        pp.check({**TWO, key: TWO[key] + 10})


def test_per_person_comes_before_court_in_topics():
    # в каждом предложении с ценой корта сумма с человека стоит раньше суммы корта
    for s in TOPICS:
        for sent in re.split(r"(?<=[.!?])\s", s):
            court = re.search(r"\{court_(60|90|120)(\|.)?\}", sent)
            if court:
                person = re.search(r"\{court_(60|90|120)_pp(\|.)?\}", sent)
                assert person and person.start() < court.start(), sent


def test_per_person_comes_before_court_in_2027_phrases():
    for p in cp.PHRASES:
        for m in ("60", "90", "120"):
            for x in ("d", "e"):
                if "{" + x + m + "}" in p["new"]:
                    assert "{" + x + m + "p}" in p["new"] and p["new"].index("{" + x + m + "p}") < p["new"].index("{" + x + m + "}"), p["new"]


@pytest.mark.parametrize("lang", LANGS)
def test_line_puts_person_first_and_says_four(lang):
    for pricing, person, court in ((ONE, "500", "2"), (TWO, "550", "2")):
        s = pp.line(lang, pricing)
        assert s.index(person) < s.index(court + {"en": ",", "tr": ".", "de": ".", "es": "."}.get(lang, {"fr": "\u202f"}.get(lang, " ")))
        assert re.search(r"four|dört|вчетвер|вчотир|zu viert|czwórk|cuatro|quatre", s), s


@pytest.mark.parametrize("lang", ["en", "tr", "ru", "uk", "de", "pl"])
def test_price_page_description_from_registry(lang):
    assert "500" in pp.desc(lang, ONE) and "550" in pp.desc(lang, TWO) and "625" in pp.desc(lang, TWO)


THREE = {**TWO, "court_60_early": 1600, "court_60_early_pp": 400, "court_90_early": 2400, "court_90_early_pp": 600,
         "court_120_early": 3200, "court_120_early_pp": 800}


@pytest.mark.parametrize("lang", LANGS)
def test_three_prices_line_morning_first(lang):
    s = pp.line(lang, THREE)
    assert s.index("400") < s.index("550") < s.index("625") and "10" in s, s
    if lang in pp.DESC:
        d = pp.desc(lang, THREE)
        assert d.index("400") < d.index("550") < d.index("625"), d


def test_wrong_early_per_person_stops_build():
    with pytest.raises(SystemExit):
        pp.check({**THREE, "court_90_early_pp": 601})


@pytest.mark.parametrize("lang", ["en", "tr", "ru", "uk", "de", "pl"])
def test_price_table_three_columns_and_ticket(lang, monkeypatch):
    import build
    sys.path.insert(0, str(SRC / "otkrytka" / "inner"))
    import temy
    clubs = [{**c, "pricing": THREE} if c.get("primary") else c for c in build.CLUBS]
    monkeypatch.setattr(build, "CLUBS", clubs)
    h = build.price_table(lang)
    early, day, eve, _ = build.PRICE_PERIODS_THREE[lang]
    assert h.count("<th>") == 4 and h.index(early) < h.index(day) < h.index(eve), h[:400]
    assert h.index("400 TL") < h.index("550 TL") < h.index("625 TL")
    assert "<td>" in temy.cennik(lang) or "data-l" in temy.cennik(lang)


HOLIDAY_WORDS = re.compile(r"holiday|праздн|tatil|свят|Feiertag|święt|festiv|férié", re.I)


def test_no_holiday_word_anywhere(monkeypatch):
    # Delivery и hub-agents 29.12: слова «праздники» нет ни в одном языке (вкл. de, pl) — ни в таблице цен
    # (две и три цены), ни в строках главных, ни в запасных фразах тем
    import build
    phrases = json.loads((SRC / "court_prices_2027.json").read_text(encoding="utf-8"))
    for p in phrases:
        for k in ("new", "new3"):
            assert not HOLIDAY_WORDS.search(p[k]), (p["lang"], k, p[k])
    for name in ("LINE_TWO", "LINE_THREE", "DESC_TWO", "DESC_THREE"):
        for lang, text in getattr(pp, name, {}).items():
            assert not HOLIDAY_WORDS.search(text), (name, lang, text)
    for table in (build.PRICE_PERIODS, build.PRICE_PERIODS_THREE):
        for lang, cells in table.items():
            assert not HOLIDAY_WORDS.search(" ".join(cells)), lang
    for pricing in (TWO, THREE):
        clubs = [{**c, "pricing": pricing} if c.get("primary") else c for c in build.CLUBS]
        monkeypatch.setattr(build, "CLUBS", clubs)
        for lang in ("en", "tr", "ru", "uk", "de", "pl", "es", "fr"):
            assert not HOLIDAY_WORDS.search(build.price_table(lang)), lang
            assert not HOLIDAY_WORDS.search(pp.desc(lang, pricing) or ""), lang
    sys.path.insert(0, str(SRC / "otkrytka"))
    import live
    for name, table in vars(live).items():
        if isinstance(table, dict) and table and all(isinstance(v, tuple) for v in table.values()):
            for lang, cells in table.items():
                assert not HOLIDAY_WORDS.search(" ".join(map(str, cells))), (name, lang)
    assert not hasattr(cp, "HOLIDAYS")


def test_three_price_terms_say_weekday_at_17():
    # Delivery 28.12 10:27: в выходные в 17:00 цена не меняется — «через 17:00» только «в будни»
    import build
    word = {"en": "on a weekday", "tr": "hafta içi 17", "ru": "в будни через 17", "de": "werktags", "pl": "w dni robocze", "uk": "в будні через 17"}
    for lang, w in word.items():
        assert w in build.PRICE_PERIODS_THREE[lang][3], lang


@pytest.mark.parametrize("lang", ["en", "tr", "ru", "uk", "de", "pl"])
def test_every_per_person_price_has_court_nearby(lang):
    # владелец 28.12 (1016), Delivery 10:38: цена с человека, рядом (в скобках или ниже) — весь корт
    d = pp.desc(lang, THREE)
    for person, court in (("400", "1"), ("550", "2"), ("625", "2")):
        tail = d[d.index(person + " TL"):]
        assert re.search(r"\(\D*" + court + r"[ .,\u00a0]?\d00\)", tail[:60]), (lang, person, d)
