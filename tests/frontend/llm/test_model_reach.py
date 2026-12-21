from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core import Frontend, ModelAuthor, ModelProvider, discover
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.pi import Pi
from fai_core.definitions.ai.model_providers.google import Google
from fai_core.definitions.ai.models.claude.opus.v5_5 import ClaudeOpus55
from fai_core.definitions.ai.models.openai.astra.v6_2 import OpenAIAstra62

if TYPE_CHECKING:
    from collections.abc import Callable


def test_pi_reaches_the_anthropic_and_openai_authors() -> None:
    assert Pi.model_authors() == {ModelAuthor.ANTHROPIC, ModelAuthor.OPENAI}


def test_claude_code_reaches_the_anthropic_author() -> None:
    assert ClaudeCode.model_authors() == {ModelAuthor.ANTHROPIC}


def test_codex_reaches_the_openai_author() -> None:
    assert Codex.model_authors() == {ModelAuthor.OPENAI}


def test_a_frontend_that_states_no_providers_reaches_no_models(frontend_like: Callable[..., type[Frontend]]) -> None:
    unstated = frontend_like(Pi, model_providers=frozenset())

    assert not unstated.reachable_models()
    assert not unstated.model_authors()


def test_claude_code_reaches_claude_models_and_not_openai_ones() -> None:
    models = ClaudeCode.reachable_models()

    assert ClaudeOpus55 in models
    assert OpenAIAstra62 not in models


def test_a_frontend_reaching_only_google_reaches_no_author(frontend_like: Callable[..., type[Frontend]]) -> None:
    google_only = frontend_like(Pi, model_providers=frozenset({Google}))

    assert not google_only.model_authors()


def test_each_shipped_frontend_reaches_only_registered_providers(shipped_frontend: type[Frontend]) -> None:
    registered = {cls for cls in discover() if issubclass(cls, ModelProvider)}

    assert shipped_frontend.model_providers <= registered
