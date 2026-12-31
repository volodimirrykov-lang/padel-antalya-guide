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
