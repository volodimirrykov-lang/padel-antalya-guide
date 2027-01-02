"""Две-три цены корта на 8 главных. С 02.01.2027 (Hub 09:47): крупно вечер и выходные с подписью времени и кортом,
дневная и утренняя — рядом, каждая со своим временем (было с 26.12: дневная крупно без времени).

Пока в данных одна цена — главные те же, что раньше (нет строки, нет лишнего JS).
Цены подменяются через OTK_PRICING; числа на странице только из данных.
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src" / "otkrytka"))
import live  # noqa: E402
from test_otkrytka import _ev, _snap  # noqa: E402

ONE = {"court_60": 2000, "court_60_pp": 500, "court_90": 3000, "court_90_pp": 750, "court_120": 4000, "court_120_pp": 1000}
# нарочно числа, которых нет на странице иначе: видно, что они пришли из данных
TWO = {**ONE, "court_60": 2604, "court_60_pp": 651, "court_90": 3912, "court_90_pp": 978,
       "court_120": 5212, "court_120_pp": 1303, "court_60_day": 2204, "court_60_day_pp": 551,
       "court_90_day": 3308, "court_90_day_pp": 827, "court_120_day": 4412, "court_120_day_pp": 1103,
       "valid_from": "01.01.2027"}


def _build(tmp, pricing):
    pf = tmp / "pricing.json"
    pf.write_text(json.dumps(pricing))
    snap = _snap(tmp, [_ev(1, "19:30", "EVENING AMERICANO ALL LEVELS", 8, 5, "ZzYyXxWw98765")])
    out = tmp / "site"
    env = dict(os.environ, OTK_SNAP=str(snap), OTK_PRICING=str(pf), PYTHONDONTWRITEBYTECODE="1", OTK_FACES="")
    subprocess.run([sys.executable, str(ROOT / "src" / "otkrytka" / "build_home.py"), str(out)],
                   check=True, env=env, capture_output=True)
    return out


@pytest.fixture(scope="module")
def two(tmp_path_factory):
    return _build(tmp_path_factory.mktemp("two"), TWO)


@pytest.fixture(scope="module")
def one(tmp_path_factory):
    return _build(tmp_path_factory.mktemp("one"), ONE)


def _page(site, lang):
    return (site / live.PREFIX[lang] / "index.html").read_text(encoding="utf-8")


@pytest.mark.parametrize("lang", live.LG)
def test_one_price_page_unchanged(one, lang):
    h = _page(one, lang)
    assert 'class="pr2"' not in h and "data-e" not in h
    assert 'class="pst2"' not in h and 'class="mlab"' not in h and 'class="tlab"' not in h
    js = json.loads(re.search(r"const P=(\[ ?\[.*?\]\])", h)[1])
    assert [r[:2] for r in js] == [[500, 2000], [750, 3000], [1000, 4000]] and all(len(r) == 3 for r in js)


@pytest.mark.parametrize("lang", live.LG)
def test_two_prices_evening_big_day_below(two, lang):
    # 02.01.2027 (Hub 09:47, слово владельца о паре): крупно — вечер с подписью времени, дневная строкой ниже со своим временем
    h = _page(two, lang)
    day, rest = live.PERIODS[lang]
    assert "data-q>651<" in h and "data-c>2604<" in h
    k, vat = live.COURT_W[lang], live.VAT[lang]
    assert (f'<p class="pr2" style="margin:0 0 14px">{day}: <b><span data-e>551</span>&nbsp;₺</b> ({k} <span data-ec>2204</span>&nbsp;₺). '
            f'{rest}: <b><span data-q>651</span>&nbsp;₺</b> ({k} <span data-c>2604</span>&nbsp;₺). {vat}.</p>') in h
    js = json.loads(re.search(r"const P=(\[ ?\[.*?\]\])", h)[1])
    assert [r[:2] + r[3:] for r in js] == [[651, 2604, 551, 2204], [978, 3912, 827, 3308], [1303, 5212, 1103, 4412]]
    assert "$('[data-e]'" in h  # при смене длительности дневная цена меняется
    # время видно у крупной цены, в первом экране и над кнопками 60/90/120
    assert f'class="mlab"' in h and f'>{rest}</p>' in h
    assert f'{rest} · {k} 2604&nbsp;₺' in h and f'{day}: 551&nbsp;₺ ({k} 2204&nbsp;₺)' in h
    assert f'class="tlab"' in h and f'>{rest}:</p>' in h
    for old in ("data-q>500<", ">500&nbsp;₺", " 2000 ₺", ">2000<"):
        assert old not in h, old


def test_periods_cover_all_languages():
    assert set(live.PERIODS) == set(live.COURT_W) == set(live.VAT) == set(live.MAIN_THREE) == set(live.LG)


def test_no_double_dot():
    # Codex P3 27.12: «Inkl. MwSt..» — строка сама ставит точку после налога
    import live
    assert all(not v.endswith(".") for v in live.VAT.values())


# третья цена (с 01.01.2027): утро до 10:00 каждый день — строкой первой; крупно по-прежнему дневная
THREE = {**TWO, "court_60_early": 1604, "court_60_early_pp": 401, "court_90_early": 2408, "court_90_early_pp": 602,
         "court_120_early": 3212, "court_120_early_pp": 803}


@pytest.fixture(scope="module")
def three(tmp_path_factory):
    return _build(tmp_path_factory.mktemp("three"), THREE)


@pytest.mark.parametrize("lang", live.LG)
def test_three_prices_morning_in_line_and_calculator(three, lang):
    h = _page(three, lang)
    day, rest = live.PERIODS_THREE[lang]
    k = live.COURT_W[lang]
    assert (f'{live.EARLY[lang]}: <b><span data-a>401</span>&nbsp;₺</b> ({k} <span data-ac>1604</span>&nbsp;₺). '
            f'{day}: <b><span data-e>551</span>') in h and f'{rest}: <b><span data-q>651<' in h
    js = json.loads(re.search(r"const P=(\[ ?\[.*?\]\])", h)[1])
    assert [r[:2] + r[3:] for r in js] == [[651, 2604, 551, 2204, 401, 1604], [978, 3912, 827, 3308, 602, 2408],
                                           [1303, 5212, 1103, 4412, 803, 3212]]
    assert "$('[data-a]'" in h
    assert set(live.EARLY) == set(live.PERIODS_THREE) == set(live.LG)
    # первый экран: утро и день мелко, каждая со своим временем и кортом
    assert f'{live.EARLY[lang]}: 401&nbsp;₺ ({k} 1604&nbsp;₺) · {day}: 551&nbsp;₺ ({k} 2204&nbsp;₺)' in h
    # крупная цена и кнопки: «будни с 17:00, выходные с 10:00» (CMO 09:55), не «с 17:00, в выходные»
    m = live.MAIN_THREE[lang]
    assert f'>{m}</p>' in h and f'>{m}:</p>' in h and f'{m} · {k} 2604&nbsp;₺' in h
    assert f'>{live.PERIODS[lang][1]}</p>' not in h
