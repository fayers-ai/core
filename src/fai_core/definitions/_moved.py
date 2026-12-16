"""Keep the old module paths of the moved definitions importable.

Definitions moved into the `ai`, `dev`, `host` and `signal` folders. The finder below keeps
the old module paths, such as `fai_core.definitions.models.levels`, importing the moved module.
Importing this module installs the finder.
"""

from __future__ import annotations

import importlib
import importlib.abc
import importlib.util
import sys
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence
    from importlib.machinery import ModuleSpec
    from types import ModuleType

_PREFIX = "fai_core.definitions."
_AREAS = {
    "ai": ("frontends", "model_providers", "models"),
    "dev": ("ci", "code_hosts", "code_reviews", "issue_trackers"),
    "host": ("multiplexers", "operating_systems", "terminals"),
    "signal": ("notifiers", "telemetry_backends"),
}
_IDENTITY = ("__name__", "__package__", "__spec__", "__loader__", "__path__")
_MOVED = {folder: f"{_PREFIX}{area}.{folder}" for area, folders in _AREAS.items() for folder in folders}


class _MovedLoader(importlib.abc.Loader):
    """Hand back the module at its new path under the old name."""

    def __init__(self, target: str) -> None:
        self._target = target
        self._saved: dict[str, object] = {}

    def create_module(self, spec: ModuleSpec) -> ModuleType:
        del spec
        module = importlib.import_module(self._target)
        self._saved = {key: vars(module)[key] for key in _IDENTITY if key in vars(module)}
        return module

    def exec_module(self, module: ModuleType) -> None:
        """Undo the renaming that the import system applied to the shared module."""
        vars(module).update(self._saved)
        sys.modules[self._target] = module


class _MovedFinder(importlib.abc.MetaPathFinder):
    def find_spec(
        self,
        fullname: str,
        path: Sequence[str] | None = None,
        target: ModuleType | None = None,
    ) -> ModuleSpec | None:
        del path, target
        if not fullname.startswith(_PREFIX):
            return None
        folder, dot, rest = fullname.removeprefix(_PREFIX).partition(".")
        if folder not in _MOVED:
            return None
        new_name = _MOVED[folder] + dot + rest
        if importlib.util.find_spec(new_name) is None:
            return None
        return importlib.util.spec_from_loader(fullname, _MovedLoader(new_name))


sys.meta_path.insert(0, _MovedFinder())
