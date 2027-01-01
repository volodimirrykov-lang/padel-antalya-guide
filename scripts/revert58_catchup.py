#!/usr/bin/env python3
"""Догон отката #58 (ветка revert/court-price-58) к свежему main без ручных правок.

Для каждого файла: трёхстороннее слияние на уровне слов (git merge-file),
база = файл после #58 (8517f14), «наше» = файл до #58 (8517f14^1), «их» = main.
Итог = main, где только изменения #58 (цены корта) повёрнуты назад.
Конфликт на уровне слов = стоп, файл не пишется.

  python3 scripts/revert58_catchup.py <main-ref> <файл>...
"""
import re, subprocess, sys, tempfile, os

PR58 = "8517f14"
NL = "⏎NL⏎"  # в файлах не встречается (проверяется)

def show(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], capture_output=True, check=True).stdout.decode()

def tok(text):
    assert NL not in text
    parts = re.findall(r"[^\s<>\"]+|\s|[<>\"]", text)
    assert "".join(parts) == text
    return "".join((NL if p == "\n" else p) + "\n" for p in parts)

def untok(s):
    return "".join(("\n" if l == NL else l) for l in s.split("\n")[:-1])

def main():
    ref, files = sys.argv[1], sys.argv[2:]
    bad = 0
    for path in files:
        before, after, cur = show(PR58 + "^1", path), show(PR58, path), show(ref, path)
        with tempfile.TemporaryDirectory() as d:
            p = {k: os.path.join(d, k) for k in ("ours", "base", "theirs")}
            for k, t in (("ours", before), ("base", after), ("theirs", cur)):
                open(p[k], "w").write(tok(t))
            r = subprocess.run(["git", "merge-file", "-p", p["ours"], p["base"], p["theirs"]], capture_output=True)
            if r.returncode != 0:
                print(f"КОНФЛИКТ {path}: {r.returncode}"); bad += 1; continue
            out = untok(r.stdout.decode())
        open(path, "w").write(out)
        print(f"ok {path}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
