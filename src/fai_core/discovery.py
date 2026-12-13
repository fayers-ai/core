"""Find every registered definition."""

from __future__ import annotations

import importlib
from importlib import metadata
import inspect
import pkgutil
from typing import TYPE_CHECKING, TypeGuard

from fai_core.definition import Definition
from fai_core.kinds import Model

if TYPE_CHECKING:
    from collections.abc import Iterable
    from importlib.metadata import EntryPoint

ENTRY_POINT_GROUP = "fai.definitions"
CORE_PACKAGE = "fai_core.definitions"


def _is_definition(cls: object) -> TypeGuard[type[Definition]]:
    """Tell whether `cls` is a definition that declares its own `name`.

    Core scanning and overlay loading both use this check. A subclass that only
    inherits a name does not count, so every registered class states its name.

    Returns:
        Whether `cls` is such a definition.
    """
    return inspect.isclass(cls) and issubclass(cls, Definition) and "name" in vars(cls)


def _core_definitions(package: str) -> dict[str, type[Definition]]:
    root = importlib.import_module(package)
    found: dict[str, type[Definition]] = {}
    for info in pkgutil.walk_packages(root.__path__, f"{package}."):
        module = importlib.import_module(info.name)
        for _, cls in inspect.getmembers(module, inspect.isclass):
            if _is_definition(cls) and cls.__module__ == module.__name__:
                if cls.name in found:
                    raise ValueError(f"core defines {cls.name!r} twice")
                found[cls.name] = cls
    return found


def _load_overlay(entry_point: EntryPoint) -> type[Definition]:
    loaded = entry_point.load()
    if not _is_definition(loaded):
        raise TypeError(f"entry point {entry_point.name!r} must be a Definition class with a name, got {loaded!r}")
    return loaded


def discover(
    *,
    core_package: str = CORE_PACKAGE,
    entry_points: Iterable[EntryPoint] | None = None,
) -> tuple[type[Definition], ...]:
    """Return every registered definition, one per name.

    The result does not depend on entry point order. Two overlays that register one
    name raise `ValueError` (the same class listed twice is fine), and the result is
    sorted by name. An overlay that reuses a core name must subclass the core class
    and then replaces it. Each class must declare its own `name`.

    Raises:
        ValueError: A name clashes, or an overlay does not subclass core.
        TypeError: An entry point is not a named definition class.
    """
    if entry_points is None:
        entry_points = metadata.entry_points(group=ENTRY_POINT_GROUP)
    overlays: dict[str, type[Definition]] = {}
    for entry_point in entry_points:
        cls = _load_overlay(entry_point)
        if cls.name in overlays and overlays[cls.name] is not cls:
            raise ValueError(f"two overlays register {cls.name!r}")
        overlays[cls.name] = cls
    result = _core_definitions(core_package)
    for name, cls in overlays.items():
        core = result.get(name)
        if core is not None and not issubclass(cls, core):
            raise ValueError(
                f"overlay {cls.__name__} registers {name!r} but does not subclass the core definition {core.__name__}"
            )
        result[name] = cls
    _check_model_providers(result)
    return tuple(result[name] for name in sorted(result))


def _check_model_providers(result: dict[str, type[Definition]]) -> None:
    for cls in result.values():
        if not issubclass(cls, Model):
            continue
        provider = getattr(cls, "provider", None)
        if provider is None:
            raise ValueError(f"{cls.__name__} declares no provider")
        if result.get(provider.name) is not provider:
            raise ValueError(f"{cls.__name__} provider {provider.name!r} is not registered")


class UnknownDefinitionError(LookupError):
    """No definition of the requested kind has the requested name."""


def get[T: Definition](kind: type[T], name: str) -> type[T]:
    """Return the definition of `kind` called `name`.

    Raises:
        UnknownDefinitionError: No such definition is registered.
    """
    for definition in discover():
        if issubclass(definition, kind) and definition.name == name:
            return definition
    msg = f"no {kind.__name__.lower()} named {name!r}"
    raise UnknownDefinitionError(msg)
