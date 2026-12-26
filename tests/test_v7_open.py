"""V7 Open (MatchPoint) в списке турниров недели: в окне 7 дней появляется, вне окна нет (Events 27.12)."""
import datetime as dt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import tournaments_page as tp


class _D(dt.datetime):
    now_value = None

    @classmethod
    def now(cls, tz=None):
        return cls.now_value


def _events(day):
    _D.now_value = dt.datetime(*day, 12, tzinfo=tp.ANTALYA)
    real = tp.dt.datetime
    tp.dt.datetime = _D
    try:
        return tp.load_events()[0]
    finally:
        tp.dt.datetime = real


def test_open_in_window():
    ev = [e for e in _events((2027, 1, 5)) if e["title"].startswith("V7 Antalya Open")]
    assert len(ev) == 4
    assert all(e["link"].startswith("https://v7padel-tur.matchpoint.com.es/") and not e["full"] for e in ev)


def test_open_outside_window():
    assert not [e for e in _events((2026, 12, 27)) if "Open" in e["title"]]
    assert not [e for e in _events((2027, 1, 11)) if "Open" in e["title"]]
