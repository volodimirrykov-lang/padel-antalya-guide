"""Крон раз в час: штамп «данные на» не повод для коммита, IndexNow — только при смене событий."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
import tournaments_page as tp  # noqa: E402

LD = '<script type="application/ld+json">{"name":"Sat 16:30"}</script>'


def page(stamp, places, ld=LD):
    return f'{ld}<p>Свободно мест: {places} из 16</p><p class="asof" style="x">Данные на: {stamp} (UTC+3)</p>'


def test_stamp_only_is_not_material():
    assert not tp.material(page("25.12.2026 21:05", 8), page("25.12.2026 22:05", 8))


def test_places_change_is_material_but_not_schedule():
    old, new = page("21:05", 8), page("22:05", 7)
    assert tp.material(old, new)
    assert not tp.schedule_changed(old, new)


def test_new_event_changes_schedule():
    old = page("21:05", 8)
    new = page("22:05", 8, LD.replace("16:30", "17:00"))
    assert tp.material(old, new) and tp.schedule_changed(old, new)


def test_stamp_is_snapshot_time_not_build_time():
    src = Path(tp.__file__).read_text()
    assert "now = gen.astimezone(ANTALYA)" in src
