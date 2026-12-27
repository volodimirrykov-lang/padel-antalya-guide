"""docs/tournaments.json для v7padel.com (Hub 27.12 10:37, CMO 10:39): без участников, цена по названию,
публикация только при изменении или раз в 3 ч."""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import tournaments_page as tp  # noqa: E402

UTC = dt.timezone.utc
GEN = dt.datetime(2026, 12, 27, 7, 31, tzinfo=UTC)


def ev(title="SUNDAY MEXICANO ALL LEVELS 🎾🏆", taken=3, pid="6JumaLmnfSDgQJ_2026-12-27"):
    return {"title": title, "start": dt.datetime(2026, 12, 27, 16, 0), "end": "18:00", "slots": 12, "taken": taken,
            "free": 12 - taken, "full": taken >= 12, "pid": pid, "link": tp.RACKET_EVENT.format(pid) if pid else None}


def test_price_by_title_ignores_emoji_and_case():
    f = {"SUNDAY MEXICANO ALL LEVELS": {"regular": 1500, "vip": 300, "club": 300, "description": "x"}}
    assert tp.price_of("Sunday Mexicano all levels 🎾🏆", f) == {"regular": 1500, "vip": 300, "club": 300}
    assert tp.price_of("UNKNOWN EVENT", f) is None


def test_feed_has_no_participants(monkeypatch, tmp_path):
    p = tmp_path / "prices.json"
    p.write_text(json.dumps({"formats": {"SUNDAY MEXICANO ALL LEVELS": {"regular": 1500, "vip": 300, "club": 300}}}))
    monkeypatch.setattr(tp, "PRICES", p)
    d = tp.feed([ev()], GEN)
    e = d["events"][0]
    assert set(e) == {"title", "date", "end_time", "slots", "participants_count", "free", "full", "product_id", "link", "price"}
    assert e["date"] == "2026-12-27T16:00:00+03:00" and e["participants_count"] == 3 and e["price"]["regular"] == 1500
    assert d["generated_at"] == "2026-12-27T07:31:00+00:00"
    assert "participants" not in json.dumps(d).replace("participants_count", "")


def test_feed_without_prices_file(monkeypatch, tmp_path):
    monkeypatch.setattr(tp, "PRICES", tmp_path / "missing.json")
    assert tp.feed([ev()], GEN)["events"][0]["price"] is None


def test_write_only_on_change_or_every_3h(monkeypatch, tmp_path):
    monkeypatch.setattr(tp, "PRICES", tmp_path / "missing.json")
    out = tmp_path / "tournaments.json"
    monkeypatch.setattr(tp, "JSON_OUT", out)
    t0 = dt.datetime(2026, 12, 27, 8, 0, tzinfo=UTC)
    assert tp.write_feed([ev()], GEN, t0) is True
    assert tp.write_feed([ev()], GEN + dt.timedelta(hours=1), t0 + dt.timedelta(hours=1)) is False   # то же — не трогаем
    assert tp.write_feed([ev(taken=4)], GEN, t0 + dt.timedelta(hours=1)) is True                     # места поменялись
    t1 = json.loads(out.read_text())["published_at"]
    assert tp.write_feed([ev(taken=4)], GEN, t0 + dt.timedelta(hours=4, minutes=1)) is True          # 3 ч без изменений
    assert json.loads(out.read_text())["published_at"] != t1
