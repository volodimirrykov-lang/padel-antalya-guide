"""Особые дни клуба: строка «закрыто» на главных видна с show_from по сам день; JSON-LD specialOpeningHours."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "otkrytka")); sys.path.insert(0, str(ROOT / "src"))
import live


def test_closed_note_window():
    assert live.closed_note("en", "2026-12-27") == ""
    assert live.closed_note("en", "2026-12-28") == "Closed on 1 January."
    assert live.closed_note("tr", "2027-01-01") == "1 Ocak'ta kapalıyız."
    assert live.closed_note("ru", "2027-01-02") == ""
    # 31.12 — сокращённый день 08–17 (261230-1746-ea5a16): виден 30–31.12 перед строкой про 1 января, 01.01 уже нет
    assert live.closed_note("en", "2026-12-29") == "Closed on 1 January."
    assert live.closed_note("en", "2026-12-31") == "On 31 December open until 17:00. Closed on 1 January."
    assert live.closed_note("ru", "2026-12-30") == "31 декабря клуб работает до 17:00. 1 января клуб закрыт."
    assert live.closed_note("en", "2027-01-01") == "Closed on 1 January."
    for l in live.LG:
        assert "17:00" in live.closed_note(l, "2026-12-31") and "17:00" not in live.closed_note(l, "2027-01-01")
    for l in live.LG:
        assert live.closed_note(l, "2026-12-30")


def test_jsonld_special_hours():
    import build
    v7 = next(c for c in json.loads((ROOT / "src" / "clubs_data.json").read_text())["clubs"] if c.get("primary"))
    n = build._location_node(v7)
    o, c = v7["hours"].split()[0].split("–")
    assert n["openingHours"] == f"Mo-Su {o}-{c}"   # часы — из реестра, не строкой
    assert n["specialOpeningHoursSpecification"] == [
        {"@type": "OpeningHoursSpecification", "validFrom": "2026-12-31", "validThrough": "2026-12-31", "opens": "08:00", "closes": "17:00"},
        {"@type": "OpeningHoursSpecification", "validFrom": "2027-01-01", "validThrough": "2027-01-01", "opens": "00:00", "closes": "00:00"}]


def test_closed_line_not_on_topic_pages(monkeypatch):
    """Строка «закрыто» — на главных и турнирах; на темах нет: их пишет только полная сборка (Hub 26.12 18:15)."""
    sys.path.insert(0, str(ROOT / "src" / "otkrytka" / "inner"))
    import obolochka as ob
    monkeypatch.setenv("OTK_TODAY", "2026-12-30")
    assert "Closed on 1 January." in ob.podval("en")
    assert "Closed on 1 January." not in ob.podval("en", data=False, zakryto=False)
    assert "Closed on 1 January." not in ob.adres("en", zakryto=False)
    src = (ROOT / "src" / "otkrytka" / "inner" / "temy.py").read_text()
    assert src.count("zakryto=False") >= 2


def test_closed_days_one_place():
    v7 = next(c for c in json.loads((ROOT / "src" / "clubs_data.json").read_text())["clubs"] if c.get("primary"))
    assert live.CLOSED == v7["closed_days"] and "2027-01-01" in live.CLOSED
