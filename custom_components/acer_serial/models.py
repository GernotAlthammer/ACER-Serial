"""Projector model definitions, loaded from JSON files.

New models only need a new JSON file, no code changes. This module has no
Home Assistant dependency.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from pathlib import Path
import re

_LOGGER = logging.getLogger(__name__)

BUILTIN_DIR = Path(__file__).parent / "models"
_ID = re.compile(r"^[a-z0-9_]+$")


@dataclass(frozen=True)
class Command:
    """One serial command."""

    key: str
    name: str
    code: bytes
    icon: str | None = None


@dataclass(frozen=True)
class StateQuery:
    """Optional query for the power state."""

    code: bytes
    on: str
    off: str


@dataclass(frozen=True)
class Model:
    """A projector model."""

    model_id: str
    manufacturer: str
    name: str
    serial: dict
    commands: dict[str, Command]
    power_on: str | None
    power_off: str | None
    state_query: StateQuery | None

    @property
    def label(self) -> str:
        """Return the display name."""
        return f"{self.manufacturer} {self.name}"


def _encode(entry: dict) -> bytes:
    """Return the bytes for "code" (ASCII) or "hex"."""
    if ("code" in entry) == ("hex" in entry):
        raise ValueError("exactly one of 'code' or 'hex' is required")
    data = bytes.fromhex(entry["hex"]) if "hex" in entry else entry["code"].encode("ascii")
    if not data:
        raise ValueError("empty command")
    return data


def load_model(path: Path) -> Model:
    """Load and validate one model file."""
    raw = json.loads(path.read_text(encoding="utf-8"))
    commands = {}
    for key, entry in raw["commands"].items():
        if not _ID.match(key):
            raise ValueError(f"invalid command id: {key}")
        commands[key] = Command(key, entry["name"], _encode(entry), entry.get("icon"))

    power = raw.get("power", {})
    for ref in power.values():
        if ref not in commands:
            raise ValueError(f"power refers to unknown command: {ref}")

    query = raw.get("state_query")
    return Model(
        model_id=path.stem,
        manufacturer=raw["manufacturer"],
        name=raw["name"],
        serial={"baudrate": 9600, **raw.get("serial", {})},
        commands=commands,
        power_on=power.get("on"),
        power_off=power.get("off"),
        state_query=StateQuery(_encode(query), query["on"], query["off"]) if query else None,
    )


def load_models(user_dir: Path | None = None) -> dict[str, Model]:
    """Load built-in models and user models (same file name overrides)."""
    models: dict[str, Model] = {}
    for directory in (BUILTIN_DIR, user_dir):
        if directory is None or not directory.is_dir():
            continue
        for path in sorted(directory.glob("*.json")):
            try:
                models[path.stem] = load_model(path)
            except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
                _LOGGER.error("Invalid model file %s: %r", path, err)
    return models
