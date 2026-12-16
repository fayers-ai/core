import pytest

from fai_core import CodeReview, UnknownDefinitionError, discover, get
from fai_core.definitions.dev.code_reviews.github import GitHubPullRequests


def test_discover_returns_every_shipped_code_review() -> None:
    assert {d for d in discover() if issubclass(d, CodeReview)} == {GitHubPullRequests}


def test_get_returns_the_named_code_review() -> None:
    assert get(CodeReview, GitHubPullRequests.name) is GitHubPullRequests


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no codereview named 'nope'"):
        get(CodeReview, "nope")
