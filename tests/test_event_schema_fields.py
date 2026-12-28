"""Разметка турниров (Hub 27.12 11:15: замечания Google — image, description, endDate, offers, organizer)."""
import datetime as dt
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import tournaments_page as tp  # noqa: E402


def ev(title="SUNDAY MEXICANO ALL LEVELS", end="18:00", full=False, link="https://racket.id/groups/pQ5uN5ZErqRufJ/x"):
    return {"title": title, "start": dt.datetime(2027, 1, 3, 16, 0), "end": end, "full": full, "link": link}


def node(lang="en", **k):
    return tp.event_schema([ev(**k)], lang)["@graph"][0]


def test_all_fields_present():
    n = node()
    assert n["endDate"] == "2027-01-03T18:00:00+03:00" and n["image"] == [tp.EVENT_IMAGE]
    assert n["organizer"]["name"] == "V7 Padel Antalya" and n["offers"]["availability"].endswith("InStock")
    assert "16:00–18:00" in n["description"] and "All levels" in n["description"]
    assert "performer" not in n and "price" not in json.dumps(n)                     # имён нет, цены на странице нет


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
