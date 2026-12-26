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


def test_open_signup_closed_after_deadline():
    ev = [e for e in _events((2027, 1, 8)) if e["title"].startswith("V7 Antalya Open")]
    assert len(ev) == 4 and all(e["closed"] and e["link"] is None for e in ev)
    assert tp.status_text(ev[0], tp.L10N["ru"]) == "запись закрыта"
    ev = [e for e in _events((2027, 1, 7)) if e["title"].startswith("V7 Antalya Open")]
    assert all(not e["closed"] and e["link"] for e in ev)


def test_home_games_skip_closed():
    # главные берут игры через live.games(): после закрытия записи Open там не должно быть вовсе (Codex P2 27.12)
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "otkrytka"))
    import live
    real = live.tp.load_events
    for day, want in (((2027, 1, 7), 4), ((2027, 1, 8), 0)):
        evs = _events(day)
        live.tp.load_events = lambda evs=evs: (evs, dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc), 0)
        _D.now_value = dt.datetime(*day, 12, tzinfo=tp.ANTALYA)
        live_real = live.dt.datetime
        live.dt.datetime = _D
        try:
            got = [g for g in live.games(days=5)[0] if g["title"].startswith("V7 Antalya Open")]
        finally:
            live.dt.datetime = live_real
            live.tp.load_events = real
        assert len(got) == want, (day, got)
