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
    for l in live.LG:
        assert live.closed_note(l, "2026-12-30")


def test_jsonld_special_hours():
    import build
    v7 = next(c for c in json.loads((ROOT / "src" / "clubs_data.json").read_text())["clubs"] if c.get("primary"))
    n = build._location_node(v7)
    assert n["openingHours"] == "Mo-Su 08:00-23:30"
    assert n["specialOpeningHoursSpecification"] == [{"@type": "OpeningHoursSpecification", "validFrom": "2027-01-01",
                                                     "validThrough": "2027-01-01", "opens": "00:00", "closes": "00:00"}]
