"""Сборка главной «Открытка»: 7 языков по макету 56 (tourist/), /tr/ по макету 57 (tr/).

    python3 src/otkrytka/build_home.py <папка> [--noindex]

Пишет <папка>/index.html (en), <папка>/<язык>/index.html и картинки в <папка>/otk/.
В docs/ НЕ пишет: пока это каркас для проверки, не выпуск (Hub 26.12 08:11).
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


def build(out, noindex=False):
    out = Path(out).resolve()
    if (live.DOCS.resolve() == out) or live.DOCS.resolve() in out.parents:
        raise SystemExit("каркас не пишется в docs/: это выпуск, его делает дверь")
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
                                                               "OTK_SNAP": os.environ.get("OTK_SNAP", "")})
        pages.append(dst)
    if noindex:  # проверочный адрес: поиск не должен видеть каркас
        for p in pages:
            h = p.read_text(encoding="utf-8")
            p.write_text(h.replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">', 1), encoding="utf-8")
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


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--noindex"]
    build(args[0] if args else HERE.parent.parent / "preview", noindex="--noindex" in sys.argv)
