"""Check the external catalogs and their static distribution."""

import json
import re
from collections.abc import Iterable
from pathlib import Path
from unittest import TestCase

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "custom_components/device_battery_manager/www"
PLACEHOLDER = re.compile(r"\{[a-zA-Z][a-zA-Z0-9_]*\}")


def unique(pairs: Iterable[tuple[str, str]]) -> dict[str, str]:
    """Fail before JSON decoding can hide a duplicate message."""
    result: dict[str, str] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate message: {key}")
        result[key] = value
    return result


class TestPanelMessages(TestCase):
    def test_catalogs(self) -> None:
        catalogs: dict[str, dict[str, str]] = {
            path.stem: json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
            for path in (ASSETS / "locales").glob("*.json")
        }
        english = catalogs["en"]
        self.assertIn("es", catalogs)
        plurals = {"count_zero", "count_one", "count_two", "count_few", "count_many"}
        bundle = (ASSETS / "panel.js").read_text(encoding="utf-8")
        for language, messages in catalogs.items():
            with self.subTest(language=language):
                self.assertRegex(language, r"^[a-z]{2,8}(?:-[a-z0-9]{1,8})*$")
                self.assertFalse((english.keys() - messages.keys()) - plurals)
                self.assertFalse((messages.keys() - english.keys()) - plurals)
                self.assertIn("count_other", messages)
                for key, value in messages.items():
                    self.assertIsInstance(value, str)
                    self.assertTrue(value.strip(), key)
                    reference = english.get(key, english["count_other"])
                    self.assertCountEqual(
                        PLACEHOLDER.findall(value), PLACEHOLDER.findall(reference), key
                    )
                self.assertNotIn(messages["ambiguousReading"], bundle)
        for language in ("en", "es"):
            self.assertIn("count_one", catalogs[language])
