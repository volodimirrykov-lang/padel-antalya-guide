"""Вычитка 26.12 (Hub 19:08): формы «1 место», заголовок гидов, без Европы, записки редактора."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "otkrytka" / "tourist"))


def _tr():
    import tr
    return tr


def test_one_place_singular():
    T = _tr().T if hasattr(_tr(), "T") else None
    src = (ROOT / "src" / "otkrytka" / "tourist" / "tr.py").read_text(encoding="utf-8")
    line = next(l for l in src.splitlines() if l.startswith("free1=r("))
    for form in ("1 place left", "1 Platz frei", "1 libre", "1 place libre"):
        assert f"'{form}'" in line, form
    js = (ROOT / "src" / "otkrytka" / "tourist" / "src.html").read_text(encoding="utf-8")
    assert "e.dataset.n=='1'?t('free1')" in js
    for p in (ROOT / "docs").glob("*/index.html"):
        assert not re.search(r">1 (places left|Plätze frei|places libres|libres)<", p.read_text(encoding="utf-8")), p


def test_guides_heading_same_as_nav():
    sys.path.insert(0, str(ROOT / "src"))
    import build
    src = (ROOT / "src" / "otkrytka" / "tourist" / "tr.py").read_text(encoding="utf-8")
    line = next(l for l in src.splitlines() if l.startswith("gh=r("))
    for lang, (title, _) in build.NAV_UI.items():
        assert repr(title) in line, (lang, title)


def test_no_europe_and_no_editor_notes():
    t = (ROOT / "src" / "topics.json").read_text(encoding="utf-8")
    for bad in ("European standards", "европейским меркам", "європейськими мірками", "Avrupa standartlarına",
                "date in the footer", "дату в подвале", "sayfa altındaki tarihte", "booking fee", "Buchungsgebühr"):
        assert bad not in t, bad
