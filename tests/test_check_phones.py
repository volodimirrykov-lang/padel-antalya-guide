"""check_phones: список путей при коммите — из HEAD, как у pd_gate (Security 25.12).

Новое исключение «phone» идёт отдельным коммитом раньше страниц. Между коммитами не должно быть дыры:
чужой номер на новом пути печатается сразу и не проходит следующий коммит; проверка рабочей копии
(перед выпуском) строгая; нет .pd-gate.json в HEAD — отказ.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src" / "check_phones.py"
CLUB = "+90 500 000 00 00"  # pd-gate: allow синтетика теста, не номер
OTHER = "+90 500 000 00 01"  # pd-gate: allow синтетика теста, не номер


def git(repo, *a):
    subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True)


def write(repo, path, text):
    p = repo / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def gate(paths):
    return json.dumps({"allow": [{"paths": paths, "kinds": ["phone"], "reason": "тест"}]})


def run(repo, staged=True):
    args = [sys.executable, str(repo / "src" / "check_phones.py")] + (["--staged"] if staged else [])
    return subprocess.run(args, capture_output=True, text=True)


@pytest.fixture
def repo(tmp_path):
    r = tmp_path / "g"
    (r / "src").mkdir(parents=True)
    shutil.copy(SRC, r / "src" / "check_phones.py")
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.invalid")  # pd-gate: allow тестовый адрес RFC 2606, не ПД
    git(r, "config", "user.name", "t")
    (tmp_path / "nohooks").mkdir()
    git(r, "config", "core.hooksPath", str(tmp_path / "nohooks"))  # синтетический репо: глобальные хуки V7 не нужны
    write(r, "src/clubs_data.json", json.dumps({"clubs": [{"name": "V7 Padel Antalya", "phone": CLUB}]}))
    write(r, ".pd-gate.json", gate(["docs/kids/index.html"]))
    write(r, "docs/kids/index.html", f"<p>{CLUB}</p>")
    write(r, "docs/index.html", f"<p>{CLUB} сосед {OTHER}</p>")  # старая страница с чужим номером
    git(r, "add", "-A")
    git(r, "commit", "-qm", "база")
    return r


def test_two_stages_new_path_then_pages(repo):
    # коммит 1: только исключение — старая страница с чужим номером ещё под ним не в HEAD
    write(repo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html"]))
    git(repo, "add", ".pd-gate.json")
    r = run(repo)
    assert r.returncode == 0, r.stderr
    assert "следующий коммит откажет" in r.stderr and "docs/index.html" in r.stderr  # молча не пропускает
    git(repo, "commit", "-qm", "исключение")
    # коммит 2: страница без чужого номера — проходит
    write(repo, "docs/index.html", f"<p>{CLUB}</p>")
    git(repo, "add", "docs/index.html")
    assert run(repo).returncode == 0


def test_new_path_with_foreign_number_fails_next_commit(repo):
    write(repo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html"]))
    git(repo, "add", ".pd-gate.json")
    git(repo, "commit", "-qm", "исключение")
    write(repo, "docs/kids/index.html", f"<p>{CLUB} ещё</p>")  # любой следующий коммит
    git(repo, "add", "docs/kids/index.html")
    r = run(repo)
    assert r.returncode == 1 and "docs/index.html" in r.stderr


def test_working_copy_is_strict_on_same_state(repo):
    write(repo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html"]))
    git(repo, "add", ".pd-gate.json")
    assert run(repo).returncode == 0          # коммит пропускает с предупреждением
    assert run(repo, staged=False).returncode == 1  # проверка перед выпуском — отказ


def test_no_gate_in_head_fails(repo):
    git(repo, "rm", "-q", ".pd-gate.json")
    git(repo, "commit", "-qm", "без исключений")
    write(repo, ".pd-gate.json", gate(["docs/kids/index.html"]))
    git(repo, "add", ".pd-gate.json")
    r = run(repo)
    assert r.returncode == 1 and "из HEAD" in r.stderr


# --- Проверенный номер соседа (Security 25.12 20:19): только с полной отметкой и только на 8 главных ---
NB = "+90 500 000 00 07"  # pd-gate: allow синтетика теста, не номер
NB_NEAR = "+90 500 000 00 08"  # pd-gate: allow синтетика теста — отличается от NB на одну цифру
OLD_NB = "+90 500 000 00 09"  # pd-gate: allow синтетика теста — «прежний номер» второго соседа
MARK = {"date": "2026-12-25", "source": "Google Places", "by": "Hub", "number": NB}


@pytest.fixture
def nrepo(tmp_path):
    r = tmp_path / "n"
    (r / "src").mkdir(parents=True)
    shutil.copy(SRC, r / "src" / "check_phones.py")
    git(r, "init", "-q")
    git(r, "config", "user.email", "t@example.invalid")  # pd-gate: allow тестовый адрес RFC 2606, не ПД
    git(r, "config", "user.name", "t")
    (tmp_path / "nohooks").mkdir()
    git(r, "config", "core.hooksPath", str(tmp_path / "nohooks"))
    clubs(r, MARK)
    write(r, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html", "src/clubs_data.json"]))
    write(r, "docs/kids/index.html", f"<p>{CLUB}</p>")
    write(r, "docs/index.html", f"<p>{CLUB} сосед {NB}</p>")
    git(r, "add", "-A")
    git(r, "commit", "-qm", "база")
    return r


def clubs(r, mark, phone=NB):
    c = {"name": "Сосед", "phone": phone}
    if mark is not None:
        c["phone_verified"] = mark
    write(r, "src/clubs_data.json", json.dumps({"clubs": [{"name": "V7 Padel Antalya", "phone": CLUB}, c]}))


def strict(r):
    return run(r, staged=False)


def test_verified_neighbor_on_main_passes(nrepo):
    r = strict(nrepo)
    assert r.returncode == 0, r.stderr


def test_verified_neighbor_on_kids_fails(nrepo):
    write(nrepo, "docs/kids/index.html", f"<p>{CLUB} {NB}</p>")
    r = strict(nrepo)
    assert r.returncode == 1 and "docs/kids/index.html" in r.stderr


def test_neighbor_without_mark_fails(nrepo):
    clubs(nrepo, None)
    r = strict(nrepo)
    assert r.returncode == 1 and "docs/index.html" in r.stderr and "без отметки" in r.stderr


def test_neighbor_without_mark_fails_even_if_not_on_pages(nrepo):
    # номер соседа только в данных, на страницах его нет — всё равно явный отказ (Codex 25.12)
    clubs(nrepo, None)
    write(nrepo, "docs/index.html", f"<p>{CLUB}</p>")
    r = strict(nrepo)
    assert r.returncode == 1 and "без отметки" in r.stderr


def test_own_club_by_exact_name_not_substring(nrepo):
    # запись соседа, где встречается «V7», стоит первой — своим клубом она не становится
    write(nrepo, "src/clubs_data.json", json.dumps({"clubs": [
        {"name": "Сосед рядом с V7", "phone": NB_NEAR},
        {"name": "V7 Padel Antalya", "phone": CLUB}]}))
    write(nrepo, "docs/index.html", f"<p>{CLUB} сосед {NB_NEAR}</p>")
    r = strict(nrepo)
    assert r.returncode == 1 and "без отметки" in r.stderr


def test_own_club_missing_fails(nrepo):
    write(nrepo, "src/clubs_data.json", json.dumps({"clubs": [{"name": "V7 Padel", "phone": CLUB}]}))
    r = strict(nrepo)
    assert r.returncode == 1 and "ровно одна запись" in r.stderr


def test_incomplete_mark_fails(nrepo):
    clubs(nrepo, {k: v for k, v in MARK.items() if k != "by"})
    r = strict(nrepo)
    assert r.returncode == 1 and "неполная" in r.stderr


def test_mark_number_mismatch_fails(nrepo):
    clubs(nrepo, MARK, phone=NB_NEAR)  # phone сменили, отметку — нет
    write(nrepo, "docs/index.html", f"<p>{CLUB} сосед {NB_NEAR}</p>")
    r = strict(nrepo)
    assert r.returncode == 1 and "не совпадает" in r.stderr


def test_old_other_neighbor_number_on_main_fails(nrepo):
    write(nrepo, "docs/index.html", f"<p>{CLUB} сосед {NB} второй {OLD_NB}</p>")
    r = strict(nrepo)
    assert r.returncode == 1 and "docs/index.html" in r.stderr


def test_one_digit_off_neighbor_fails(nrepo):
    write(nrepo, "docs/index.html", f"<p>{CLUB} сосед {NB_NEAR}</p>")
    r = strict(nrepo)
    assert r.returncode == 1


def test_staged_uses_same_rules(nrepo):
    write(nrepo, "docs/kids/index.html", f"<p>{CLUB} {NB}</p>")
    git(nrepo, "add", "docs/kids/index.html")
    assert run(nrepo).returncode == 1


# Security 25.12: номер соседа — на 4 страницах Lara и 6 страницах обзора клубов, пути точно
LARA = "docs/ru/padel-lara-antalya/index.html"


def test_neighbor_on_lara_page_passes(nrepo):
    write(nrepo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html", "src/clubs_data.json", LARA]))
    write(nrepo, LARA, f"<p>{CLUB} {NB}</p>")
    git(nrepo, "add", "-A")
    r = strict(nrepo)
    assert r.returncode == 0, r.stderr
    assert "файлов 4" in r.stdout  # страница Lara действительно проверена


def test_third_number_on_lara_page_fails(nrepo):
    write(nrepo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html", "src/clubs_data.json", LARA]))
    write(nrepo, LARA, f"<p>{CLUB} {NB} {NB_NEAR}</p>")
    git(nrepo, "add", "-A")
    r = strict(nrepo)
    assert r.returncode == 1 and LARA in r.stderr


def test_neighbor_paths_exact_no_glob():
    sys.path.insert(0, str(SRC.parent))
    import check_phones
    extra = [p for p in check_phones.NEIGHBOR_PATHS if "lara" in p or "best-padel" in p]
    assert len(extra) == 16 and all("*" not in p and "?" not in p for p in extra)   # +4 es/fr (Security 31.12), +2 de/pl (Security 02.01)
    assert "docs/kids-padel-antalya/index.html" not in check_phones.NEIGHBOR_PATHS
    # пятая страница es — номер соседа не разрешён (Security 31.12)
    assert "docs/es/padel-court-prices-antalya/index.html" not in check_phones.NEIGHBOR_PATHS
    assert "docs/de/padel-belek/index.html" not in check_phones.NEIGHBOR_PATHS
    assert not [p for p in check_phones.NEIGHBOR_PATHS if p.startswith(("docs/es/", "docs/fr/", "docs/de/", "docs/pl/")) and p.count("/") == 3
                and not p.endswith(("padel-lara-antalya/index.html", "best-padel-antalya/index.html"))]


def test_neighbor_on_fifth_es_page_fails(nrepo):
    """Security 31.12: номер Lara на es/fr только на 4 страницах; на любой другой es — отказ."""
    other = "docs/es/padel-court-prices-antalya/index.html"
    write(nrepo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html", "src/clubs_data.json", other]))
    write(nrepo, other, f"<p>{CLUB} {NB}</p>")
    git(nrepo, "add", "-A")
    r = strict(nrepo)
    assert r.returncode == 1 and other in r.stderr


@pytest.mark.parametrize("other", ["docs/de/padel-belek/index.html", "docs/pl/padel-kemer/index.html"])
def test_neighbor_on_other_de_pl_page_fails(nrepo, other):
    """Security 02.01 10:15: номер Lara на de/pl только на padel-lara-antalya; на другой странице de/pl — отказ."""
    write(nrepo, ".pd-gate.json", gate(["docs/kids/index.html", "docs/index.html", "src/clubs_data.json", other]))
    write(nrepo, other, f"<p>{CLUB} {NB}</p>")
    git(nrepo, "add", "-A")
    r = strict(nrepo)
    assert r.returncode == 1 and other in r.stderr
