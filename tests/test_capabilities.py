from __future__ import annotations

from typing import TYPE_CHECKING

import mypy.api
import pytest

from fai_core import Capability, ConditionKind, Frontend

if TYPE_CHECKING:
    from collections.abc import Mapping


class Declared(Frontend):
    name = "declared"
    capabilities = frozenset({Capability.SUBAGENTS})


def test_definition_has_its_declared_capabilities() -> None:
    assert Declared.has(Capability.SUBAGENTS)
    assert not Declared.has(Capability.HOOKS)


class Extended(Declared):
    name = "extended"
    capabilities = frozenset({Capability.HOOKS})


def test_definition_keeps_its_parents_capabilities() -> None:
    assert Extended.has(Capability.HOOKS)
    assert Extended.has(Capability.SUBAGENTS)


FREE_TEXT_CAPABILITY = """
from fai_core import Frontend


class FreeText(Frontend):
    name = "free-text"
    capabilities = frozenset({"subagents"})
"""


def test_free_text_capability_fails_type_check() -> None:
    report, _, status = mypy.api.run(["--strict", "-c", FREE_TEXT_CAPABILITY])
    assert status == 1, report
    assert "Capability" in report


def test_free_text_capability_is_rejected() -> None:
    with pytest.raises(TypeError, match="subagents"):

        class FreeText(Frontend):
            name = "free-text"
            capabilities = frozenset({"subagents"})  # type: ignore[arg-type]


class WithHooks(Frontend):
    name = "with-hooks"

    def parse_event(self, payload: Mapping[str, object]) -> Mapping[str, object]:
        return payload


def test_frontend_that_parses_events_has_hooks() -> None:
    assert WithHooks.has(Capability.HOOKS)


class PathScoped(Frontend):
    name = "path-scoped"
    condition_kinds = frozenset({ConditionKind.PATH})


def test_frontend_with_condition_kinds_has_conditional_loading() -> None:
    assert PathScoped.has(Capability.CONDITIONAL_LOADING)
    assert not Declared.has(Capability.CONDITIONAL_LOADING)
