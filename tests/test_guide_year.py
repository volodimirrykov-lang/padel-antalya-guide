"""Год гида в одном месте (GUIDE_YEAR): владелец 25.12 22:08 «статьи 2027 обязательно», Hub п.6."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import build  # noqa: E402

RAW = json.loads((ROOT / "src" / "topics.json").read_text(encoding="utf-8"))["topics"]
PRICES = "padel-court-prices-antalya"  # год только вместе с новой ценой (49e0f9)


def _heads(t):
    for L in ["en"] + build.TOPIC_LANGS:
        src = t if L == "en" else t.get(L)
        if src:
            yield L, {k: src.get(k, "") for k in ("title", "h1", "desc")}


def test_year_not_written_by_hand():
    bad = [(t["slug"], L, k) for t in RAW if t["slug"] != PRICES
           for L, h in _heads(t) for k, v in h.items() if re.search(r"\b20(2[6-9])\b", v)]
    assert not bad, f"год в title/h1/desc пишется как {{year}}: {bad}"


def test_year_filled_from_one_place():
    titles = [h["title"] for t in build.load_topics() for _, h in _heads(t)]
    assert not any("{year}" in x for x in titles)
    assert sum(build.GUIDE_YEAR in x for x in titles) >= 50
    assert all("{year}" not in v for ui in build.T.values() for v in ui.values() if isinstance(v, str))


def test_no_placeholder_on_pages():
    left = [str(p) for p in (ROOT / "docs").rglob("index.html") if "{year}" in p.read_text(encoding="utf-8")]
    assert not left
