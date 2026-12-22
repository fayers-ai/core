import importlib
import sys

import pytest

from fai_core import discover
from fai_core.definitions.ai.frontends.claude_code import ClaudeCode
from fai_core.definitions.ai.frontends.pi import Pi

MOVED = {
    "frontends.claude_code": "ai.frontends.claude_code",
    "model_providers.anthropic": "ai.model_providers.anthropic",
    "models.claude.sonnet.v5_5": "ai.models.claude.sonnet.v5_5",
    "models.levels": "ai.models.levels",
    "ci.github_actions": "dev.ci.github_actions",
    "code_hosts.github": "dev.code_hosts.github",
    "code_reviews.github": "dev.code_reviews.github",
    "issue_trackers.github_issues": "dev.issue_trackers.github_issues",
    "multiplexers.herdr": "host.multiplexers.herdr",
    "operating_systems.linux": "host.operating_systems.linux",
    "terminals.herdr": "host.terminals.herdr",
    "notifiers.herdr": "signal.notifiers.herdr",
    "telemetry_backends.posthog": "signal.telemetry_backends.posthog",
}


@pytest.mark.parametrize("old", MOVED)
def test_an_old_module_path_fails_to_import(old: str) -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module(f"fai_core.definitions.{old}")


@pytest.mark.parametrize("new", MOVED.values())
def test_the_new_area_path_of_a_moved_module_imports(new: str) -> None:
    assert importlib.import_module(f"fai_core.definitions.{new}").__name__ == f"fai_core.definitions.{new}"


def test_importing_definitions_leaves_no_fai_core_finder_on_the_meta_path() -> None:
    importlib.import_module("fai_core.definitions")

    assert not [finder for finder in sys.meta_path if type(finder).__module__.startswith("fai_core")]


def test_the_moved_shim_module_is_gone() -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module("fai_core.definitions._moved")


def test_discover_returns_every_shipped_frontend() -> None:
    found = discover()

    assert {Pi, ClaudeCode} <= set(found)
