"""Сверка внутренних страниц: прежние (git show <ветка>:docs/…) против собранных в docs.

    python3 src/otkrytka/inner/sverka.py [ветка, по умолчанию feat/otkrytka]

Печатает число страниц с расхождением по каждому пункту и примеры; код выхода 1, если они есть.
Разрешено только добавленное: BreadcrumbList, og, новые ссылки шапки и марок.
"""
import json
import re
import subprocess
import sys
from collections import defaultdict
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urljoin

ROOT = Path(__file__).resolve().parents[3]
BASE = "https://padelantalya.org/"
HOME = {"docs/index.html"} | {f"docs/{l}/index.html" for l in "tr ru de es fr uk pl".split()}
find = lambda r, s: re.findall(r, s, re.S)
text = lambda s: re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", "", s))).strip()
# названия игр: эмодзи и вид апострофа на странице не считаются
name = lambda s: re.sub(r"[^\w+ ]", "", s).split()


def ld(h):
    return [json.loads(x) for x in find(r'<script type="application/ld\+json">(.*?)</script>', h)]


def read(h, url):
    """Всё, что сверяем, одинаково для старой и новой разметки."""
    body = re.sub(r"<(script|style|svg)\b.*?</\1>", "", h.split("<body", 1)[1], flags=re.S)
    hrefs = {urljoin(url, unescape(x)) for x in find(r'<a\b[^>]*?\bhref="([^"]*)"', body)}
    js = ld(h)
    qa = (find(r"<summary><strong>(.*?)</strong></summary>\s*<p[^>]*>(.*?)</p>", body)
          or find(r'<article class="q".*?<h2>(.*?)</h2>\s*<p>(.*?)</p>', body))
    return {
        "title": [text(x) for x in find(r"<title>(.*?)</title>", h)],
        "description": [unescape(x) for x in find(r'<meta name="description" content="(.*?)"', h)],
        "canonical": find(r'<link rel="canonical" href="(.*?)"', h),
        "hreflang": sorted(find(r'<link rel="alternate" hreflang="(.*?)" href="(.*?)"', h)),
        "robots": find(r'<meta name="robots" content="(.*?)"', h),
        "h1": [text(x) for x in find(r"<h1[^>]*>(.*?)</h1>", body)],
        "JSON-LD FAQPage": [x for x in js if x.get("@type") == "FAQPage"],
        "JSON-LD клуба": [x for x in js if x.get("@type") == "SportsActivityLocation"],
        "JSON-LD игр": [[name(e["name"]), {k: v for k, v in e.items() if k != "name"}] for x in js for e in x.get("@graph", [])],
        "вопросы и ответы": [(text(q), text(a)) for q, a in qa],
        "ячейки цен": [text(x) for x in find(r"<t[dh]\b[^>]*>(.*?)</t[dh]>", body)],
        "строка о рекламе": [text(x) for x in find(r'<p class="[^"]*v7-disclosure[^"]*"[^>]*>(.*?)</p>', body)],
        "внутренние ссылки": {x for x in hrefs if x.startswith(BASE)},
        "WhatsApp с кодом": {unquote(x) for x in hrefs if "wa.me/" in x and "[HUB-" in unquote(x)},
        "racket.id": {x for x in hrefs if "racket.id/" in x},
        "_types": sorted(x.get("@type", "@graph") for x in js),
        "_text": text(re.sub(r"<[^>]+>", " ", body)),
        "_intro": [text(x) for x in find(r"</h1>.*?<p>(.*?)</p>", body)[:1]],
    }


def compare(old, new):
    """{пункт: пример} по одной странице. У наборов ссылок расхождение — потерянная ссылка."""
    bad = {}
    for k, a in old.items():
        if k.startswith("_"):
            continue
        b = new[k]
        if isinstance(a, set):
            if a - b:
                bad[k] = sorted(a - b)[:3]
        elif a != b:
            bad[k] = next(((x, y) for x, y in zip(a, b) if x != y), (len(a), len(b)))
    if any(x not in new["_text"] for x in old["_intro"]):
        bad["вводный текст"] = old["_intro"]
    extra = [t for t in new["_types"] if t != "BreadcrumbList" and t not in old["_types"]]
    if extra or new["_types"].count("BreadcrumbList") > 1:
        bad["лишняя разметка"] = new["_types"]
    return bad


def main(ref):
    show = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    was = {p for p in show("ls-tree", "-r", "--name-only", ref, "docs").split("\n") if p.endswith("/index.html")} - HOME
    now = {str(p.relative_to(ROOT)) for p in (ROOT / "docs").rglob("index.html")} - HOME
    bad, keys, empty = defaultdict(list), [], defaultdict(int)
    for p in sorted(was & now):
        url = BASE + p[len("docs/"):-len("index.html")]
        old, new = read(show("show", f"{ref}:{p}"), url), read((ROOT / p).read_text(encoding="utf-8"), url)
        keys = [k for k in old if k[0] != "_"] + ["вводный текст", "лишняя разметка"]
        for k in old:
            empty[k] += not old[k]
        for k, v in compare(old, new).items():
            bad[k].append((p, v))
    print(f"страниц: было {len(was)}, стало {len(now)}, сверено {len(was & now)}")
    for p in sorted(was ^ now):
        bad["состав страниц"].append((p, "нет в docs" if p in was else "новая"))
    for k in keys + ["состав страниц"]:
        note = f" (на прежних страницах пункт есть у {len(was) - empty[k]})" if empty.get(k) else ""
        print(f"{k}: {len(bad[k])}{note}")
        for p, v in bad[k][:3]:
            print("    ", p, str(v)[:300])
    return 1 if any(bad.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "feat/otkrytka"))
