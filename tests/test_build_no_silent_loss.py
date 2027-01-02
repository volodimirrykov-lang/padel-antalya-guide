"""CTO 26.12: без файла оформления тем сборка падает, а не теряет 92 страницы молча."""
import re, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


def test_build_fails_without_temy_css(tmp_path):
    shutil.copytree(ROOT / "src", tmp_path / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(ROOT / "docs", tmp_path / "docs")
    (tmp_path / "src" / "otkrytka" / "inner" / "temy.css").unlink()
    r = subprocess.run([sys.executable, str(tmp_path / "src" / "build.py")], cwd=tmp_path / "src",
                       capture_output=True, text=True, timeout=600)
    assert r.returncode != 0
    assert "temy.css" in r.stderr


def test_sitemap_has_all_pages():
    urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "docs" / "sitemap.xml").read_text(encoding="utf-8"))
    assert len(urls) == 184, len(urls)   # +42: темы на es и fr (ea7495, 31.12); +30: 15 тем на de и pl (02.01); +4: uk ×3 и tr ×1 (02.01); +4: турниры недели es, fr, de, pl (02.01)


def test_card_word_not_empty_on_any_language():
    """CTO 02.01 (#70): у каждой темы на каждом её языке крупное слово открытки не пустое (de/pl 15 тем были пустыми)."""
    import json
    src = (ROOT / "src" / "otkrytka" / "inner" / "temy.py").read_text(encoding="utf-8")
    words = {m[1]: dict(zip(("en", "tr", "ru", "uk", "de", "pl", "es", "fr"), m[2].split("|")))
             for m in re.finditer(r"'([a-z0-9-]+)': \(_w\('([^']*)'\)", src)}
    words["padel-court-prices-antalya"] = dict(zip(("en", "tr", "ru", "uk", "de", "pl", "es", "fr"),
                                                   re.search(r"PRICE: \(_w\('([^']*)'\)", src)[1].split("|")))
    topics = json.loads((ROOT / "src" / "topics.json").read_text(encoding="utf-8"))["topics"]
    empty = [(t["slug"], l) for t in topics for l in ["en"] + [k for k in t if isinstance(t[k], dict)]
             if not words.get(t["slug"], {}).get(l, "").strip()]
    assert empty == []
