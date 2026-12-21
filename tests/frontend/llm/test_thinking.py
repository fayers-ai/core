from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import FrontendCapability, Model, ModelTrait
from fai_core.definitions.ai.frontends.pi import Pi
from fai_core.definitions.ai.models.claude.haiku.v5_5 import ClaudeHaiku55

if TYPE_CHECKING:
    from fai_core import Frontend


def test_thinking_control_is_a_capability_looked_up_by_its_value() -> None:
    assert FrontendCapability("thinking-control") is FrontendCapability.THINKING_CONTROL


def test_only_pi_has_thinking_control(shipped_frontend: type[Frontend]) -> None:
    assert (FrontendCapability.THINKING_CONTROL in shipped_frontend.capabilities) is (shipped_frontend is Pi)


def test_thinking_off_is_a_trait_looked_up_by_its_value() -> None:
    assert ModelTrait("thinking-off") is ModelTrait.THINKING_OFF


def test_haiku_runs_with_thinking_off() -> None:
    assert ClaudeHaiku55.thinking_off() is True


def test_a_model_without_the_thinking_off_trait_does_not_run_with_thinking_off() -> None:
    class FastOnly(Model):
        name = "fast-only"
        traits = frozenset({ModelTrait.FAST})

    class NoTraits(Model):
        name = "no-traits"

    assert FastOnly.thinking_off() is False
    assert NoTraits.thinking_off() is False


def test_a_child_model_inherits_thinking_off_from_its_parent() -> None:
    class Child(ClaudeHaiku55):
        version = "9.9"

    assert Child.thinking_off() is True
