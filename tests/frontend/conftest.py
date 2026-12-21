from __future__ import annotations

import itertools
from typing import TYPE_CHECKING, Any, cast

import pytest

from fai_core import Frontend, discover

if TYPE_CHECKING:
    from collections.abc import Callable

_SHIPPED = sorted((cls for cls in discover() if issubclass(cls, Frontend)), key=lambda cls: cls.name)
_counter = itertools.count(1)


def _class_body(like: type[Frontend]) -> dict[str, Any]:
    return {key: value for key, value in vars(like).items() if not key.startswith("__") and key != "_abc_impl"}


def _derived_capabilities(body: dict[str, Any]) -> frozenset[Any]:
    probe = cast(
        "type[Frontend]",
        type("Probe", (Frontend,), {**body, "name": "probe", "capabilities": frozenset(), "code_mode_env": None}),
    )
    return frozenset(probe.capabilities)


@pytest.fixture
def frontend_like() -> Callable[..., type[Frontend]]:
    def build(like: type[Frontend], **overrides: Any) -> type[Frontend]:
        body = _class_body(like)
        number = next(_counter)
        body["name"] = f"{like.name}-like-{number}"
        body["capabilities"] = like.capabilities - _derived_capabilities(body)
        body.update(overrides)
        return type(f"{like.__name__}Like{number}", (Frontend,), body)

    return build


@pytest.fixture(params=_SHIPPED, ids=lambda cls: cls.name)
def shipped_frontend(request: pytest.FixtureRequest) -> type[Frontend]:
    frontend: type[Frontend] = request.param
    return frontend
