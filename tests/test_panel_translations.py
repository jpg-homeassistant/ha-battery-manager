"""Check that the panel locales share keys and formatting parameters."""

import json
from pathlib import Path
from string import Formatter


def test_panel_translations_match() -> None:
    directory = Path(__file__).resolve().parents[1] / "frontend" / "src"

    def read_catalog(locale: str) -> dict[str, set[str]]:
        raw = json.loads((directory / f"{locale}.json").read_text(encoding="utf-8"))
        result: dict[str, set[str]] = {}
        for key, text in raw.items():
            assert isinstance(text, str) and text.strip()
            result[key] = {field for _, field, _, _ in Formatter().parse(text) if field}
        return result

    english = read_catalog("en")
    assert english["countOne"] == english["countOther"] == {"count"}
    assert read_catalog("es") == english
