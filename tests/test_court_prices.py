"""Две цены корта: до смены прайса тексты прежние, после смены старых чисел нет."""
import json
import re
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
import court_prices as cp  # noqa: E402

ONE = {"court_60": 2000, "court_60_pp": 500, "court_90": 3000, "court_90_pp": 750, "court_120": 4000, "court_120_pp": 1000}
TWO = {"court_60": 2500, "court_60_pp": 625, "court_90": 3760, "court_90_pp": 940, "court_120": 5000, "court_120_pp": 1250,
       "court_60_day": 2200, "court_60_day_pp": 550, "court_90_day": 3300, "court_90_day_pp": 825,
       "court_120_day": 4400, "court_120_day_pp": 1100, "valid_from": "01.01.2027"}
OLD_PRICE = re.compile(r"(?<![\d.,])(?<!\d )(?:[234][., ]?000|500)(?= ?(?:TL|₺))")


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


def test_one_price_leaves_text_untouched():
    assert all(cp.apply(s, ONE) == s and cp.apply(s, None) == s for s in TOPICS)


def test_partial_daytime_leaves_text_untouched():
    part = {k: v for k, v in TWO.items() if k != "court_90_day_pp"}
    assert all(cp.apply(s, part) == s for s in TOPICS)


def test_no_start_date_leaves_text_untouched():
    undated = {k: v for k, v in TWO.items() if k != "valid_from"}
    assert all(cp.apply(s, undated) == s for s in TOPICS)


def test_every_evening_price_names_holidays():
    word = {"en": "public holidays", "tr": "resmî tatil", "ru": "праздники", "uk": "свята", "de": "Feiertag", "pl": "święta"}
    assert [p["new"] for p in cp.PHRASES if "{e60}" in p["new"] and word[p["lang"]] not in p["new"]] == []


def test_evening_price_names_the_border_not_the_evening():
    border = {"en": "from 17:00", "tr": "17:00'den itibaren", "ru": "с 17:00", "uk": "з 17:00", "de": "ab 17:00", "pl": "od 17:00"}
    assert [p["new"] for p in cp.PHRASES if "{e60}" in p["new"] and border[p["lang"]] not in p["new"]] == []


def test_no_price_comparison_with_europe_and_tax_named():
    text = " ".join(cp.apply(s, TWO) for s in TOPICS)
    assert not re.search(r"European standards|European club|Avrupa standart|Avrupa'daki kulüp|Avrupa'ya|европейским меркам|Западной Европы"
                         r"|європейськими|Західної Європи|europäischen Maßst|westeuropäisch|standardy europ|Europy Zachodniej", text)
    assert [p["new"] for p in cp.PHRASES if "{e60}" in p["new"] and not re.search("VAT|KDV|MwSt", p["new"])] == []


def test_every_phrase_is_still_in_topics():
    assert [p["old"] for p in cp.PHRASES if not any(p["old"] in s for s in TOPICS)] == []


def test_no_single_price_phrase_left_after_switch():
    # с #15 в topics.json цена корта — токен {court_60…}; после включения двух цен ни одной фразы
    # с одной ценой не остаётся, и незаполненных токенов новых фраз тоже
    assert any("{court_60" in s for s in TOPICS)
    out = [cp.apply(s, TWO) for s in TOPICS]
    assert [p["old"] for p in cp.PHRASES if any(p["old"] in s for s in out)] == []
    assert not any(re.search(r"\{[de]\d+p?\}", s) for s in out)


def test_per_person_never_without_court_price():
    """Legal 26.12: у каждой суммы с человека в той же фразе цена корта той же длительности и времени."""
    bad = []
    for i, p in enumerate(cp.PHRASES):
        for tok in set(re.findall(r"\{([de](?:60|90|120))p\}", p["new"])):
            if "{" + tok + "}" not in p["new"]:
                bad.append((p["lang"], tok, p["new"][:60]))
    assert not bad, bad


def test_no_court_token_left_after_switch():
    # Codex #126842: после включения двух цен ни в одном тексте тем не остаётся {court_*} —
    # иначе страница покажет одну цену без дневной (так было с Сарысу tr/ru в #44)
    left = [s[:120] for s in (cp.apply(s, TWO) for s in TOPICS) if re.search(r"\{court_", s)]
    assert left == []


THREE = {**TWO, "court_60_early": 1600, "court_60_early_pp": 400, "court_90_early": 2400, "court_90_early_pp": 600,
         "court_120_early": 3200, "court_120_early_pp": 800}


def test_three_prices_name_morning_and_all_three_numbers():
    morning = {"en": "before 10:00", "tr": "10:00'a kadar", "ru": "до 10:00", "uk": "до 10:00", "de": "vor 10:00", "pl": "do 10:00"}
    for p in cp.PHRASES:
        assert morning[p["lang"]] in p["new3"] and "10:00–17:00" in p["new3"], p["new3"]
        assert not re.search(r"before 17:00|до 17:00|vor 17:00|do 17:00|17:00'ye kadar", p["new3"]), p["new3"]
        assert p["new3"].count("{a") == p["new3"].count("{d") == p["new3"].count("{e")
    text = " ".join(cp.apply(s, THREE) for s in TOPICS)
    assert "400 TL" in text and "550 TL" in text and "625 TL" in text
    assert not re.search(r"\{[ade]\d+p?\}", text)


def test_partial_early_keeps_two_prices():
    part = {k: v for k, v in THREE.items() if k != "court_120_early_pp"}
    assert all(cp.apply(s, part) == cp.apply(s, TWO) for s in TOPICS)
