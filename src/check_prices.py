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
_NUM = r"\d{1,3}(?:[ .,]\d{3})+|\d+"
AMOUNT = re.compile(rf"(?<![\d.,])({_NUM})\s?(?:TL|₺|TRY)(?![A-Za-z])|₺\s?({_NUM})(?![\d])")


def normalize(text):
    return _INVISIBLE.sub("", unicodedata.normalize("NFKC", html.unescape(text)))


def amounts(text):
    """[(число, как написано)] — суммы в лирах."""
    return [(int(re.sub(r"[ .,]", "", m.group(1) or m.group(2))), m.group(0).strip())
            for m in AMOUNT.finditer(normalize(text))]


def foreign(text, allowed):
    return [w for n, w in amounts(text) if n not in allowed]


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
    files = [f for f in names if checked(f)]
    bad = [(f, w) for f in files for w in foreign(read(f), allowed)]
    for f, w in bad[:20]:
        print(f"ОТКАЗ: {f}: сумма «{w}» — нет среди цен реестра (price_points)", file=sys.stderr)
    print(f"check_prices: файлов {len(files)}, сумм не из реестра {len(bad)}")
    return 1 if bad else 0


def selftest():
    ok = {500, 2000, 3100, 1350}
    assert foreign("корт 2000 TL, 2.000 ₺, 2,000 TL, 2 000 TL, ₺2000, 3.100 TL, 1 350 TL", ok) == []
    assert foreign("было 1800 TL", ok) == ["1800 TL"]
    assert foreign("₺1.800", ok) == ["₺1.800"]
    assert foreign("1\u00a0800 TL", ok) == ["1 800 TL"]                         # неразрывный пробел
    assert foreign("１８００ TL", ok) == ["1800 TL"]                               # полноширинные цифры
    assert foreign("1\u200b800 TL", ok) == ["1800 TL"]                          # невидимый знак
    assert foreign("2500&nbsp;TL", ok) == ["2500 TL"]                           # HTML-сущность
    assert foreign("рейтинг 1100+, 2026-12-18, €8,500, 4 courts, HTML, try {", ok) == []
    assert foreign("2000 TLX", ok) == []                                        # не код лиры
    assert checked("docs/ru/x/index.html") and checked("src/topics.json") and checked("docs/llms.txt")
    assert not checked("docs/sitemap.xml") and not checked("src/build.py")
    print("selftest OK")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main("--staged" in sys.argv))
