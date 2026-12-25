"""В репозитории нет .pyc: иначе auto-commit двигает main и подписи PR сгорают (Hub2 25.12)."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_no_tracked_bytecode():
    files = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split()
    assert not [f for f in files if f.endswith(".pyc") or "__pycache__" in f]


def test_gitignore_covers_bytecode():
    ign = (ROOT / ".gitignore").read_text()
    assert "__pycache__/" in ign and "*.pyc" in ign
