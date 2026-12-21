from __future__ import annotations

from typing import TYPE_CHECKING

from fai_core.definitions.ai.frontends.codex import Codex
from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend

    FrontendLike = Callable[..., type[Frontend]]


def test_every_frontend_other_than_codex_reads_its_whole_rules_file(shipped_frontend: type[Frontend]) -> None:
    if shipped_frontend is Codex:
        return
    assert shipped_frontend.rules_size_limit is None


def test_frontend_like_without_a_rules_size_limit_has_none(frontend_like: FrontendLike) -> None:
    assert frontend_like(Pi).rules_size_limit is None
