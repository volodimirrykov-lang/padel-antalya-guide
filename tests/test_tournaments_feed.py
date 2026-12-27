"""docs/tournaments.json для v7padel.com (Hub 27.12 10:37, CMO 10:39/10:46): без участников и без цены,
публикация при изменении или раз в час (generated_at свежий)."""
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


def test_feed_has_no_participants_and_no_price():
    d = tp.feed([ev()], GEN)
    e = d["events"][0]
    assert set(e) == {"title", "date", "end_time", "slots", "participants_count", "free", "full", "product_id", "link"}
    assert e["date"] == "2026-12-27T16:00:00+03:00" and e["participants_count"] == 3 and e["free"] == 9
    assert d["generated_at"] == "2026-12-27T07:31:00+00:00"
    assert "participants" not in json.dumps(d).replace("participants_count", "")
    assert "price" not in json.dumps(d)


def test_write_only_on_change_or_hourly(monkeypatch, tmp_path):
    out = tmp_path / "tournaments.json"
    monkeypatch.setattr(tp, "JSON_OUT", out)
    t0 = dt.datetime(2026, 12, 27, 8, 0, tzinfo=UTC)
    assert tp.write_feed([ev()], GEN, t0) is True
    assert tp.write_feed([ev()], GEN, t0 + dt.timedelta(minutes=20)) is False                       # то же — не трогаем
    assert tp.write_feed([ev(taken=4)], GEN, t0 + dt.timedelta(minutes=25)) is True                 # места поменялись
    t1 = json.loads(out.read_text())["published_at"]
    later = GEN + dt.timedelta(hours=1)
    assert tp.write_feed([ev(taken=4)], later, t0 + dt.timedelta(minutes=80)) is True                # час без изменений
    d = json.loads(out.read_text())
    assert d["published_at"] != t1 and d["generated_at"] == later.isoformat(timespec="seconds")
