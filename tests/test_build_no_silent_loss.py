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
    assert len(urls) == 176, len(urls)   # +42: темы на es и fr (ea7495, 31.12); +30: 15 тем на de и pl (02.01)
