"""Главная «Открытка» (каркас, Hub 26.12): игры и цены — из источника, не руками.

Сборка идёт по подменённому снимку racket.id; проверяем то, что увидит гость на странице.
"""
import datetime as dt
import json
import os
import html
import re
import subprocess
import urllib.parse
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "otkrytka"))
import live  # noqa: E402


def _snap(tmp_path, events):
    p = tmp_path / "snapshot.json"
    p.write_text(json.dumps({"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
                             "tournaments": events}))
    return p


def _ev(day, hm, title, slots, taken, pid="AbCdEfGh12345"):
    d = (dt.datetime.now(live.tp.ANTALYA) + dt.timedelta(days=day)).strftime("%Y-%m-%d")
    return {"title": title, "date": f"{d} {hm}:00", "end_time": "23:00:00", "slots": str(slots),
            "participants_count": taken, "product_id": pid}


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("otk")
    snap = _snap(tmp, [_ev(0, "10:00", "MEXICANO ALL LEVELS 🎾", 12, 12),
                       _ev(1, "19:30", "EVENING AMERICANO ALL LEVELS", 8, 5, "ZzYyXxWw98765"),
                       _ev(2, "18:00", "PAIR AMERICANO", 0, 0, "")])
    out = tmp / "site"
    env = dict(os.environ, OTK_SNAP=str(snap), PYTHONDONTWRITEBYTECODE="1", OTK_FACES="")
    subprocess.run([sys.executable, str(ROOT / "src" / "otkrytka" / "build_home.py"), str(out)],
                   check=True, env=env, capture_output=True)
    return out


def _page(site, lang):
    return (site / live.PREFIX[lang] / "index.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("lang", live.LG)
def test_every_language_is_its_own_page(site, lang):
    h = _page(site, lang)
    assert f'<html lang="{lang}"' in h
    assert f'<link rel="canonical" href="{live.page_url(lang)}">' in h
    for other in live.LG:  # hreflang на все 8 языков
        assert f'hreflang="{other}" href="{live.page_url(other)}"' in h
    assert "{{" not in h


@pytest.mark.parametrize("lang", live.LG)
def test_games_come_from_snapshot(site, lang):
    h = _page(site, lang)
    # игра с местами — со ссылкой записи racket.id, полная — тоже на месте, эмодзи из названия убраны
    assert "racket.id/groups/pQ5uN5ZErqRufJ/ZbOWuIoCNyXqmD" not in h
    assert "ZzYyXxWw98765" in h and "AbCdEfGh12345" in h
    assert "🎾" not in h
    # без product_id — кнопки racket.id нет, ведём в WhatsApp
    assert "PAIR AMERICANO" in h


@pytest.mark.parametrize("lang", live.LG)
def test_prices_come_from_registry(site, lang):
    h = _page(site, lang)
    (_, pp60, c60), *_ = live.prices()
    assert f"data-q>{pp60}<" in h and f"data-c>{c60}<" in h
    js = re.search(r"const P=(\[ ?\[.*?\]\])", h)[1]
    assert [r[:2] for r in json.loads(js)] == [[pp, c] for _, pp, c in live.prices()]


def test_no_large_faces_by_default(site):
    for lang in live.LG:
        h = _page(site, lang)
        ph = live.SRC / "otkrytka" / ("tr" if lang == "tr" else "tourist") / "photos.json"
        rows = json.loads(ph.read_text(encoding="utf-8"))
        # 26.12: кадры с лицами заменены (Hub 08:11) — заглушка нужна, только если такой кадр остался
        assert ('class="noface"' in h) == any(p["лицо_крупно"] for p in rows), lang
        for p in rows:
            if p["лицо_крупно"]:
                assert f'img/{p["id"]}.webp"' not in h, (lang, p["id"])


def test_never_writes_into_docs(tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "src" / "otkrytka" / "build_home.py"), str(ROOT / "docs")],
                       capture_output=True, text=True)
    assert r.returncode != 0 and "docs/" in (r.stderr + r.stdout)


def test_preview_is_noindex(site, tmp_path):
    assert '<meta name="robots" content="index,follow">' in _page(site, "en")  # выпускная сборка — как на действующей главной (п.129)
    env = dict(os.environ, OTK_SNAP=os.environ.get("OTK_SNAP", ""), PYTHONDONTWRITEBYTECODE="1")
    subprocess.run([sys.executable, str(ROOT / "src" / "otkrytka" / "build_home.py"), str(tmp_path / "p"), "--noindex"],
                   check=True, env=env, capture_output=True)
    for lang in live.LG:
        h = (tmp_path / "p" / live.PREFIX[lang] / "index.html").read_text(encoding="utf-8")
        assert '<meta name="robots" content="noindex,nofollow">' in h


def test_release_skips_stale_snapshot_and_guards_docs(tmp_path):
    """predvypusk п.154: снимок старше 6 ч — главные не перезаписываются; в docs/ — только --release."""
    snap = tmp_path / "old.json"
    old = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=live.tp.MAX_SNAPSHOT_AGE_H + 1)
    snap.write_text(json.dumps({"generated_at": old.isoformat(), "tournaments": []}))
    env = dict(os.environ, OTK_SNAP=str(snap), PYTHONDONTWRITEBYTECODE="1", OTK_FACES="")
    bh = str(ROOT / "src" / "otkrytka" / "build_home.py")
    r = subprocess.run([sys.executable, bh, str(tmp_path / "rel"), "--release"], env=env, capture_output=True, text=True)
    assert r.returncode == 0 and "не перезаписываю" in r.stdout
    assert not (tmp_path / "rel" / "index.html").exists()
    r = subprocess.run([sys.executable, bh, str(live.DOCS)], env=env, capture_output=True, text=True)
    assert r.returncode != 0 and "--release" in r.stderr


@pytest.mark.parametrize("lang", live.LG)
def test_sarisu_card_is_announcement_only(site, lang):
    """Sarısu (Hub 26.12): скоро открытие, без даты, цены, числа кортов, брони и карты; в JSON-LD нет."""
    h = _page(site, lang)
    m = re.search(r'<article class="sr" id="c4">(.*?)</article>', h, re.S)
    assert m, "нет карточки Sarısu"
    card = m.group(1)
    assert "instagram.com/v7padel_sarisu" in card
    # Код Сарысу (CMO 30.12, 7b4ac5; точная проверка — Codex 133589): одна ссылка wa.me, в тексте ровно [HUB-GUIDE-SARISU],
    # и тот же текст w6 в словаре переключения языка (на tr словаря нет — страница статическая)
    links = re.findall(r'href="(https://wa\.me/[^"]+)"', card)
    assert len(links) == 1
    msg, = urllib.parse.parse_qs(urllib.parse.urlsplit(html.unescape(links[0])).query)["text"]
    assert re.findall(r"\[[^]]+\]", msg) == ["[HUB-GUIDE-SARISU]"]
    if lang != "tr":
        texts, _ = json.JSONDecoder().raw_decode(h.split("const T=", 1)[1])
        assert 'data-w="w6"' in card and texts["w6"] == [msg]
    text = re.sub(r"<svg.*?</svg>|<[^>]+>", " ", card)
    assert not re.search(r"\d{1,2}[.:]\d{2}|₺|TL|\b20\d\d\b", text), text
    assert not re.search(r"maps\.|booking", card)
    assert 'href="#c4"' in h
    for ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        assert "Sar" not in ld
