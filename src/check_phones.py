#!/usr/bin/env python3
"""Сужает исключение «phone» из .pd-gate.json до одного номера — публичного телефона клуба.

Общие ворота ПД (v7-pd-scan) снимают вид «phone» для пути целиком, значение они не проверяют.
Здесь на этих же путях допускается только номер V7 из src/clubs_data.json; любой другой — отказ.
Исключение (Security 25.12 20:19): номер соседнего клуба с заполненной отметкой phone_verified
(date, source, by, number; number совпадает с phone) — и только на путях NEIGHBOR_PATHS (8 главных и сам
clubs_data). Сменят номер в данных — старый на странице сразу станет чужим.
Запуск: check_phones.py [--staged | --selftest]. Без флага читает рабочую копию (проверка перед выпуском,
список путей из рабочей копии, отказ строгий). С --staged список путей — из HEAD, как у pd_gate.
Вызывает .git-hooks/pre-commit (глобальный хук V7 запускает его сам).
"""
import fnmatch
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Те же три вида номеров, что в tools/pd_gate.py бэкенда.
PHONES = [
    re.compile(r"(?<![\w+])\+\d[\d ()-]{8,18}\d(?!\d)(?![.,]\d)"),
    re.compile(r"(?<!\d)0\s?5\d{2}[\s.-]?\d{3}[\s.-]?\d{2}[\s.-]?\d{2}(?!\d)"),
    re.compile(r"(?<![\w+])(?:90\s?5\d{2}|380\s?\d{2}|7\s?9\d{2}|44\s?7\d{3}|49\s?1[5-7]\d)"
               r"[\s-]?\d{3}[\s-]?\d{2}[\s-]?\d{2,3}(?![\d\w])"),
]


# Как tools/pd_gate._normalize бэкенда: NFKC (полноширинные цифры и неразрывный пробел → обычные),
# без невидимых знаков. Общие ворота нормализуют текст перед поиском, и без этого чужой номер
# с U+00A0 или полноширинными цифрами они видели бы и пропускали по разрешению, а здесь он не находился
# (Security 25.12).
_INVISIBLE = re.compile("[\u00ad\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\x00]")


def normalize(text):
    return _INVISIBLE.sub("", unicodedata.normalize("NFKC", text))


def digits(s):
    d = re.sub(r"\D", "", s)
    return "9" + d if len(d) == 11 and d.startswith("05") else d


# Где допустим проверенный номер соседа (только эти пути). Детские, турнирные, ценовые, padel-in-turkey — только номер V7.
NEIGHBOR_PATHS = ["src/clubs_data.json", "docs/index.html"] + [
    f"docs/{lang}/index.html" for lang in ("de", "es", "fr", "pl", "ru", "tr", "uk")] + [
    # Security 25.12: страницы про сам клуб-сосед и обзор клубов — пути перечислены точно, без звёздочки
    "docs/padel-lara-antalya/index.html", "docs/ru/padel-lara-antalya/index.html",
    "docs/tr/padel-lara-antalya/index.html", "docs/uk/padel-lara-antalya/index.html",
    "docs/best-padel-antalya/index.html", "docs/de/best-padel-antalya/index.html",
    "docs/pl/best-padel-antalya/index.html", "docs/ru/best-padel-antalya/index.html",
    "docs/tr/best-padel-antalya/index.html", "docs/uk/best-padel-antalya/index.html",
    # Security 31.12 19:18: es и fr — ровно эти четыре страницы
    "docs/es/padel-lara-antalya/index.html", "docs/fr/padel-lara-antalya/index.html",
    "docs/es/best-padel-antalya/index.html", "docs/fr/best-padel-antalya/index.html",
    # Security 02.01 10:15: de и pl — ровно две страницы padel-lara-antalya
    "docs/de/padel-lara-antalya/index.html", "docs/pl/padel-lara-antalya/index.html",
    # Growth 26.12 (PR #38): карта фактов для ИИ перечисляет те же клубы, что главная
    "docs/llms.txt"]
VERIFIED_KEYS = ("date", "source", "by", "number")
OWN_NAME = "V7 Padel Antalya"


def foreign(text, club):
    """Номера в тексте, кроме допустимых (только последние 2 цифры — полный номер не печатаем).
    club — номер клуба или множество допустимых номеров."""
    ok = {club} if isinstance(club, str) else set(club)
    return ["…" + digits(m.group(0))[-2:] for p in PHONES for m in p.finditer(normalize(text))
            if digits(m.group(0)) not in ok]


