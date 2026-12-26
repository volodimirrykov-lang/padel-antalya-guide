"""Скрипты автообновления коммитят с хуками (без --no-verify): ПД, телефоны и суммы проверяет хук (Hub, срок 29.12)."""
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"


def test_refresh_scripts_keep_git_hooks():
    for name in ("refresh_tournaments.sh", "weekly_refresh.sh"):
        lines = [l for l in (SRC / name).read_text(encoding="utf-8").splitlines() if not l.lstrip().startswith("#")]
        assert not any("--no-verify" in l for l in lines), name


def test_refresh_scripts_give_hooks_their_tools():
    # у cron PATH=/usr/bin:/bin: без ~/bin и /usr/local/bin хук пропускает gitleaks и pd-gate
    for name in ("refresh_tournaments.sh", "weekly_refresh.sh"):
        assert 'export PATH="$HOME/bin:/usr/local/bin:$PATH"' in (SRC / name).read_text(encoding="utf-8"), name


def test_refresh_compares_with_head():
    # после отказа хука файлы уже в индексе: git diff без HEAD их не видит, и выкладка тихо не случится (Dev 27.12)
    for name in ("refresh_tournaments.sh", "weekly_refresh.sh"):
        assert "git diff --quiet HEAD -- docs/" in (SRC / name).read_text(encoding="utf-8"), name
