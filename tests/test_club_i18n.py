"""Карточка клуба на языке страницы: у каждой английской строки clubs_data — перевод на все языки."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import club_i18n  # noqa: E402

CLUBS = json.load(open(ROOT / "src" / "clubs_data.json"))["clubs"]


def test_every_card_text_translated():
    missing = [(c["name"], k, L) for c in CLUBS for k in club_i18n.FIELDS if c.get(k)
               for L in club_i18n.LANGS if L not in club_i18n.TEXT.get(c[k], {})]
    assert not missing, f"нет перевода поля карточки (добавь в src/club_i18n.py): {missing}"


def test_hours_keep_synced_range():
    c = {"hours": "08:00–23:30 daily"}
    assert club_i18n.field(c, "hours", "ru") == "08:00–23:30 ежедневно"
    assert club_i18n.field(c, "hours", "en") == "08:00–23:30 daily"
    assert club_i18n.field({"hours": "по записи"}, "hours", "de") == "по записи"


def test_unknown_text_falls_back_to_english():
    assert club_i18n.field({"courts": "5 new courts"}, "courts", "tr") == "5 new courts"


def test_main_pages_have_no_english_card_text():
    for L in club_i18n.LANGS:
        p = ROOT / "docs" / L / "index.html"
        if not p.exists():
            continue
        html = p.read_text(encoding="utf-8")
        for c in CLUBS:
            for k in ("courts", "booking"):
                if c.get(k) and c[k] in club_i18n.TEXT and club_i18n.TEXT[c[k]][L] != c[k]:
                    assert c[k] not in html, (L, c["name"], k)
