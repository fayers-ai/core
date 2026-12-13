from __future__ import annotations

import importlib
from importlib.metadata import EntryPoint
from typing import TYPE_CHECKING

import pytest

from fai_core import (
    ENTRY_POINT_GROUP,
    TelemetryBackend,
    UnknownDefinitionError,
    discover,
    get,
)

if TYPE_CHECKING:
    from pathlib import Path


def test_discover_returns_posthog_as_telemetry_backend() -> None:
    found = [d for d in discover() if issubclass(d, TelemetryBackend)]
    assert [d.name for d in found] == ["posthog"]


def test_unknown_backend_is_reported() -> None:
    with pytest.raises(UnknownDefinitionError, match="nope"):
        get(TelemetryBackend, "nope")


def test_overlay_backend_is_discovered(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    (tmp_path / "overlay_t.py").write_text(
        "from fai_core import TelemetryBackend\nclass Private(TelemetryBackend):\n    name = 'private'\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    importlib.invalidate_caches()
    ep = EntryPoint("private", "overlay_t:Private", ENTRY_POINT_GROUP)
    found = discover(entry_points=[ep])
    assert "private" in [d.name for d in found if issubclass(d, TelemetryBackend)]
