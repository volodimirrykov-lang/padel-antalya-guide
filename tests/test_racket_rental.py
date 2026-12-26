"""Ракетки и мячи — платный прокат, в цену корта не входят (Concierge 26.12 08:23, registry
pricing_TRY.inventory). Открытый корт закрыт в любой дождь, не только в сильный (владелец 15.12)."""
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
SRC = Path(__file__).resolve().parent.parent / "src"
WRONG = re.compile(r"equipment loan|ball loan with court|ekipman ödünç|kort kiralamayla birlikte raket"
                   r"|базовое снаряжение|ракетку и мячи вместе с арендой|базовий інвентар|разом з орендою корту"
                   r"|Leihausrüstung|podstawowy sprzęt|heavy rain|şiddetli yağmur|сильный дождь|сильний дощ"
                   r"|rackets and balls (?:are|can be) provided|raket ve top kulüpte mevcut"
                   r"|available at the club|im Club verfügbar|dostępne w klubie|Ракетки и мячи есть в клубе|м'ячі є в клубі"
                   r"|выдают ракетки|ракетки и мячи выдают|видають ракетки|м'ячі видають", re.I)


def test_no_racket_in_court_price_anywhere():
    files = [SRC / "topics.json", SRC / "build.py"] + sorted(DOCS.rglob("*.html"))
    bad = [(f.name if f.parent == SRC else str(f.relative_to(DOCS)), m[0])
           for f in files for m in WRONG.finditer(f.read_text(encoding="utf-8"))]
    assert not bad, bad[:10]


def test_coach_page_lesson_includes_rackets():
    """На тренировке ракетки и мячи входят в цену (registry pricing_TRY._training_includes; CTO 26.12 09:07)."""
    for p in ("english-speaking-padel-coach-antalya", "ru/english-speaking-padel-coach-antalya"):
        h = (DOCS / p / "index.html").read_text(encoding="utf-8")
        assert not re.search(r"напрокат|rented", h), p
        assert re.search(r"included in the price|входят в цену", h), p


def test_tournament_signup_is_racket_id():
    """Турниры (в т.ч. Mexicano) записываются в racket.id, не через Matchpoint (Events 26.12 09:15)."""
    bad = re.compile(r"(?:Mexicano|tournament|turnuva|турнир|турнір|Turnier|turniej)[^\"]{0,400}Matchpoint", re.I)
    t = (SRC / "topics.json").read_text(encoding="utf-8")
    # исключение одно: V7 Antalya Open 9–10.01.2027 записывается в MatchPoint (Events 27.12) — фраза о нём в том же предложении
    open_ok = lambda m: "V7 Antalya Open" in t[max(0, m.start() - 300):m.start()] and "2027" in t[max(0, m.start() - 300):m.start()]
    assert not [m[0][:80] for m in bad.finditer(t) if not open_ok(m)]


def test_tr_tennis_first_try_not_below_court_share():
    """«падел и теннис» tr: ракетки платные, первая проба — «чуть больше» доли корта (Hub 26.12 09:13)."""
    t = (SRC / "topics.json").read_text(encoding="utf-8")
    assert "payınızdan fazlasına mal olmaz" not in t
