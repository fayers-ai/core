from fai_core import CI, discover, get
from fai_core.definitions.dev.ci.github_actions import GitHubActions


def test_discover_returns_github_actions_as_ci() -> None:
    assert {d for d in discover() if issubclass(d, CI)} == {GitHubActions}
    assert get(CI, GitHubActions.name) is GitHubActions
