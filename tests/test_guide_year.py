"""Год гида в одном месте (GUIDE_YEAR): владелец 25.12 22:08 «статьи 2027 обязательно», Hub п.6."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import build  # noqa: E402

RAW = json.loads((ROOT / "src" / "topics.json").read_text(encoding="utf-8"))["topics"]
PRICES = "padel-court-prices-antalya"  # год цены: {price_year}, сменится вместе с новой ценой (49e0f9, Delivery 26.12)


def _heads(t):
    for L in ["en"] + build.TOPIC_LANGS:
        src = t if L == "en" else t.get(L)
        if src:
            yield L, {k: src.get(k, "") for k in ("title", "h1", "desc")}


def test_year_not_written_by_hand():
    bad = [(t["slug"], L, k) for t in RAW
           for L, h in _heads(t) for k, v in h.items() if re.search(r"\b20(2[6-9])\b", v)]
    assert not bad, f"год в title/h1/desc пишется как {{year}}: {bad}"


def test_year_filled_from_one_place():
    titles = [h["title"] for t in build.load_topics() for _, h in _heads(t)]
    assert not any("{year}" in x for x in titles)
    assert sum(build.GUIDE_YEAR in x for x in titles) >= 50
    assert all("{year}" not in v for ui in build.T.values() for v in ui.values() if isinstance(v, str))


def test_no_placeholder_on_pages():
    left = [str(p) for p in (ROOT / "docs").rglob("index.html") if "{year}" in p.read_text(encoding="utf-8")]
    assert not left


# «Цены» рядом с годом — только вместе с новой ценой (Hub 25.12 22:31)
PRICE_WORD = re.compile(r"\b(Prices|Fiyatlar|цены|ціни|Preise|ceny|precios|prix)\b")
NEW = {"valid_from": "01.01.2027", **{f"court_{m}_day{s}": 1 for m in (60, 90, 120) for s in ("", "_pp")}}


def test_price_word_hidden_until_new_price(monkeypatch):
    monkeypatch.setattr(build, "_NEW_PRICE", False)
    t = "A[[, Prices]] ({year})"
    assert build.with_year(t) == f"A ({build.GUIDE_YEAR})"
    monkeypatch.setattr(build, "_NEW_PRICE", True)
    assert build.with_year(t) == f"A, Prices ({build.GUIDE_YEAR})"


def test_price_word_marked_wherever_year_stands():
    raw = [(t["slug"], L, h["title"]) for t in RAW for L, h in _heads(t)]
    raw += [("главная", L, ui["title"]) for L, ui in build.T.items()]
    # в сыром тексте ищем год как {year}; у главной T уже подставлен — смотрим исходник build.py
    src = (ROOT / "src" / "build.py").read_text(encoding="utf-8")
    home = re.findall(r'"title": "([^"]*\{year\}[^"]*)"', src)
    bad = [(s, L, x) for s, L, x in raw if "{year}" in x and PRICE_WORD.search(re.sub(r"\[\[.*?\]\]", "", x))]
    bad += [("главная", x) for x in home if PRICE_WORD.search(re.sub(r"\[\[.*?\]\]", "", x))]
    assert not bad, f"слово «цены» рядом с годом без [[…]]: {bad}"


def test_two_prices_switch_is_real():
    assert build.court_prices.two_prices(NEW)
    assert not build.court_prices.two_prices({"court_60": 2000})


def test_no_brackets_on_pages():
    left = [str(p) for p in (ROOT / "docs").rglob("index.html") if "[[" in p.read_text(encoding="utf-8")]
    assert not left


def test_price_page_year_follows_price(monkeypatch):
    t = "Prices ({price_year}) — {year}"
    monkeypatch.setattr(build, "_NEW_PRICE", False)
    assert build.with_year(t) == f"Prices ({int(build.GUIDE_YEAR) - 1}) — {build.GUIDE_YEAR}"
    monkeypatch.setattr(build, "_NEW_PRICE", True)
    assert build.with_year(t) == f"Prices ({build.GUIDE_YEAR}) — {build.GUIDE_YEAR}"


def test_price_page_uses_price_year():
    t = next(t for t in RAW if t["slug"] == PRICES)
    heads = dict(_heads(t))
    assert len(heads) >= 6
    assert all("{price_year}" in h["title"] and "{price_year}" in h["h1"] for h in heads.values())


def test_years_on_parsed_strings_keep_lists():
    assert build._years({"faqs": [["[[a]]", "b"], ["c", "{year}"]]}) == \
        {"faqs": [["a" if build._NEW_PRICE else "", "b"], ["c", build.GUIDE_YEAR]]}


def test_no_turkish_suffix_after_year():
    # 2026'da, но 2027'de: суффикс зависит от числа, после подставляемого года его не пишем
    src = (ROOT / "src" / "topics.json").read_text(encoding="utf-8")
    assert not re.search(r"\{(price_)?year\}'", src)


def test_home_descriptions_price_word_only_in_switch():
    """Описания 8 главных «Открытки»: слово цены — только внутри [[…]], и только про V7, не рядом с Ларой (Hub 26.12 18:28)."""
    import ast
    word = re.compile(r"(price|fiyat|цен|цін|preis|precio|prix|cen[ay])", re.I)
    src = (ROOT / "src" / "otkrytka" / "tourist" / "tr.py").read_text(encoding="utf-8")
    line = next(l for l in src.splitlines() if l.startswith("meta=r("))
    metas = list(ast.literal_eval(line[len("meta=r"):].rstrip(",")))
    trs = (ROOT / "src" / "otkrytka" / "tr" / "tr.py").read_text(encoding="utf-8")
    metas.append(re.search(r"meta='([^']*)'", trs).group(1))
    for m in metas:
        outside = re.sub(r"\[\[.*?\]\]", "", m)
        assert not word.search(outside), m
        inside = " ".join(re.findall(r"\[\[(.*?)\]\]", m))
        assert inside and "V7" in inside and "Lara" not in inside, m
    for p in [ROOT / "docs" / "index.html"] + [ROOT / "docs" / l / "index.html" for l in ("tr", "ru", "de", "es", "fr", "uk", "pl")]:
        d = re.search(r'<meta name="description" content="([^"]*)"', p.read_text(encoding="utf-8")).group(1)
        assert bool("V7" in d and word.search(d)) == bool(build._NEW_PRICE) or not build._NEW_PRICE and not word.search(d), (p, d)
