"""Run foundation development checks using the local virtual environment."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
MIN_PYTHON = (3, 14, 2)


def run(*args: str) -> None:
    subprocess.run(args, cwd=ROOT, check=True)


def module(*args: str) -> None:
    if not PYTHON.is_file():
        raise SystemExit("Run python scripts/dev.py setup first.")
    run(str(PYTHON), "-m", *args)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=["setup", "doctor", "lint", "format", "typing", "test", "coverage", "check", "ci"],
    )
    command = parser.parse_args().command
    if command == "setup":
        if sys.version_info[:2] != MIN_PYTHON[:2] or sys.version_info[:3] < MIN_PYTHON:
            raise SystemExit("Use Python 3.14.2 or newer in the 3.14 series.")
        run(sys.executable, "-m", "venv", str(ROOT / ".venv"))
        module("pip", "install", "-r", "requirements/development.txt")
    elif command == "doctor":
        print(f"Host Python: {sys.version}")
        run(str(PYTHON), "--version")
        module("pip", "check")
    elif command == "lint":
        module("ruff", "check", ".")
        module("ruff", "format", "--check", ".")
    elif command == "format":
        module("ruff", "format", ".")
    elif command == "typing":
        module("mypy", "scripts", "tests")
    elif command == "test":
        module("pytest")
    elif command == "coverage":
        module("pytest", "--cov=scripts", "--cov-report=term-missing")
    else:
        for check in ("doctor", "lint", "typing", "test"):
            run(sys.executable, str(Path(__file__).resolve()), check)


if __name__ == "__main__":
    main()
