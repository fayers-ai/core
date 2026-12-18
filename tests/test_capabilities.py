from __future__ import annotations

from typing import TYPE_CHECKING

import mypy.api
import pytest

from fai_core import (
    ConditionKind,
    Frontend,
    FrontendCapability,
    HookEvent,
    HookName,
    ModelCapability,
    Terminal,
)
from fai_core.capability import Capability

if TYPE_CHECKING:
    from collections.abc import Mapping


class Declared(Frontend):
    name = "declared"
    display_name = "Declared"
    rules_label = "rules"
    capabilities = frozenset({FrontendCapability.SUBAGENTS})


def test_definition_has_its_declared_capabilities() -> None:
    assert Declared.has(FrontendCapability.SUBAGENTS)
    assert not Declared.has(FrontendCapability.HOOKS)


class Extended(Declared):
    name = "extended"
    display_name = "Extended"
    capabilities = frozenset({FrontendCapability.HOOKS})


def test_definition_keeps_its_parents_capabilities() -> None:
    assert Extended.has(FrontendCapability.HOOKS)
    assert Extended.has(FrontendCapability.SUBAGENTS)


FREE_TEXT_CAPABILITY = """
from fai_core import Frontend


class FreeText(Frontend):
    name = "free-text"
    display_name = "Free text"
    rules_label = "rules"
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
            display_name = "Free text"
            rules_label = "rules"
            capabilities = frozenset({"subagents"})  # type: ignore[arg-type]


class WithHooks(Frontend):
    name = "with-hooks"
    display_name = "With hooks"
    rules_label = "rules"

    def parse_event(self, payload: Mapping[str, object]) -> HookEvent:
        return HookEvent(hook_name=HookName.STOP)


def test_frontend_that_parses_events_has_hooks() -> None:
    assert WithHooks.has(FrontendCapability.HOOKS)


class PathScoped(Frontend):
    name = "path-scoped"
    display_name = "Path scoped"
    rules_label = "rules"
    condition_kinds = frozenset({ConditionKind.PATH})


def test_frontend_with_condition_kinds_has_conditional_loading() -> None:
    assert PathScoped.has(FrontendCapability.CONDITIONAL_LOADING)
    assert not Declared.has(FrontendCapability.CONDITIONAL_LOADING)


def test_capability_of_another_kind_is_rejected() -> None:
    with pytest.raises(TypeError, match="thinking"):

        class WrongKind(Frontend):
            name = "wrong-kind"
            display_name = "Wrong kind"
            rules_label = "rules"
            capabilities = frozenset({ModelCapability.THINKING})

    with pytest.raises(TypeError, match="hooks"):

        class WrongTerminal(Terminal):
            capabilities = frozenset({FrontendCapability.HOOKS})


def test_capability_enums_share_a_base() -> None:
    assert issubclass(FrontendCapability, Capability)
    assert issubclass(ModelCapability, Capability)
