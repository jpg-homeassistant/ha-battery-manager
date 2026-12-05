"""Run the custom integration from an isolated test configuration."""

from pathlib import Path
from shutil import copytree

import pytest


@pytest.fixture
def custom_integrations_enabled() -> bool:
    return True


@pytest.fixture
def hass_config_dir(tmp_path: Path) -> str:
    root = Path(__file__).resolve().parents[1]
    copytree(root / "custom_components", tmp_path / "custom_components")
    return str(tmp_path)
