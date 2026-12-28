"""Две или три цены корта в текстах гида: будни до 17:00 и остальное время; с 2027 ещё утренняя до 10:00.

Тексты тем написаны под одну цену. Пока в registry нет дневной цены, apply() возвращает
текст без изменений. Как только sync_registry принесёт court_60_day, старые фразы
заменяются на новые из court_prices_2027.json; числа берутся только из registry.
"""
import json
from pathlib import Path

PHRASES = json.loads((Path(__file__).parent / "court_prices_2027.json").read_text(encoding="utf-8"))
# длинные раньше: короткая турецкая фраза входит в длинную
PHRASES.sort(key=lambda p: -len(p["old"]))
# Праздники в трёх ценах (Delivery 28.12 10:05): Демида спросят 29.12; без ответа до 30.12 18:00 — без слова
# «праздники». True — в таблице цен «выходные и праздники с 10:00». Фразы тем и строки главных нейтральны
# («в остальное время») и от этого не зависят.
HOLIDAYS = False
_SEP = {"en": ",", "tr": ".", "de": ".", "ru": " ", "uk": " ", "pl": " "}


def two_prices(pricing):
    """True, если в данных есть дата начала и дневная цена на все три длительности."""
    return bool(pricing) and bool(pricing.get("valid_from")) and all(pricing.get(f"court_{m}_day{s}")
                                 for m in (60, 90, 120) for s in ("", "_pp"))


def three_prices(pricing):
    """True, если к двум ценам есть утренняя (до 10:00 каждый день) на все три длительности.

    Утренняя цена — проба Демида 28.12 (до 31.03.2027). Блок неполный — утреннюю не называем,
    тексты остаются на двух ценах (sync_registry это и не пропустит)."""
    return two_prices(pricing) and all(pricing.get(f"court_{m}_early{s}")
                                       for m in (60, 90, 120) for s in ("", "_pp"))


def _numbers(pricing, lang):
    out = {}
    pairs = [("d", "_day"), ("e", "")] + ([("a", "_early")] if three_prices(pricing) else [])
    for m in (60, 90, 120):
        for token, key in ((f"{t}{m}", f"court_{m}{k}") for t, k in pairs):
            for suffix, tail in (("", ""), ("p", "_pp")):
                out[token + suffix] = f"{pricing[key + tail]:,}".replace(",", _SEP[lang])
    return out


def apply(text, pricing):
    if not two_prices(pricing):
        return text
    tpl = "new3" if three_prices(pricing) else "new"
    for p in PHRASES:
        if p["old"] in text:
            text = text.replace(p["old"], p[tpl].format(**_numbers(pricing, p["lang"])))
    return text
