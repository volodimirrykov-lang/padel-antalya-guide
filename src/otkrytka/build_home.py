"""Сборка главной «Открытка»: 7 языков по макету 56 (tourist/), /tr/ по макету 57 (tr/).

    python3 src/otkrytka/build_home.py <папка> [--noindex]
    python3 src/otkrytka/build_home.py docs --release      # выпуск: build.py и refresh_tournaments.sh

Пишет <папка>/index.html (en), <папка>/<язык>/index.html и картинки в <папка>/otk/.
В docs/ пишет только с --release (Hub 26.12 08:11; predvypusk п.154, 155). Снимок racket.id
старше tournaments_page.MAX_SNAPSHOT_AGE_H — главные в docs/ не перезаписываются: лучше прошлая
сборка, чем пустой список игр.
Игры и цены берутся из источника (live.py), руками в страницу не вписываются.
"""
import os
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import live  # noqa: E402


class _Refs(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("src"):
            self.refs.append(a["src"])
        if tag == "image" and a.get("href"):
            self.refs.append(a["href"])
        if a.get("srcset"):
            self.refs += [p.strip().split()[0] for p in a["srcset"].split(",")]


def _assets(dst, kind, folder):
    d = dst / "otk" / kind
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(HERE / folder / "img", d / "img")
    for f in (HERE / "assets").iterdir():
        shutil.copy(f, d / f.name)


def _speed(out, pages):
    """Hub 26.12 10:27 (скорость без смены вида).
    1) Jost — preload в начале head (замер 26.12: без него LCP en 2,4 с, с ним 2,2 с).
    2) Caveat (рукописный) урезан до знаков, которые есть на всех собранных страницах: 140 КБ → десятки.
       Новые слова в текстах сами попадут в набор при сборке."""
    import re as _re
    from fontTools import subset as _ss
    chars = set()
    for p in sorted(out.rglob("index.html")):  # и внутренние страницы: шрифты у них общие с главной
        chars |= set(_re.sub(r"<[^>]+>", " ", p.read_text(encoding="utf-8")))
    chars |= set("0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ .,:;!?'\"«»—–-()₺%")
    uni = sorted(ord(c) for c in chars if ord(c) > 31)
    for d in ("t", "tr"):
        for f in sorted((out / "otk" / d).glob("caveat-*.woff2")):
            o = _ss.Options(); o.flavor = "woff2"; o.layout_features = ["*"]
            fnt = _ss.load_font(str(f), o)
            s = _ss.Subsetter(o); s.populate(unicodes=uni); s.subset(fnt)
            _ss.save_font(fnt, str(f), o)
    # 3) Крупный заголовок на карте (ANTALYA, 2027) — самый большой элемент первого экрана (LCP).
    #    Он ждал скачивания Jost; теперь в страницу вшит срез Jost 800 только с его буквами (~2 КБ):
    #    тот же шрифт и та же толщина, вид не меняется, заголовок рисуется сразу с HTML.
    import base64 as _b64, io as _io
    from fontTools.ttLib import TTFont as _TT
    from fontTools.varLib import instancer as _inst
    for p in pages:
        h = p.read_text(encoding="utf-8")
        big = set()
        for m in _re.finditer(r'<text([^>]*font-weight="800"[^>]*)>([^<]*)</text>', h):
            if "Jost" in m.group(1):
                big |= set(m.group(2))
        if not big:
            continue
        d = "tr" if p.parent.name == "tr" else "t"
        cut = []
        for fn in ("jost-latin", "jost-latin-ext", "jost-cyrillic"):
            f = _TT(str(out / "otk" / d / f"{fn}.woff2"))
            cmap = f.getBestCmap()
            mine = [ord(c) for c in sorted(big) if ord(c) in cmap]  # sorted: один и тот же шрифт при каждой сборке
            if not mine:
                continue
            f = _inst.instantiateVariableFont(f, {"wght": 800})
            o = _ss.Options(); o.flavor = "woff2"; o.layout_features = ["kern"]; o.hinting = False
            s = _ss.Subsetter(o); s.populate(unicodes=mine); s.subset(f)
            b = _io.BytesIO(); f.flavor = "woff2"; f.recalcTimestamp = False; f.save(b)  # без времени сборки в head: тот же шрифт при каждой сборке
            cut.append(f"@font-face{{font-family:'JostH';font-weight:800;font-display:block;src:url(data:font/woff2;base64,{_b64.b64encode(b.getvalue()).decode()}) format('woff2');unicode-range:{','.join('U+%04X' % u for u in sorted(mine))}}}")
        h = _re.sub(r'(<text[^>]*?)font-family="Jost,sans-serif"([^>]*font-weight="800")', r'\1font-family="JostH,Jost,sans-serif"\2', h)
        h = _re.sub(r'(<text[^>]*font-weight="800"[^>]*?)font-family="Jost,sans-serif"', r'\1font-family="JostH,Jost,sans-serif"', h)
        h = h.replace("<style>", "<style>" + "".join(cut), 1)
        p.write_text(h, encoding="utf-8")
    # 4) Снимки и текстуры бумаги не задерживают первый экран: снимки — loading=lazy (в кадре они
    #    грузятся сразу после разметки), текстуры подставляются после загрузки страницы.
    for p in pages:
        h = p.read_text(encoding="utf-8")
        h = h.replace("<img fetchpriority=high ", "<img loading=lazy ")
        h = _re.sub(r"<img (?!loading=)", "<img loading=lazy ", h)
        h = _re.sub(r'<image href="([^"]*/st-[a-z]+\.webp)"', r'<image data-st="\1"', h)
        h = h.replace("</body>", "<script>addEventListener('load',()=>document.querySelectorAll('image[data-st]').forEach(e=>e.setAttribute('href',e.dataset.st)))</script></body>", 1)
        p.write_text(h, encoding="utf-8")
    for p in pages:
        h = p.read_text(encoding="utf-8")
        ap = "../otk/" if p.parent != out else "otk/"
        d = "tr" if "/tr/" in str(p.relative_to(out).as_posix()) or p.parent.name == "tr" else "t"
        lang = p.parent.name if p.parent != out else "en"
        fs = ["jost-latin.woff2", "jost-latin-ext.woff2"] + (["jost-cyrillic.woff2"] if lang in ("ru", "uk") else [])
        pre = "".join(f'<link rel="preload" href="{ap}{d}/{x}" as="font" type="font/woff2" crossorigin>' for x in fs)
        p.write_text(h.replace('<meta charset="utf-8">', '<meta charset="utf-8">' + pre, 1), encoding="utf-8")


def build(out, noindex=False, release=False):
    out = Path(out).resolve()
    in_docs = (live.DOCS.resolve() == out) or live.DOCS.resolve() in out.parents
    if in_docs and (not release or noindex):
        raise SystemExit("в docs/ пишет только выпуск: --release, без --noindex")
    if release:
        if os.environ.get("OTK_SNAP"):
            live.tp.SNAP = Path(os.environ["OTK_SNAP"])
        _, _, age_h = live.tp.load_events()
        if age_h > live.tp.MAX_SNAPSHOT_AGE_H:
            print(f"[otkrytka] снимок racket.id старше {live.tp.MAX_SNAPSHOT_AGE_H} ч ({age_h:.1f} ч) — главные не перезаписываю")
            return False
    out.mkdir(parents=True, exist_ok=True)
    _assets(out, "t", "tourist")
    _assets(out, "tr", "tr")
    pages = []
    for lang in live.LG:
        if lang == "tr":
            dst, ap = out / "tr" / "index.html", "../otk/tr/"
            cmd = [sys.executable, "build.py", str(dst), ap]
            cwd = HERE / "tr"
        else:
            sub = out if lang == "en" else out / lang
            dst = sub / "index.html"
            ap = "otk/t/" if lang == "en" else "../otk/t/"
            cmd = [sys.executable, "build.py", lang, str(dst), ap]
            cwd = HERE / "tourist"
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(cmd, cwd=cwd, check=True, env={"PYTHONDONTWRITEBYTECODE": "1", "PATH": "/usr/bin:/bin", "OTK_FACES": os.environ.get("OTK_FACES", ""),
                                                               "OTK_SNAP": os.environ.get("OTK_SNAP", ""), "OTK_PRICING": os.environ.get("OTK_PRICING", ""), "OTK_TODAY": os.environ.get("OTK_TODAY", "")})
        pages.append(dst)
    if not noindex:  # выпуск: как на действующей главной (predvypusk п.129)
        for p in pages:
            h = p.read_text(encoding="utf-8")
            if 'name="robots"' not in h:
                p.write_text(h.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="index,follow">', 1), encoding="utf-8")
    if noindex:  # проверочный адрес: поиск не должен видеть каркас
        for p in pages:
            h = p.read_text(encoding="utf-8")
            p.write_text(h.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">', 1), encoding="utf-8")
    _speed(out, pages)
    # каждая картинка и файл, на которые ссылается страница, лежат рядом
    missing = []
    for p in pages:
        h = p.read_text(encoding="utf-8")
        assert "{{" not in h, p
        r = _Refs()
        r.feed(h)
        for ref in r.refs:
            if ref.startswith(("http", "#", "data:", "mailto:")):
                continue
            if not (p.parent / ref.split("?")[0]).exists():
                missing.append((str(p.relative_to(out)), ref))
    if missing:
        raise SystemExit(f"нет файлов: {missing[:10]}")
    for p in pages:
        print(f"{p.relative_to(out)}  {p.stat().st_size // 1024} КБ")
    return True


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a not in ("--noindex", "--release")]
    build(args[0] if args else HERE.parent.parent / "preview", noindex="--noindex" in sys.argv,
          release="--release" in sys.argv)
