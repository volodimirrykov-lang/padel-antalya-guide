"""Синк цен из registry: полная дневная цена проходит, неполная или пустая останавливает до записи."""
import copy
import datetime as dt
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
M = {"court_60min": (2500, 625, 2200, 550), "court_90min": (3760, 940, 3300, 825), "court_120min": (5000, 1250, 4400, 1100)}
ONE = {"court_60min": {"per_court": 2000, "per_person": 500}, "court_90min": {"per_court": 3000, "per_person": 750},
       "court_120min": {"per_court": 4000, "per_person": 1000}}
TWO = {k: {"per_court": c, "per_person": pp, "daytime": {"per_court": dc, "per_person": dp, "_until_hour": 17},
           "_previous": {"last_day": "2026-12-24"}}
       for k, (c, pp, dc, dp) in M.items()}


def run(tmp_path, pricing):
    for name in ("sync_registry.py", "clubs_data.json"):
        shutil.copy(SRC / name, tmp_path / name)
    data = tmp_path / "clubs_data.json"
    v7 = next(c for c in json.loads(data.read_text())["clubs"] if "V7" in c["name"])
    # остальные факты равны текущим: проверяем только цены
    reg = {"clubs": [{"club_id": "v7-antalya-1", "contacts": {"phone": v7["phone"], "instagram_main": v7["instagram"]},
                      "identity": {"address": v7["address"]},
                      "facility": {"hours": "08:00-23:30", "courts_count": 4}, "pricing_TRY": pricing}]}
    (tmp_path / "registry.json").write_text(json.dumps(reg))
    before = data.read_bytes()
    r = subprocess.run([sys.executable, "sync_registry.py"], cwd=tmp_path, capture_output=True, text=True,
                       env={**os.environ, "V7_REGISTRY": str(tmp_path / "registry.json")})
    after = next(c for c in json.loads(data.read_text())["clubs"] if "V7" in c["name"])["pricing"]
    return r, data.read_bytes() == before, after


def test_one_price_as_today(tmp_path):
    r, _, pricing = run(tmp_path, ONE)
    assert r.returncode == 0, r.stderr
    assert pricing["court_60"] == 2000 and "court_60_day" not in pricing


def test_two_prices(tmp_path):
    r, _, pricing = run(tmp_path, TWO)
    assert r.returncode == 0, r.stderr
    assert (pricing["court_60"], pricing["court_60_day"], pricing["court_120_day_pp"]) == (2500, 2200, 1100)
    assert pricing["valid_from"] == "25.12.2026"


def _all_empty(p):
    for k in p:
        p[k]["daytime"] = {}


def _one_empty_rest_absent(p):
    for k in p:
        del p[k]["daytime"]
    p["court_60min"]["daytime"] = {}


def _one_missing(p):
    del p["court_90min"]["daytime"]


def _partial(p):
    del p["court_90min"]["daytime"]["per_person"]


def _other_hour(p):
    for k in p:
        p[k]["daytime"]["_until_hour"] = 18


def _new_single_price(p):
    for k in p:
        del p[k]["daytime"]


def _no_start(p):
    for k in p:
        del p[k]["_previous"]


def _different_start(p):
    p["court_90min"]["_previous"]["last_day"] = "2026-12-20"


def _not_yet(p):
    for k in p:
        p[k]["_previous"]["last_day"] = dt.date.today().isoformat()


@pytest.mark.parametrize("spoil", [_no_start, _different_start, _not_yet, _all_empty, _one_empty_rest_absent, _one_missing, _partial, _other_hour])
def test_bad_daytime_stops_before_write(tmp_path, spoil):
    p = copy.deepcopy(TWO)
    spoil(p)
    r, untouched, _ = run(tmp_path, p)
    assert r.returncode != 0
    assert untouched


def test_new_single_price_without_daytime_is_synced(tmp_path):
    # после #15 тексты берут одну цену из registry сами: новая одна цена без дневной не останавливает синк
    p = copy.deepcopy(TWO)
    _new_single_price(p)
    for k, n in (("court_60min", 2600), ("court_90min", 3900), ("court_120min", 5200)):
        p[k]["per_court"], p[k]["per_person"] = n, n // 4
    r, untouched, pricing = run(tmp_path, p)
    assert r.returncode == 0 and not untouched
    assert pricing["court_60"] == 2600 and "court_60_day" not in pricing


# ── третья цена: утро до 10:00 каждый день (Демид 28.12 09:58, формат Dev 10:04) ──────────────
E = {"court_60min": (1600, 400), "court_90min": (2400, 600), "court_120min": (3200, 800)}


def _three(last="2027-03-31"):
    p = copy.deepcopy(TWO)
    for k, (c, pp) in E.items():
        p[k]["early"] = {"per_court": c, "per_person": pp, "_until_hour": 10, "_days": "daily", "_last_day": last}
    return p


def test_three_prices(tmp_path):
    r, _, pricing = run(tmp_path, _three())
    assert r.returncode == 0, r.stderr
    assert (pricing["court_60_early"], pricing["court_60_early_pp"], pricing["court_120_early"]) == (1600, 400, 3200)
    assert pricing["court_60_day"] == 2200 and pricing["court_60"] == 2500


def test_early_last_day_is_only_a_note(tmp_path):
    # Dev 10:06: _last_day в расчёт не берём — утренняя цена сама 31.03 не отключается
    r, _, pricing = run(tmp_path, _three(last=(dt.date.today() - dt.timedelta(days=1)).isoformat()))
    assert r.returncode == 0, r.stderr
    assert pricing["court_60_early"] == 1600


@pytest.mark.parametrize("spoil", [lambda p: p["court_90min"].pop("early"),
                                   lambda p: p["court_60min"]["early"].update(_until_hour=11),
                                   lambda p: p["court_60min"]["early"].update(_days="weekdays"),
                                   lambda p: p["court_120min"]["early"].update(per_person=700),
                                   # Codex P3 (#58): int(400.5) * 4 == 1600 — дробь и строка не проходят
                                   lambda p: p["court_60min"]["early"].update(per_person=400.5),
                                   lambda p: p["court_60min"]["early"].update(per_person="400"),
                                   lambda p: p["court_60min"]["early"].update(per_person=True)])
def test_bad_early_stops_before_write(tmp_path, spoil):
    p = _three()
    spoil(p)
    r, untouched, _ = run(tmp_path, p)
    assert r.returncode != 0 and untouched
