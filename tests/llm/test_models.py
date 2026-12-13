from __future__ import annotations

from importlib.metadata import EntryPoint
import sys
from typing import TYPE_CHECKING

import pytest

from fai_core import ENTRY_POINT_GROUP, Model, discover

if TYPE_CHECKING:
    from pathlib import Path


def test_model_provider_must_be_a_provider_class() -> None:
    with pytest.raises(TypeError, match="provider must be a ModelProvider"):

        class Bad(Model):
            name = "bad"
            provider = str  # type: ignore[assignment]


def test_model_of_an_unregistered_provider_fails_discovery(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "stray.py").write_text(
        "from fai_core import Model, ModelProvider\n"
        "class Stray(ModelProvider):\n    name = 'stray'\n"
        "class Lost(Model):\n    name = 'lost'\n    provider = Stray\n"
    )
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "stray", raising=False)
    entry = EntryPoint("lost", "stray:Lost", ENTRY_POINT_GROUP)
    with pytest.raises(ValueError, match="provider 'stray' is not registered"):
        discover(entry_points=[entry])
