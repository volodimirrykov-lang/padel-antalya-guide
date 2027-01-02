"""Внутренние страницы «Открытки»: тексты темы целиком на странице, картинки и шрифты лежат рядом с главной."""
import html
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import build  # noqa: E402
import check_phones  # noqa: E402

PAGES = [(t, L) for t in build.load_topics() for L in ["en"] + build.TOPIC_LANGS if L == "en" or L in t]
IDS = [f"{L}-{t['slug']}" for t, L in PAGES]
text = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


@pytest.mark.parametrize("topic,lang", PAGES, ids=IDS)
def test_topic_page_keeps_every_text(topic, lang, tmp_path, monkeypatch):
    monkeypatch.setattr(build, "DOCS", tmp_path)
    url = build.render_topic(topic, lang)
    p = tmp_path / url.removeprefix(build.BASE + "/") / "index.html"
    h, t = p.read_text(encoding="utf-8"), build.topic_facts(topic, lang)
    assert f'<link rel="canonical" href="{url}">' in h and f'<html lang="{lang}">' in h
    qa = [(text(q), text(a)) for q, a in re.findall(r'<article class="q".*?<h2>(.*?)</h2>\s*<p>(.*?)</p>', h, re.S)]
    assert qa == [(text(build.esc(q)), text(build.esc(a))) for q, a in t["faqs"]]
    assert text(build.esc(t["intro"])) in text(h.split("<body", 1)[1])
    assert build.wa_link(lang, topic.get("wa_code", "HUB-GUIDE")) in html.unescape(h)


def test_inner_pages_use_shared_assets():
    """Общий набор с главной: каждая картинка и шрифт внутренней страницы есть в docs/otk/t, своих копий нет."""
    n = 0
    for p in (ROOT / "docs").rglob("index.html"):
        h = p.read_text(encoding="utf-8")
        if '"BreadcrumbList"' not in h and "tournaments-antalya-this-week" not in p.parts:
            continue
        n += 1
        refs = set(re.findall(r'url\((?!data:|["\']|#)([^)]+)\)', h) + re.findall(r'<(?:img|image|link rel="preload")[^>]*? (?:src|href)="(?!data:|#|http)([^"]+)"', h))
        assert refs and all(r.startswith(("../otk/t/", "../../otk/t/")) for r in refs), (p, refs)
        assert not [r for r in refs if not (p.parent / r).exists()], p
    assert n == len(PAGES) + 8   # турниры недели на 8 языках (es, fr, de, pl — 02.01)


def test_only_known_phones_on_every_inner_page():
    """check_phones смотрит страницы из .pd-gate.json; здесь — все внутренние, и метка ворот стоит только у номера клуба."""
    club, neighbors, errors = check_phones.numbers(build.CLUBS)
    assert not errors
    for p in (ROOT / "docs").glob("**/*/index.html"):
        rel = p.relative_to(ROOT).as_posix()
        h = p.read_text(encoding="utf-8")
        if "otk/t/jost" not in h or rel in {f"docs/{L}/index.html" for L, _, _ in build.LANGS}:
            continue
        assert not check_phones.foreign(h, {club} | (neighbors if rel in check_phones.NEIGHBOR_PATHS else set())), rel
        assert not [s for s in h.split("\n") if "pd-gate: allow" in s and check_phones.foreign(s, club)], rel
