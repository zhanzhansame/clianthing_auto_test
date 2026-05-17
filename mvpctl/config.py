from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


ROOT = Path(__file__).resolve().parents[1]


def load_yaml(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file) or {}
    if not isinstance(data, dict):
        raise ValueError(f"YAML root must be a mapping: {path}")
    return data


def resolve_path(value: str | Path) -> Path:
    path = Path(value)
    return path if path.is_absolute() else ROOT / path


def load_project_config() -> dict[str, Any]:
    return {
        "env": load_yaml(ROOT / "configs" / "env.yaml"),
        "app": load_yaml(ROOT / "configs" / "app.yaml"),
        "locator_strategy": load_yaml(ROOT / "configs" / "locator_strategy.yaml"),
    }
