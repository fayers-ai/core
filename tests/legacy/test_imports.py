import importlib

import pytest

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


@pytest.mark.parametrize(("old", "new"), MOVED.items())
def test_an_old_module_path_gives_the_module_in_its_area_folder(old: str, new: str) -> None:
    assert importlib.import_module(f"fai_core.definitions.{old}") is importlib.import_module(
        f"fai_core.definitions.{new}"
    )


def test_a_from_import_through_an_old_package_path_works() -> None:
    sonnet = importlib.import_module("fai_core.definitions.models.claude").sonnet

    assert sonnet.__name__ == "fai_core.definitions.ai.models.claude.sonnet"
