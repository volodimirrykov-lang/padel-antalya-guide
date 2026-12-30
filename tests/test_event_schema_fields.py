"""Разметка турниров (Hub 27.12 11:15: замечания Google — image, description, endDate, offers, organizer)."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import tournaments_page as tp  # noqa: E402


def ev(title="SUNDAY MEXICANO ALL LEVELS", end="18:00", full=False, link="https://racket.id/groups/pQ5uN5ZErqRufJ/x", prices=None):
    return {"title": title, "start": dt.datetime(2027, 1, 3, 16, 0), "end": end, "full": full, "link": link,
            "prices": prices}


def node(lang="en", **k):
    return tp.event_schema([ev(**k)], lang)["@graph"][0]


def test_all_fields_present():
    n = node()
    assert n["endDate"] == "2027-01-03T18:00:00+03:00" and n["image"] == [tp.EVENT_IMAGE]
    assert n["organizer"]["name"] == "V7 Padel Antalya" and n["offers"]["availability"].endswith("InStock")
    assert "16:00–18:00" in n["description"] and "All levels" in n["description"]
    assert "performer" not in n and "price" not in json.dumps(n)                     # имён нет; цены в источнике нет — нет и в разметке


def test_no_end_time_no_enddate_and_no_dangling_dash():
    n = node(end="")
    assert "endDate" not in n and "–." not in n["description"] and "16:00." in n["description"]


def test_full_is_sold_out_and_no_link_no_offer():
    assert node(full=True)["offers"]["availability"].endswith("SoldOut")
    assert "offers" not in node(link=None)


def test_levels_and_languages():
    assert "Rating up to 1100" in node(title="SUNDAY RANKED to 1100")["description"]
    assert "Рейтинг 1100+" in node("ru", title="SUNDAY RANKED 1100+")["description"]
    assert node(title="OPEN AMERICANO")["description"].count(".") >= 2 and "level" not in node(title="OPEN AMERICANO")["description"].lower()
    for lang, word in (("tr", "turnuvası"), ("ru", "турнир"), ("uk", "турнір")):
        assert word in node(lang)["description"]


# Hub 30.12 10:57 (5f14ef): цена в offers — только из строки цены турнира racket.id
def test_price_from_racket_line_three_tiers():
    n = node(prices=tp.prices("Regular – 1700 TL / Club – 900 TL / VIP – 600 TL"))
    assert [(o["name"], o["price"], o["priceCurrency"]) for o in n["offers"]] == [
        ("Regular", "1700", "TRY"), ("Club", "900", "TRY"), ("VIP", "600", "TRY")]
    assert all(o["url"].startswith("https://racket.id/") and o["availability"].endswith("InStock") for o in n["offers"])
    assert "validFrom" not in json.dumps(n)                         # даты начала записи в источнике нет


def test_no_price_in_source_no_price_in_markup():
    for line in (None, "", "Regular – free", "Regular 1500", "Regular – 1500 USD", "Regular – 1500 TL / VIP"):
        n = node(prices=tp.prices(line))
        assert isinstance(n["offers"], dict) and "price" not in json.dumps(n), line


def test_sold_out_keeps_price():
    n = node(full=True, prices=tp.prices("Regular & Club– 1400 TL / VIP – 300 TL"))
    assert [o["price"] for o in n["offers"]] == ["1400", "300"] and all(o["availability"].endswith("SoldOut") for o in n["offers"])


def test_snapshot_event_carries_price_line(tmp_path, monkeypatch):
    now = dt.datetime.now(tp.ANTALYA).replace(hour=18, minute=0, second=0, microsecond=0, tzinfo=None)
    snap = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(), "tournaments": [
        {"title": "PAIR AMERICANO", "date": now.strftime("%Y-%m-%d %H:%M:%S"), "end_time": "20:00:00", "slots": "12",
         "participants_count": 2, "product_id": "L4PIADnLysyLSL", "price_line": "Regular – 1500 TL / VIP & Club – 300 TL"},
        {"title": "OPEN AMERICANO", "date": now.strftime("%Y-%m-%d %H:%M:%S"), "end_time": "20:00:00", "slots": "8",
         "participants_count": 0, "product_id": "7246e8cvrDU1D6"}]}
    f = tmp_path / "snapshot.json"; f.write_text(json.dumps(snap))
    monkeypatch.setattr(tp, "SNAP", f)
    events = [e for e in tp.load_events()[0] if e.get("signup") != "matchpoint"]
    assert [e["prices"] for e in events] == [[("Regular", 1500), ("VIP & Club", 300)], None]


# CTO 30.12 11:07: в разметке — только то, что видно на странице; суммы на странице и в offers одинаковые
def test_page_and_offers_same_amounts():
    import re
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src" / "otkrytka" / "inner"))
    import turniry
    start = dt.datetime.now(tp.ANTALYA).replace(hour=18, minute=0, second=0, microsecond=0, tzinfo=None)
    base = {"start": start, "end": "20:00", "slots": 8, "free": 8, "full": False}
    events = [{**base, "title": "PAIR AMERICANO", "link": "https://racket.id/groups/pQ5uN5ZErqRufJ/aaaaaaaa",
               "prices": tp.prices("Regular – 1700 TL / Club – 900 TL / VIP – 600 TL")},
              {**base, "title": "OPEN AMERICANO", "link": "https://racket.id/groups/pQ5uN5ZErqRufJ/bbbbbbbb", "prices": None}]
    gen = dt.datetime.now(dt.timezone.utc)
    for lang in ("en", "tr", "ru", "uk"):
        html = turniry.render(lang, events, gen)[1]
        assert html.count('class="tn pr"') == html.count("Regular 1700 ₺ · Club 900 ₺ · VIP 600 ₺") >= 1
        ld = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)]
        nodes = [n for d in ld for n in d.get("@graph", [d]) if n.get("@type") == "SportsEvent"]
        offers = {n["name"]: n["offers"] for n in nodes}
        assert [o["price"] for o in offers["PAIR AMERICANO"]] == ["1700", "900", "600"]
        assert isinstance(offers["OPEN AMERICANO"], dict) and "price" not in offers["OPEN AMERICANO"]
        assert html.count(" ₺</small>") == html.count('class="tn pr"')   # у события без цены строки нет


def test_amount_outside_registry_drops_price(monkeypatch):
    # check_prices пускает только price_points реестра: иначе автопересборка турниров упадёт на хуке
    monkeypatch.setitem(tp.V7, "price_points", [300, 1500])
    assert tp.registry_ok(tp.prices("Regular – 1500 TL / VIP & Club – 300 TL")) == [("Regular", 1500), ("VIP & Club", 300)]
    assert tp.registry_ok(tp.prices("Regular – 1600 TL / VIP & Club – 300 TL")) is None
    assert tp.registry_ok(None) is None
