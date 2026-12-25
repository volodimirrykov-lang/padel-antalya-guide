"""Две цены корта (будни до 17:00 и остальное время) в текстах гида.

Тексты тем написаны под одну цену. Пока в registry нет дневной цены, apply() возвращает
текст без изменений. Как только sync_registry принесёт court_60_day, старые фразы
заменяются на новые из court_prices_2027.json; числа берутся только из registry.
"""
import json
from pathlib import Path

PHRASES = json.loads((Path(__file__).parent / "court_prices_2027.json").read_text(encoding="utf-8"))
# длинные раньше: короткая турецкая фраза входит в длинную
PHRASES.sort(key=lambda p: -len(p["old"]))
_SEP = {"en": ",", "tr": ".", "de": ".", "ru": " ", "uk": " ", "pl": " ", "es": ".", "fr": "\u202f"}


def two_prices(pricing):
    """True, если в данных есть дата начала и дневная цена на все три длительности."""
    return bool(pricing) and bool(pricing.get("valid_from")) and all(pricing.get(f"court_{m}_day{s}")
                                 for m in (60, 90, 120) for s in ("", "_pp"))


def _numbers(pricing, lang):
    out = {}
    for m in (60, 90, 120):
        for token, key in ((f"d{m}", f"court_{m}_day"), (f"e{m}", f"court_{m}")):
            for suffix, tail in (("", ""), ("p", "_pp")):
                out[token + suffix] = f"{pricing[key + tail]:,}".replace(",", _SEP[lang])
    return out


def apply(text, pricing):
    if not two_prices(pricing):
        return text
    for p in PHRASES:
        if p["old"] in text:
            text = text.replace(p["old"], p["new"].format(**_numbers(pricing, p["lang"])))
    return text
