"""Read the bundled Battery Notes catalog without network or HA dependencies."""

import hashlib
import json
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypedDict

DATA = Path(__file__).with_name("catalog_data")
MAX_BYTES = 2_000_000
MAX_QUANTITY = 64
METHODS = {"exact", "startswith", "endswith", "contains"}
SPECIAL = {"manual", "solar", "irreplaceable", "sealed 10-year"}


class Parts(TypedDict):
    """Values that can be resolved or overridden independently."""

    battery_type: str | None
    battery_quantity: int | None


def unknown_parts() -> Parts:
    return {"battery_type": None, "battery_quantity": None}


@dataclass(frozen=True, slots=True)
class Match:
    battery_type: str | None = None
    battery_quantity: int | None = None
    ambiguous: bool = False

    def parts(self) -> Parts:
        return {"battery_type": self.battery_type, "battery_quantity": self.battery_quantity}


@dataclass(frozen=True, slots=True)
class Entry:
    model: str
    model_id: str | None
    hw_version: str | None
    method: str
    match: Match

    def matches(self, model: str, model_id: str | None, hw_version: str | None) -> bool:
        if self.model_id is not None and self.model_id != model_id:
            return False
        if self.hw_version is not None and self.hw_version != hw_version:
            return False
        match self.method:
            case "startswith":
                return model.startswith(self.model)
            case "endswith":
                return model.endswith(self.model)
            case "contains":
                return self.model in model
            case _:
                return model == self.model


Catalog = Mapping[str, tuple[Entry, ...]]


def bounded_json(path: Path) -> Any:
    with path.open("rb") as resource:
        content = resource.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError(f"Oversized catalog resource: {path.name}")
    return json.loads(content)


def text_field(data: Any, key: str, *, optional: bool = False) -> str | None:
    value = data.get(key)
    if optional and (value is None or value == ""):
        return None
    if not isinstance(value, str) or not value.strip() or len(value) > 160:
        raise ValueError(f"Invalid catalog field: {key}")
    return value


def schema_contract(schema: Any) -> Any:
    """Compare schema assertions without dereferencing any external schema."""
    if isinstance(schema, dict):
        if "$ref" in schema or "$dynamicRef" in schema:
            raise ValueError("Catalog schema references are not supported")
        return {
            key: schema_contract(value)
            for key, value in schema.items()
            if key not in {"description", "title", "$id"}
        }
    if isinstance(schema, list):
        return [schema_contract(item) for item in schema]
    return schema


def load_catalog(path: Path = DATA) -> Catalog:
    schema = bounded_json(path / "schema.json")
    contract = json.dumps(schema_contract(schema), sort_keys=True, separators=(",", ":"))
    fingerprint = hashlib.sha256(contract.encode()).hexdigest()
    if fingerprint != "6f3587123377ce0ecbf0f1c2562aac3e3f19f8e2f2f7de187a9bfaaa2b071143":
        raise ValueError("Unsupported catalog schema assertions")
    data = bounded_json(path / "library.json")
    if (
        not isinstance(data, dict)
        or type(data.get("version")) is not int
        or data["version"] != 1
        or not isinstance(data.get("$schema"), str)
        or not isinstance(data.get("devices"), list)
    ):
        raise ValueError("Unsupported catalog data")
    grouped: dict[str, list[Entry]] = defaultdict(list)
    for row in data["devices"]:
        if not isinstance(row, dict):
            raise ValueError("Catalog device must be an object")
        manufacturer = text_field(row, "manufacturer")
        model = text_field(row, "model")
        model_id = text_field(row, "model_id", optional=True)
        hw_version = text_field(row, "hw_version", optional=True)
        battery_type = text_field(row, "battery_type")
        method = row.get("model_match_method", "exact")
        quantity = row.get("battery_quantity", 1)
        if (
            not manufacturer
            or not model
            or not battery_type
            or not isinstance(method, str)
            or method not in METHODS
            or method == "exact"
            and "model_match_method" in row
            or type(quantity) is not int
            or not 1 <= quantity <= MAX_QUANTITY
            or "battery_quantity" in row
            and quantity == 1
        ):
            raise ValueError("Invalid catalog device")
        kind = battery_type.casefold()
        # Descriptors and alternatives do not establish a replaceable cell count.
        if kind == "manual" or " / " in kind or "+" in kind:
            parts = Match(ambiguous=True)
        elif kind in SPECIAL or "rechargeable" in kind:
            parts = Match(battery_type)
        else:
            parts = Match(battery_type, quantity)
        grouped[manufacturer.casefold()].append(
            Entry(
                model.casefold(),
                model_id.casefold() if model_id else None,
                hw_version.casefold() if hw_version else None,
                method,
                parts,
            )
        )
    return {name: tuple(entries) for name, entries in grouped.items()}


def lookup(
    catalog: Catalog,
    manufacturer: str | None,
    model: str | None,
    model_id: str | None = None,
    hw_version: str | None = None,
) -> Match:
    if not manufacturer or not model:
        return Match()
    identifiers = (
        model_id.casefold() if model_id else None,
        hw_version.casefold() if hw_version else None,
    )
    matched = [
        entry
        for entry in catalog.get(manufacturer.casefold(), ())
        if entry.matches(model.casefold(), *identifiers)
    ]
    if not matched:
        return Match()

    # Prefer more verified qualifiers, then exact over partial. Equally
    # specific conflicting records remain unconfirmed, regardless of file order.
    def rank(entry: Entry) -> tuple[int, bool]:
        return int(entry.model_id is not None) + int(
            entry.hw_version is not None
        ), entry.method == "exact"

    strongest = max(map(rank, matched))
    values = {entry.match for entry in matched if rank(entry) == strongest}
    return values.pop() if len(values) == 1 else Match(ambiguous=True)
