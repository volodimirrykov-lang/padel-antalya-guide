#!/usr/bin/env python3
"""Суммы в лирах — только из реестра (Security 25.12, «проверка цен» гида).

Каждая сумма рядом со знаком или кодом лиры (₺, TL, TRY) на собранных страницах (docs/**/*.html,
docs/llms.txt) и в src/topics.json должна быть среди цен V7 из src/clubs_data.json → price_points
(их пишет sync_registry.py из registry). Любая другая — отказ. Так старая цена, которой в реестре
уже нет, не уходит на сайт ни при ручной правке, ни при еженедельной пересборке.
Текст перед поиском нормализуется как в check_phones (NFKC, без невидимых знаков, HTML-сущности).
Запуск: check_prices.py [--staged | --selftest]. Без флага читает рабочую копию (все файлы).
Вызывает .git-hooks/pre-commit.
"""
import html
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_INVISIBLE = re.compile("[\u00ad\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\x00]")
_NUM = r"\d{1,3}(?:[ .,]\d{3})+(?:[.,]\d{2})?|\d+(?:[.,]\d{2})?"
# код или название лиры: ₺, TL (любой регистр), TRY (только заглавными — иначе английское «try»),
# лира/лір/lira/Türk Lirası на языках гида (Security 25.12: «1800 лир», «1800 lira», «1800 tl»)
_CUR = r"(?:₺|[Tt][Ll]|TRY|Türk\s+[Ll]irası|[Ll]ira(?:sı|s)?|лир[аыу]?|лір[аи]?)"
_RANGE = r"(?:\s?(?:[–—-]|/)\s?|\s(?:to|до|bis|a|ile)\s)"
AMOUNT = re.compile(
    rf"(?<![\d.,])(?:({_NUM})(?:{_RANGE}({_NUM}))?\s?{_CUR}(?![A-Za-zА-Яа-яІіЇї])"
    rf"|(?<![A-Za-z]){_CUR}\s?({_NUM})(?:{_RANGE}({_NUM}))?)(?![\d])"
)
_TAG = re.compile(r"<[^>]{0,400}>")
# вшитые шрифты и картинки (data:…;base64,…): в base64 встречается «…8tL6…» — это не сумма (Hub 26.12)
# без пробелов в классе: иначе «…base64,AAA 1800 TL» съедал бы и сумму после данных (Dev 26.12)
_DATA_URI = re.compile(r"data:[\w.+/-]*(?:;[\w.+-]+=[^;,\s]*)*;base64,[A-Za-z0-9+/=]+")
_LD = re.compile(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', re.S | re.I)
_LD_PRICE = ("price", "lowPrice", "highPrice", "minPrice", "maxPrice")


def normalize(text):
    return _INVISIBLE.sub("", unicodedata.normalize("NFKC", html.unescape(text)))


def to_int(raw):
    raw = re.sub(r"[.,]\d{2}$", "", raw) if re.search(r"[.,]\d{2}$", raw) else raw
    return int(re.sub(r"[ .,]", "", raw))


def _ld_amounts(text):
    """Цены в JSON-LD с priceCurrency TRY: "price":"1800" и т.п."""
    out = []

    def walk(o):
        if isinstance(o, dict):
            if str(o.get("priceCurrency", "")).upper() == "TRY":
                for k in _LD_PRICE:
                    v = o.get(k)
                    if v is not None and re.fullmatch(r"\s*\d+(?:\.\d+)?\s*", str(v)):
                        out.append((int(float(v)), f'"{k}":"{v}" TRY'))
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for block in _LD.findall(text):
        try:
            walk(json.loads(block))
        except ValueError:
            for m in re.finditer(r'"(?:%s)"\s*:\s*"?(\d+)' % "|".join(_LD_PRICE), block):
                if "TRY" in block:
                    out.append((int(m.group(1)), m.group(0)))
    return out


def amounts(text):
    """[(число, как написано)] — суммы в лирах, включая оба края диапазона и JSON-LD."""
    text = _DATA_URI.sub(" ", text)
    out = _ld_amounts(text)
    plain = _TAG.sub(" ", normalize(text))
    plain = re.sub(r"[ \t]{2,}", " ", plain)
    for m in AMOUNT.finditer(plain):
        for raw in m.groups():
            if raw:
                out.append((to_int(raw), m.group(0).strip()))
    return out


def foreign(text, allowed):
    return [w for n, w in amounts(text) if n not in allowed]


def court_by_hand(text, pricing):
    """Цена корта в текстах тем — только меткой {court_…} из registry (d8d707); число рукой — отказ (Hub 25.12)."""
    court = {int(v) for k, v in pricing.items() if k.startswith("court_") and str(v).isdigit()}
    return [f"{w} — цена корта числом, нужна метка {{court_…}}" for n, w in amounts(text) if n in court]


def checked(path):
    return (path == "src/topics.json" or path == "docs/llms.txt"
            or (path.startswith("docs/") and path.endswith(".html")))


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def main(staged):
    read = (lambda p: git("show", f":{p}")) if staged else (lambda p: (ROOT / p).read_text(encoding="utf-8"))
    v7 = next(c for c in json.loads(read("src/clubs_data.json"))["clubs"] if c.get("primary") or "V7" in c["name"])
    allowed = set(v7.get("price_points") or [])
    if not allowed:
        print("ОТКАЗ: в src/clubs_data.json нет price_points — запусти src/sync_registry.py", file=sys.stderr)
        return 1
    names = (git("diff", "--cached", "--name-only", "--diff-filter=ACMR") if staged else git("ls-files")).splitlines()
    # Цена сменилась в реестре (clubs_data в коммите) — старые суммы могут остаться на страницах,
    # которых коммит не трогает: проверяем по индексу все (Security 25.12).
    if staged and "src/clubs_data.json" in names:
        names = git("ls-files").splitlines()
    files = [f for f in names if checked(f)]
    bad = [(f, w) for f in files for w in foreign(read(f), allowed)]
    if "src/topics.json" in files:
        bad += [("src/topics.json", w) for w in court_by_hand(read("src/topics.json"), v7.get("pricing") or {})]
    for f, w in bad[:20]:
        print(f"ОТКАЗ: {f}: сумма «{w}» — нет среди цен реестра (price_points)", file=sys.stderr)
    print(f"check_prices: файлов {len(files)}, сумм не из реестра {len(bad)}")
    return 1 if bad else 0


def selftest():
    ok = {500, 2000, 2200, 3100, 1350}
    assert foreign("корт 2000 TL, 2.000 ₺, 2,000 TL, 2 000 TL, ₺2000, 3.100 TL, 1 350 TL", ok) == []
    assert foreign("2000,00 TL, 2.000,00 ₺, 2,000.00 TL, TL 2000, TRY 2,000, 2000 tl, 2000 лир", ok) == []
    assert foreign("было 1800 TL", ok) == ["1800 TL"]
    assert foreign("₺1.800", ok) == ["₺1.800"]
    assert foreign("1\u00a0800 TL", ok) == ["1 800 TL"]                        # неразрывный пробел
    assert foreign("１８００ TL", ok) == ["1800 TL"]                               # полноширинные цифры
    assert foreign("1\u200b800 TL", ok) == ["1800 TL"]                         # невидимый знак
    assert foreign("2500&nbsp;TL", ok) == ["2500 TL"]                           # HTML-сущность
    # Security 25.12: код впереди, слова, регистр, копейки, теги, диапазоны, JSON-LD
    for s in ("TL 1800", "TRY 1,800", "1800 лир", "1800 лір", "1800 lira", "1800 Türk Lirası",
              "1800 tl", "1800,00 TL", "1800.00 TL", "<b>1800</b> TL", "1800 liras", "1800 TL'ye"):
        assert len(foreign(s, ok)) == 1, s
    for s in ("1800–2200 TL", "1800 / 2200 TL", "1800-2200 TL", "2200 to 1800 TL", "₺1800–2200"):
        assert len(foreign(s, ok)) == 1, s
    ld = '<script type="application/ld+json">{"offers":{"@type":"Offer","price":"%s","priceCurrency":"TRY"}}</script>'
    assert len(foreign(ld % "1800", ok)) == 1 and foreign(ld % "2000", ok) == []
    assert len(foreign((ld % "1800").replace('"TRY"}}', '"TRY"}'), ok)) == 1     # битый JSON-LD
    assert foreign(ld.replace("TRY", "EUR") % "1800", ok) == []
    # не суммы
    assert foreign("рейтинг 1100+, 2026-12-18, €8,500, 4 courts, HTML, try {, 2 try, TLD", ok) == []
    assert foreign("2000 TLX", ok) == []
    # вшитый шрифт: «8 tL6» внутри base64 — не сумма; сумма рядом со шрифтом ловится
    font = "@font-face{src:url(data:font/woff2;base64,d09GMgABAAAAA8tL6+tL6/9tL6Qx==) format('woff2')}"
    assert foreign(font, ok) == [] and foreign(font + " было 1800 TL", ok) == ["1800 TL"]
    assert foreign("<img src=\"data:image/png;base64,iVBOR1800tL6w==\">", ok) == []
    assert foreign("data:image/png;base64,iVBORw0KGgo= 1800 TL", ok) == ["1800 TL"]   # сумма сразу после данных
    assert checked("docs/ru/x/index.html") and checked("src/topics.json") and checked("docs/llms.txt")
    assert not checked("docs/sitemap.xml") and not checked("src/build.py")
    pr = {"court_60": 2000, "court_60_pp": 500, "court_90": 3000, "valid_from": "01.01.2027"}
    assert court_by_hand('{"a": "{court_60|,} TL, {court_60_pp} TL"}', pr) == []
    assert len(court_by_hand('{"a": "2,000 TL"}', pr)) == 1 and court_by_hand('{"a": "1800 TL"}', pr) == []
    print("selftest OK")
    return 0

if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main("--staged" in sys.argv))
