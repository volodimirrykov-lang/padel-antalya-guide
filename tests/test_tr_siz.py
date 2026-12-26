"""Турецкая главная обращается на «siz» (правило Демида 08.12, CMO 26.12). Кнопки «Kort ayırt», «WhatsApp’tan yaz» — без изменений."""
import json
import os
import re
import subprocess
import sys
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
from test_otkrytka import _ev, _snap  # noqa: E402

SEN = ["Hiç oynamadın mı", "geliyorsan bir", "Eli boş gel<", "Eli boş gel ", "ayakkabını giy", "akşam boşsun?", "dersiyle başla.",
       "günü kortta bitir<", "tek gelebilirsin<", "partnerin yoksa", "güne kortta başla<", "sen yine gel", "haber ver.",
       "istersen ", "lazımsa yaz.", "Sana hangisi", "geleceksin?", "aklına takılanlar", "Servis sende", "Yaz, sana",
       "katılırsın.", ">sen<", ">partnerin<"]


def test_tr_home_uses_siz(tmp_path):
    snap = _snap(tmp_path, [_ev(1, "19:30", "EVENING AMERICANO ALL LEVELS", 8, 5, "ZzYyXxWw98765")])
    env = dict(os.environ, OTK_SNAP=str(snap), PYTHONDONTWRITEBYTECODE="1", OTK_FACES="")
    subprocess.run([sys.executable, str(ROOT / "src" / "otkrytka" / "build_home.py"), str(tmp_path / "s")],
                   check=True, env=env, capture_output=True)
    h = html.unescape((tmp_path / "s" / "tr" / "index.html").read_text(encoding="utf-8"))
    left = [p for p in SEN if p in h]
    assert not left, left
    for btn in ("Kort ayırt", "WhatsApp’tan yaz"):
        assert btn in h
