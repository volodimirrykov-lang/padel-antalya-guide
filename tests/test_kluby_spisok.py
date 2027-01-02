"""Полный список клубов Антальи в гиде (владелец 02.01.2027): правила CMO, Hub и Legal."""
import re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "otkrytka"))
import kluby


def test_v7_first_with_star_and_footnote():
    for l in kluby.LANGS:
        h = kluby.blok(l)
        names = re.findall(r"<li id=\"[^\"]+\"><b>([^<]+)</b>", h)
        assert names[0] == "V7 Padel Antalya*" and names.count("V7 Padel Antalya*") == 1
        assert "* " in re.findall(r'<p class="kc">([^<]+)</p>', h)[-1]


def test_only_allowed_places_no_prices_no_ratings():
    shown = {r["klub"] for r in kluby.DATA["kluby"] if r["status"] != "не ставить"} - kluby.SKIP
    ne = {r["klub"] for r in kluby.DATA["kluby"] if r["status"] == "не ставить"}
    for l in kluby.LANGS:
        h = kluby.blok(l)
        assert len(re.findall(r"<li id=", h)) == len(shown)
        assert not [n for n in ne if n in h]
        assert "₺" not in h and "★" not in h and not re.search(r"\b[1-5][.,]\d\b", h)


def test_unknown_number_not_guessed():
    """korty пусто — поле скрыто, число не подставляем (Lara Padel Club: 2 или 3); «не указано» не печатаем (CMO 11:53)."""
    lara = next(r for r in kluby.DATA["kluby"] if r["klub"] == "Lara Padel Club")
    assert lara["korty"] is None
    li = re.search(r"<li id=\"[^\"]+\"><b>Lara Padel Club</b>.*?</li>", kluby.blok("ru"))[0]
    assert "Корты" not in li and "не указано" not in kluby.blok("ru")
    assert "Чего не смогли проверить" in kluby.blok("ru")


def test_other_languages_empty_until_translated():
    assert kluby.blok("de") == "" and kluby.blok("uk") == ""


def test_pages_have_block():
    for f in ("index.html", "ru/index.html", "tr/index.html", "best-padel-antalya/index.html",
              "ru/best-padel-antalya/index.html", "tr/best-padel-antalya/index.html"):
        assert (ROOT / "docs" / f).read_text(encoding="utf-8").count('id="kluby"') == 1, f


def test_public_data_has_only_shown_fields():
    """Репозиторий открытый: внутренние заметки CMO (pometka, источники, «не ставить») в гид не кладём (Codex 02.01)."""
    assert set(kluby.DATA) == {"_meta", "kluby"}
    assert all(set(r) <= {"zona", "klub", "rayon", "adres", "karta", "korty", "krysha", "chasy", "sayt", "status", "pri_otele"} and r["status"] != "не ставить" for r in kluby.DATA["kluby"])


def test_short_mobile_subtitle_keeps_ad_mark():
    sys.path.insert(0, str(ROOT / "src" / "otkrytka" / "inner"))
    import obolochka as ob
    for l, w in (("de", "Werbung"), ("pl", "reklama"), ("tr", "Reklam")):
        assert w in ob.KOR[l]
        h = (ROOT / "docs" / l / "padel-lessons-antalya" / "index.html").read_text(encoding="utf-8")
        assert f'<small class="kr">{ob.KOR[l]}</small>' in h


def test_every_hash_link_has_target():
    """Dev 02.01: метки карты вели на убранные карточки #c2/#c3. У каждой ссылки «#…» на странице есть цель."""
    bad = []
    for p in (ROOT / "docs").rglob("index.html"):
        h = p.read_text(encoding="utf-8")
        ids = set(re.findall(r'\sid="([^"]+)"', h))
        for t in set(re.findall(r'href="#([^"]+)"', h)):
            if re.fullmatch(r"[\w-]+", t) and t not in ids and t != "top":   # ссылки, собранные в JS («'+id+'»), не считаем
                bad.append((p.relative_to(ROOT).as_posix(), t))
    assert not bad, bad[:10]
