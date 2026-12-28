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


def test_staff_languages_four_in_words():
    """Языки персонала: четыре словами, без немецкого и без кодов (Hub 26.12 19:09)."""
    t = (ROOT / "src" / "topics.json").read_text(encoding="utf-8")
    assert "TR/EN/RU/UA" not in t
    for p in (ROOT / "docs").rglob("index.html"):
        assert "TR/EN/RU/UA" not in p.read_text(encoding="utf-8"), p
    tp = (ROOT / "src" / "tournaments_page.py").read_text(encoding="utf-8")
    assert "по-турецки, по-английски, по-русски и по-украински" in tp
    assert "турецькою, англійською, російською та українською" in tp


def test_coach_languages_and_lesson_price():
    """Hub 19:17: тренеры — английский и турецкий; корт, ракетки и мячи входят в цену урока."""
    T = json.loads((ROOT / "src" / "topics.json").read_text(encoding="utf-8"))
    t = (ROOT / "src" / "topics.json").read_text(encoding="utf-8")
    for bad in ("German", "немецк", "Almanca", "німецьк", "niemieck", "alemán", "allemand",
                "Court hire is separate", "Аренда корта считается отдельно", "locker", "szafki", "Schließfächer",
                "Coaching and memberships", "Тренировки и членства", "Тренування та членства", "Antrenörlük ve"):
        assert bad not in t, bad
    coach = next(x for x in T["topics"] if x["slug"] == "english-speaking-padel-coach-antalya")
    assert "(и русским)" not in coach["ru"]["h1"] and "по-русски" not in coach["ru"]["desc"]
    assert "coaches in English and Turkish" in coach["faqs"][0][1]


def test_topic_titles_short():
    """Hub 26.12: title тем не длиннее 65 знаков (год подставлен)."""
    T = json.loads((ROOT / "src" / "topics.json").read_text(encoding="utf-8"))["topics"]
    long = []
    for t in T:
        for l, x in [("en", t)] + [(k, v) for k, v in t.items() if isinstance(v, dict) and "title" in v]:
            s = re.sub(r"\[\[.*?\]\]", "", x["title"]).replace("{year}", "2027")   # [[…]] — до включения цен скрыто
            if len(s) > 65:
                long.append((t["slug"], l, len(s)))
    assert long == []


def test_hours_follow_clubs_data():
    """Часы на главных — из clubs_data.json (синк реестра), без строки 23:30 в текстах (26.12)."""
    v7 = next(c for c in json.loads((ROOT / "src" / "clubs_data.json").read_text(encoding="utf-8"))["clubs"] if c.get("primary"))
    rng = v7["hours"].split()[0]
    for p in ("docs/index.html", "docs/tr/index.html", "docs/ru/index.html", "docs/llms.txt"):
        assert rng in (ROOT / p).read_text(encoding="utf-8"), p
    if rng != "08:00–23:30":
        for p in (ROOT / "docs").rglob("*"):
            if p.suffix in (".html", ".txt", ".xml", ".json"):
                assert "23:30" not in p.read_text(encoding="utf-8"), p
