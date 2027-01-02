"""Страница «Турниры недели»: кнопка «Записаться» на событие racket.id (Hub 25.12 20:55).

Есть места — «Записаться» и сколько свободно; мест нет — «Лист ожидания» на ту же страницу;
WhatsApp — второй кнопкой; странный product_id — без кнопки racket.id (битая ссылка хуже).
"""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import tournaments_page as tp  # noqa: E402


def snap(tmp_path, events):
    day = (dt.datetime.now(tp.ANTALYA) + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    for e in events:
        e.setdefault("date", f"{day} 10:00:00")
        e.setdefault("end_time", "12:00:00")
    p = tmp_path / "snapshot.json"
    p.write_text(json.dumps({"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(), "tournaments": events}))
    return p


def page(monkeypatch, tmp_path, events, lang="ru"):
    monkeypatch.setattr(tp, "SNAP", snap(tmp_path, events))
    # турниры клуба из extra_events.json (V7 Open 09–10.01) не должны попадать в проверку кнопок racket.id:
    # с 02.01 они вошли в окно 7 дней и дали «Sign up» рядом с «Join the waitlist» (Growth 02.01)
    extra = tmp_path / "extra_events.json"
    extra.write_text(json.dumps({"events": []}))
    monkeypatch.setattr(tp, "EXTRA", extra)
    ev, gen, _ = tp.load_events()
    return ev, tp.render(lang, ev, gen)[1]


def test_free_spots_and_signup(monkeypatch, tmp_path):
    ev, html = page(monkeypatch, tmp_path, [{"title": "MEXICANO", "slots": "16", "participants_count": 11,
                                             "product_id": "1bVmKaZeiskuxm_2026-12-28"}])
    assert ev[0]["free"] == 5 and not ev[0]["full"]
    assert "Свободно мест: 5 из 16" in html
    assert '<a href="https://racket.id/groups/pQ5uN5ZErqRufJ/1bVmKaZeiskuxm_2026-12-28"' in html
    assert ">Записаться</a>" in html and "Лист ожидания" not in html
    assert html.index(">Записаться</a>") < html.index(">WhatsApp</a>")


def test_full_goes_to_waitlist_same_page(monkeypatch, tmp_path):
    _, html = page(monkeypatch, tmp_path, [{"title": "PARTY", "slots": 32, "participants_count": 32,
                                            "product_id": "3wmHVB6AFxfg3G"}], lang="en")
    assert "https://racket.id/groups/pQ5uN5ZErqRufJ/3wmHVB6AFxfg3G" in html
    assert ">Join the waitlist</a>" in html and ">Sign up</a>" not in html and ">full<" in html


def test_bad_or_missing_product_id_no_racket_button(monkeypatch, tmp_path):
    _, html = page(monkeypatch, tmp_path, [
        {"title": "A", "slots": 8, "participants_count": 0, "product_id": 'x"><script>'},
        {"title": "B", "slots": 8, "participants_count": 0}])
    assert "racket.id/groups" not in html and "<script>" not in html.split("</head>")[1]
    assert html.count(">WhatsApp</a>") == 2


def test_no_fixed_player_range():
    # Concierge 25.12: мест бывает 8, 12, 16 и 32 — диапазона «8-12» в тексте быть не должно
    for t in tp.L10N.values():
        assert "8-12" not in t["how_text"]


def _e(slots, free):
    return {"slots": slots, "free": free, "full": slots > 0 and free == 0}


def test_places_shown_only_when_half_taken():
    t = tp.L10N["ru"]
    assert tp.status_text(_e(16, 15), t) == "запись открыта"
    assert tp.status_text(_e(8, 5), t) == "запись открыта"
    assert tp.status_text(_e(8, 4), t) == "Свободно мест: 4 из 8"
    assert tp.status_text(_e(16, 2), t) == "Свободно мест: 2 из 16"
    assert tp.status_text(_e(8, 0), t) == "мест нет"
    assert tp.status_text(_e(0, 0), t) == "запись открыта"
