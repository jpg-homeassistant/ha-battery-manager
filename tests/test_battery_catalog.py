"""Verify offline catalog ingestion and release preparation."""

import hashlib
import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from custom_components.device_battery_manager.battery_catalog import (
    DATA,
    Match,
    load_catalog,
    lookup,
)
from scripts import catalog_update


class CatalogTests(TestCase):
    def setUp(self) -> None:
        from tempfile import TemporaryDirectory

        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.data = self.root / "current"
        self.data.mkdir()
        self.schema = (DATA / "schema.json").read_bytes()
        (self.data / "schema.json").write_bytes(self.schema)
        for name in ("LICENSE", "provenance.json"):
            (self.data / name).write_bytes((DATA / name).read_bytes())

    def library(self, *rows: dict[str, str | int]) -> bytes:
        return json.dumps({"$schema": "./schema.json", "version": 1, "devices": rows}).encode()

    def test_exact_published_provenance(self) -> None:
        metadata = json.loads((DATA / "provenance.json").read_bytes())
        self.assertEqual(metadata["schema_version"], 1)
        for name in metadata["files"]:
            self.assertEqual(
                hashlib.sha256((DATA / name).read_bytes()).hexdigest(),
                metadata["files"][name]["sha256"],
            )
        self.assertGreater(sum(map(len, load_catalog().values())), 1000)

    def test_qualifiers_partials_and_ambiguity(self) -> None:
        base: dict[str, str | int] = {
            "manufacturer": "Maker",
            "model": "Window",
            "battery_type": "AA",
        }
        (self.data / "library.json").write_bytes(
            self.library(
                base,
                base,
                {**base, "model_id": "mw1", "battery_type": "AAA", "battery_quantity": 2},
                {**base, "model_id": "mw1", "hw_version": "Rev B", "battery_type": "CR2032"},
                {**base, "model": "Sense", "model_match_method": "startswith"},
                {**base, "model": "Tag", "model_match_method": "endswith"},
                {
                    **base,
                    "model": "Door",
                    "model_match_method": "contains",
                    "battery_type": "MANUAL",
                },
                {**base, "model": "Powered", "battery_type": "USB-C Rechargeable"},
                {**base, "model": "Conflict", "battery_type": "CR2032"},
                {**base, "model": "Conflict", "battery_type": "CR2450"},
            )
        )
        catalog = load_catalog(self.data)
        self.assertEqual(lookup(catalog, "maker", "WINDOW"), Match("AA", 1))
        self.assertEqual(lookup(catalog, "maker", "WINDOW", "mw1"), Match("AAA", 2))
        self.assertEqual(lookup(catalog, "maker", "WINDOW", "mw1", "rev b"), Match("CR2032", 1))
        self.assertEqual(lookup(catalog, "maker", "WINDOW", "other", "rev b"), Match("AA", 1))
        self.assertEqual(lookup(catalog, "maker", "Sense 2"), Match("AA", 1))
        self.assertEqual(lookup(catalog, "maker", "A Tag"), Match("AA", 1))
        self.assertEqual(lookup(catalog, "maker", "Front Door B"), Match(ambiguous=True))
        self.assertEqual(lookup(catalog, "maker", "Powered"), Match("USB-C Rechargeable"))
        self.assertEqual(lookup(catalog, "maker", "Conflict"), Match(ambiguous=True))
        self.assertEqual(lookup(catalog, "maker", None), Match())

    def test_absent_invalid_and_remote_schema(self) -> None:
        with self.assertRaises(FileNotFoundError):
            load_catalog(self.data)
        path = self.data / "library.json"
        path.write_bytes(b"not-json")
        with self.assertRaises(ValueError):
            load_catalog(self.data)
        path.write_bytes(
            self.library(
                {"manufacturer": "M", "model": "X", "battery_type": "AA", "battery_quantity": 1}
            )
        )
        with self.assertRaises(ValueError):
            load_catalog(self.data)
        (self.data / "schema.json").write_bytes(b'{"$ref":"https://example.invalid/schema"}')
        with self.assertRaisesRegex(ValueError, "references"):
            load_catalog(self.data)

    def test_prepared_updates_are_bounded_and_revision_consistent(self) -> None:
        row: dict[str, str | int] = {
            "manufacturer": "Maker",
            "model": "Window",
            "battery_type": "AA",
        }
        original = self.library(row)
        (self.data / "library.json").write_bytes(original)
        desired = self.library({**row, "battery_type": "AAA"})
        schema = json.loads(self.schema)
        schema["description"] = "Updated description"
        compatible = json.dumps(schema).encode()
        revision = "a" * 40
        license_data = (self.data / "LICENSE").read_bytes()
        for index, (data, definition) in enumerate(
            (
                (original, self.schema),
                (desired, self.schema),
                (original, compatible),
                (desired, compatible),
            )
        ):
            output = self.root / f"candidate-{index}"
            with patch.object(
                catalog_update, "fetch", side_effect=[data, definition, license_data]
            ) as fetch:
                self.assertEqual(catalog_update.prepare(revision, output, self.data), index != 0)
                self.assertTrue(all(revision in call.args[0] for call in fetch.call_args_list))
            self.assertEqual(output.exists(), index != 0)
            if index:
                self.assertEqual((output / "LICENSE").read_bytes(), license_data)
                self.assertEqual(
                    json.loads((output / "provenance.json").read_bytes())["revision"], revision
                )
        schema["required"].append("new_required_field")
        with (
            patch.object(
                catalog_update,
                "fetch",
                side_effect=[
                    desired,
                    json.dumps(schema).encode(),
                    license_data,
                ],
            ),
            self.assertRaisesRegex(ValueError, "assertions changed"),
        ):
            catalog_update.prepare(revision, self.root / "rejected", self.data)
        self.assertFalse((self.root / "rejected").exists())