def numbers(clubs):
    """(номер V7, проверенные номера соседей, ошибки). Свой клуб — ровно одна запись с именем OWN_NAME
    (Codex 25.12: не по подстроке «V7» во всей записи). Сосед с телефоном без отметки — явная ошибка,
    а не надежда на то, что регулярка узнает номер на странице."""
    own = [c for c in clubs if c.get("name") == OWN_NAME]
    if len(own) != 1 or not own[0].get("phone"):
        raise SystemExit(f"ОТКАЗ: src/clubs_data.json: нужна ровно одна запись «{OWN_NAME}» с phone, найдено {len(own)}")
    v7 = own[0]
    ok, errors = set(), []
    for c in clubs:
        if c is v7 or not c.get("phone"):
            continue
        pv = c.get("phone_verified")
        if pv is None:
            errors.append(f"{c.get('name')}: phone без отметки phone_verified — убери номер или добавь отметку")
        elif not isinstance(pv, dict) or not all(str(pv.get(k) or "").strip() for k in VERIFIED_KEYS):
            errors.append(f"{c.get('name')}: phone_verified неполная — нужны {', '.join(VERIFIED_KEYS)}")
        elif digits(str(pv["number"])) != digits(c["phone"]):
            errors.append(f"{c.get('name')}: phone_verified.number не совпадает с phone — обнови отметку")
        else:
            ok.add(digits(c["phone"]))
    return digits(v7["phone"]), ok, errors


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=True).stdout


def allow_globs(text):
    return [g for r in json.loads(text)["allow"] if "phone" in r["kinds"] for g in r["paths"]]


def main(staged):
    read = (lambda p: git("show", f":{p}")) if staged else (lambda p: (ROOT / p).read_text(encoding="utf-8"))
    club, nb, errors = numbers(json.loads(read("src/clubs_data.json"))["clubs"])
    for e in errors:
        print(f"ОТКАЗ: src/clubs_data.json: {e}", file=sys.stderr)
    allowed = lambda f: {club} | (nb if f in NEIGHBOR_PATHS else set())
    ls = git("ls-files").splitlines()
    match = lambda globs: [f for f in ls if any(fnmatch.fnmatch(f, g) for g in globs)]
    if staged:
        # Список путей — из HEAD, как у pd_gate (Security 25.12): новое исключение отдельным коммитом
        # раньше страниц, иначе страницы под ним не закоммитить. Нет файла в HEAD — отказ, не пустой список.
        try:
            head = allow_globs(git("show", "HEAD:.pd-gate.json"))
        except (subprocess.CalledProcessError, ValueError, KeyError):
            print("ОТКАЗ: .pd-gate.json не читается из HEAD", file=sys.stderr)
            return 1
        files = match(head)
        # пути, которые появятся только с этим коммитом: проверяем, но не отказываем — откажет следующий
        new = [f for f in match(allow_globs(read(".pd-gate.json"))) if f not in files]
        warn = [f for f in new if foreign(read(f), allowed(f))]
        if warn:
            print(f"ВНИМАНИЕ: на {len(warn)} стр. из нового исключения чужие номера — следующий коммит откажет: "
                  + ", ".join(warn), file=sys.stderr)
    else:
        # проверка перед выпуском (рабочая копия): список из рабочей копии, отказ строгий
        files = match(allow_globs(read(".pd-gate.json")))
    bad = [(f, x) for f in files for x in foreign(read(f), allowed(f))]
    for f, x in bad:
        print(f"ОТКАЗ: {f}: номер {x} — не номер клуба"
              + ("" if f in NEIGHBOR_PATHS else " (номера соседей здесь не допускаются)"), file=sys.stderr)
    print(f"check_phones: файлов {len(files)}, чужих номеров {len(bad)}")
    return 1 if bad or errors or not files else 0


def selftest():
    club = "90" + "5" + "0" * 9
    other = "90" + "5" + "0" * 8 + "1"
    plus = lambda d: f"+{d[:2]} {d[2:5]} {d[5:8]} {d[8:]}"
    assert foreign(f"{plus(club)} wa.me/{club}?text=a 0{club[2:]}", club) == []
    assert len(foreign(plus(other), club)) == 1
    assert len(foreign(f"wa.me/{other}?text=a", club)) == 1
    assert len(foreign(f"0{other[2:]}", club)) == 1
    assert foreign("3.100 TL, 2026-12-18", club) == []
    # обход Security 25.12: неразрывные пробелы, полноширинные цифры, невидимые знаки
    nbsp = plus(other).replace(" ", "\u00a0")
    assert len(foreign(nbsp, club)) == 1
    wide = "".join(chr(ord(c) + 0xFEE0) if c.isdigit() else c for c in plus(other))
    assert len(foreign(wide, club)) == 1
    assert len(foreign(plus(other)[:6] + "\u200b" + plus(other)[6:], club)) == 1
    assert foreign(plus(club).replace(" ", "\u00a0"), club) == []
    print("selftest OK")
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main("--staged" in sys.argv))
