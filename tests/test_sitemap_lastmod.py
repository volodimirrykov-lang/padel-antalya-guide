"""lastmod в sitemap меняется только при смене содержимого страницы (Hub 26.12)."""
import importlib.util, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT / "src"))
spec = importlib.util.spec_from_file_location("build_lm", ROOT / "src" / "build.py")
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)


def test_lastmod_follows_content(tmp_path, monkeypatch):
    monkeypatch.setattr(b, "DOCS", tmp_path)
    monkeypatch.setattr(b, "LASTMOD_FILE", tmp_path / "lm.json")
    (tmp_path / "a").mkdir()
    page = tmp_path / "a" / "index.html"
    u = "https://padelantalya.org/a/"
    page.write_text("<p>текст</p><i>обновлено 26.12, 10:51 · 2026-12-26</i>")
    assert b.honest_lastmod([u], today="2026-12-26")[u] == "2026-12-26"
    # только штамп времени сменился — дата прежняя
    page.write_text("<p>текст</p><i>обновлено 27.12, 07:05 · 2026-12-27</i>")
    assert b.honest_lastmod([u], today="2026-12-27")[u] == "2026-12-26"
    # сменился текст — новая дата
    page.write_text("<p>другой текст</p><i>обновлено 28.12, 07:05 · 2026-12-28</i>")
    assert b.honest_lastmod([u], today="2026-12-28")[u] == "2026-12-28"
    assert json.loads((tmp_path / "lm.json").read_text())[u][1] == "2026-12-28"


def test_sitemap_dates_match_store():
    """Дата каждой страницы в sitemap — из хранилища отпечатков, а не день сборки (одинаковые даты допустимы,
    если страницы правда менялись в один день — например, выпуск нового вида всех внутренних)."""
    import re
    sm = (ROOT / "docs" / "sitemap.xml").read_text()
    store = json.loads((ROOT / "src" / "sitemap_lastmod.json").read_text())
    pairs = re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", sm)
    assert len(pairs) > 50 and all(store[u][1] == d for u, d in pairs)


def test_fingerprint_ignores_fonts_and_german_stamp():
    a = '<style>@font-face{src:url(data:font/woff2;base64,AAAA+bb/1=)}</style><p>Stand: 26.12., 17:41</p><p>x</p>'
    c = '<style>@font-face{src:url(data:font/woff2;base64,ZZZZ+qq/9=)}</style><p>Stand: 27.12., 07:05</p><p>x</p>'
    assert b.page_fingerprint(a) == b.page_fingerprint(c)
    assert b.page_fingerprint(a) != b.page_fingerprint(a.replace("<p>x</p>", "<p>y</p>"))


def test_fingerprint_ignores_postmark_date():
    """Штемпель внутренних страниц — дата сборки «26.12.26» (Codex #126726)."""
    a = '<svg class="pm"><text>26.12.26</text></svg><p>текст</p>'
    assert b.page_fingerprint(a) == b.page_fingerprint(a.replace("26.12.26", "27.12.26"))


def test_inner_facts_date_is_checked_date_not_build_date():
    """«Факты проверены» на страницах тем — дата сверки (live.FACTS_CHECKED), не день сборки."""
    import re
    sys.path.insert(0, str(ROOT / "src" / "otkrytka"))
    import live
    for p in (ROOT / "docs").rglob("index.html"):
        m = re.search(r'<p class="fc">.*?<span class="nw">([^<]+)</span>', p.read_text(encoding="utf-8"))
        if m:
            assert m.group(1) == live.FACTS_CHECKED, p


def test_menu_and_head_changes_keep_date(tmp_path, monkeypatch):
    """02.01: меню языков, hreflang и подвал меняются у всех страниц разом — это не изменение текста (Hub 11:39)."""
    monkeypatch.setattr(b, "DOCS", tmp_path)
    monkeypatch.setattr(b, "LASTMOD_FILE", tmp_path / "lm.json")
    (tmp_path / "a").mkdir()
    page = tmp_path / "a" / "index.html"
    u = "https://padelantalya.org/a/"
    page.write_text('<head><link hreflang="en"></head><nav>EN TR</nav><main><p>текст</p></main><footer>x</footer>')
    assert b.honest_lastmod([u], today="2027-01-01")[u] == "2027-01-01"
    page.write_text('<head><link hreflang="en"><link hreflang="de"></head><nav>EN TR DE</nav><main class="k"><p>текст</p></main><footer>y</footer>')
    assert b.honest_lastmod([u], today="2027-01-02")[u] == "2027-01-01"
    page.write_text('<head></head><main><p>новый текст</p></main>')
    assert b.honest_lastmod([u], today="2027-01-03")[u] == "2027-01-03"


def test_old_store_entry_keeps_date(tmp_path, monkeypatch):
    """Переход на отпечаток текста не ставит всем сегодняшнюю дату: старая запись [отпечаток, дата] сохраняет дату."""
    monkeypatch.setattr(b, "DOCS", tmp_path)
    monkeypatch.setattr(b, "LASTMOD_FILE", tmp_path / "lm.json")
    (tmp_path / "a").mkdir()
    (tmp_path / "a" / "index.html").write_text("<main><p>текст</p></main>")
    u = "https://padelantalya.org/a/"
    (tmp_path / "lm.json").write_text(json.dumps({u: ["старый-отпечаток-html", "2026-12-26"]}))
    assert b.honest_lastmod([u], today="2027-01-02")[u] == "2026-12-26"
    assert json.loads((tmp_path / "lm.json").read_text())[u][2] == b.FP_VERSION
