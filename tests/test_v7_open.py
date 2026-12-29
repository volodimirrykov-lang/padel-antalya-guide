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


def test_schema_names_signup_place():
    # описание для Google: Open пишет в MatchPoint до 7.01, потом «закрыто»; еженедельные — в Racket ID (Codex P2 28.12)
    closed = {"en": "Registration closed.", "tr": "Kayıt kapandı.", "ru": "Запись закрыта.", "uk": "Запис закрито."}
    weekly = {"title": "MEXICANO ALL LEVELS", "start": dt.datetime(2027, 1, 7, 10), "end": "12:00", "link": "https://racket.id/x"}
    for lang, shut in closed.items():
        for day, want, offers in (((2027, 1, 7), "MatchPoint", True), ((2027, 1, 8), shut, False)):
            ev = [e for e in _events(day) if e["title"].startswith("V7 Antalya Open")]
            nodes = tp.event_schema(ev + [weekly], lang)["@graph"]
            assert len(nodes) == 5
            for n in nodes[:4]:
                assert want in n["description"] and "Racket" not in n["description"], n["description"]
                assert ("MatchPoint" in n["description"]) == offers == ("offers" in n)
            assert "Racket ID" in nodes[4]["description"] and "MatchPoint" not in nodes[4]["description"]


def test_hint_names_matchpoint_only_while_open():
    # подсказка «Как участвовать»: MatchPoint называем, пока на Open пишут; вне окна и после 7.01 текст прежний
    for lang in tp.L10N:
        for day, want in (((2026, 12, 27), False), ((2027, 1, 5), True), ((2027, 1, 7), True), ((2027, 1, 8), False)):
            events = _events(day)
            text = tp.how_text(lang, events)
            assert ("MatchPoint" in text) == want and "racket.id" in text, (lang, day, text)
            html = tp.render(lang, events, dt.datetime(2027, 1, 1, tzinfo=dt.timezone.utc))[1]
            i = html.index('<ol class="sh">'); how = html[i:html.index("</ol>", i)]; pay = html[html.index("</ol>", i):html.index("</p>", i)]
            assert ("MatchPoint" in how) == want and how.count("<li>") == 3, (lang, day, how)
            assert ("MatchPoint" in pay) == want and "racket.id" in pay, (lang, day, pay)


def test_signup_words_are_a_link(tmp_path, monkeypatch):
    # страница турниров: слова о странице записи в MatchPoint нажимаются на всех четырёх языках, один раз
    import re
    import build
    monkeypatch.setattr(build, "DOCS", tmp_path)
    topic = next(t for t in build.load_topics() if t["slug"] == "padel-tournaments-antalya")
    for lang in ("en", "tr", "ru", "uk"):
        url = build.render_topic(topic, lang)
        page = (tmp_path / url.removeprefix(build.BASE + "/") / "index.html").read_text(encoding="utf-8")
        found = re.findall(r'<a class="tl" href="https://v7padel-tur\.matchpoint\.com\.es/tournaments">([^<]*)</a>', page)
        assert len(found) == 1 and "MatchPoint" in found[0], (lang, found)
