"""Prepare and validate an upstream catalog candidate without repository writes."""

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from custom_components.device_battery_manager.battery_catalog import (
    DATA,
    MAX_BYTES,
    bounded_json,
    load_catalog,
    schema_contract,
)

REPOSITORY = "andrew-codechimp/HA-Battery-Notes"
FILES = {
    "library.json": "library/library.json",
    "schema.json": "library/schema.json",
    "LICENSE": "LICENSE",
}


def fetch(url: str) -> bytes:
    with urlopen(url, timeout=20) as response:
        content: bytes = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError("Upstream resource exceeds size limit")
    return content


def summarize(before: Path, after: Path) -> dict[str, int]:
    """Report exact additions and removals, pairing replacements on the same identity."""

    def rows(path: Path) -> Counter[tuple[str, str]]:
        return Counter(
            (
                json.dumps(
                    [
                        row.get(key)
                        for key in (
                            "manufacturer",
                            "model",
                            "model_id",
                            "hw_version",
                            "model_match_method",
                        )
                    ]
                ),
                json.dumps(row, sort_keys=True),
            )
            for row in bounded_json(path)["devices"]
        )

    old, new = rows(before), rows(after)
    removed = Counter[str]()
    added = Counter[str]()
    for (key, _), count in (old - new).items():
        removed[key] += count
    for (key, _), count in (new - old).items():
        added[key] += count
    modified = sum((removed & added).values())
    return {
        "added": sum(added.values()) - modified,
        "removed": sum(removed.values()) - modified,
        "modified": modified,
    }


def prepare(revision: str, output: Path, current: Path = DATA) -> bool:
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Use an immutable upstream commit SHA")
    root = f"https://raw.githubusercontent.com/{REPOSITORY}/{revision}"
    candidate = {name: fetch(f"{root}/{path}") for name, path in FILES.items()}
    if all((current / name).read_bytes() == data for name, data in candidate.items()):
        return False
    if candidate["LICENSE"] != (current / "LICENSE").read_bytes():
        raise ValueError("License notice changed; review attribution before adopting the candidate")
    with TemporaryDirectory() as directory:
        staged = Path(directory)
        for name, data in candidate.items():
            (staged / name).write_bytes(data)
        if schema_contract(bounded_json(staged / "schema.json")) != schema_contract(
            bounded_json(current / "schema.json")
        ):
            raise ValueError("Schema assertions changed; review reader compatibility")
        load_catalog(staged)
        print(json.dumps(summarize(current / "library.json", staged / "library.json")))
    metadata = bounded_json(current / "provenance.json")
    metadata.update(revision=revision, incorporated=datetime.now(UTC).date().isoformat())
    metadata["files"] = {
        name: {"path": FILES[name], "sha256": hashlib.sha256(data).hexdigest()}
        for name, data in candidate.items()
    }
    output.mkdir(parents=True, exist_ok=False)
    for name, data in candidate.items():
        (output / name).write_bytes(data)
    (output / "provenance.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--revision", help="Exact upstream SHA; the default resolves upstream main")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    revision = (
        args.revision
        or json.loads(fetch(f"https://api.github.com/repos/{REPOSITORY}/commits/main"))["sha"]
    )
    print(f"Upstream revision: {revision}")
    if not prepare(revision, args.output):
        print("Catalog data, schema and license unchanged.")


if __name__ == "__main__":
    main()
