"""Check the repository foundation contract."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_required_documents() -> None:
    for name in ("AGENTS.md", "LICENSE", "README.md", "docs/SPECIFICATION.md", "docs/TESTING.md"):
        assert (ROOT / name).is_file(), name


def test_license_holder() -> None:
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    assert "Copyright (c) 2026 Juan Pedro González Gutiérrez" in license_text
    assert "MIT License" in license_text
