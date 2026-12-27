"""docs/tournaments.json для v7padel.com (Hub 27.12 10:37, CMO 10:39/10:46): без участников и без цены,
публикация только при изменении данных (Hub 27.12 10:53)."""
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


def test_write_only_on_change(monkeypatch, tmp_path):
    out = tmp_path / "tournaments.json"
    monkeypatch.setattr(tp, "JSON_OUT", out)
    t0 = dt.datetime(2026, 12, 27, 8, 0, tzinfo=UTC)
    assert tp.write_feed([ev()], GEN, t0) is True
    later = GEN + dt.timedelta(hours=5)
    assert tp.write_feed([ev()], later, t0 + dt.timedelta(hours=5)) is False      # данные те же — коммита нет
    assert json.loads(out.read_text())["generated_at"] == GEN.isoformat(timespec="seconds")
    assert tp.write_feed([ev(taken=4)], later, t0 + dt.timedelta(hours=5)) is True  # места поменялись
    assert json.loads(out.read_text())["generated_at"] == later.isoformat(timespec="seconds")


def _snap(path, gen, taken):
    day = (dt.datetime.now(tp.ANTALYA) + dt.timedelta(days=1)).strftime("%Y-%m-%d")
    path.write_text(json.dumps({"generated_at": gen.isoformat(), "tournaments": [
        {"title": "SUNDAY MEXICANO ALL LEVELS", "date": f"{day} 16:00:00", "end_time": "18:00:00", "slots": 12,
         "participants_count": taken, "product_id": "6JumaLmnfSDgQJ_" + day}]}))


def test_same_events_new_snapshot_gives_empty_diff(monkeypatch, tmp_path):
    """Codex P2 27.12: два запуска с теми же событиями и разным временем снимка — ни один файл docs не меняется."""
    from otkrytka import live
    docs, snap = tmp_path / "docs", tmp_path / "snapshot.json"
    monkeypatch.setattr(tp, "SNAP", snap)
    monkeypatch.setattr(tp, "DOCS", docs)
    monkeypatch.setattr(tp, "JSON_OUT", docs / "tournaments.json")
    monkeypatch.setattr(sys, "argv", ["tournaments_page.py"])
    t1 = dt.datetime.now(UTC) - dt.timedelta(hours=2)

    def run(gen, taken):
        _snap(snap, gen, taken)
        tp.main()
        return {p: p.read_bytes() for p in sorted(docs.rglob("*")) if p.is_file()}, live.updated(live.games()[1], "ru")

    first, upd1 = run(t1, 3)
    assert len(first) == 5                                                  # 4 страницы + json
    again, upd2 = run(t1 + dt.timedelta(hours=1), 3)
    assert again == first and upd2 == upd1                                  # главные: та же метка «обновлено»
    changed, upd3 = run(t1 + dt.timedelta(hours=2), 4)
    assert changed != first and upd3 != upd1
