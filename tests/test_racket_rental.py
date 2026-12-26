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
