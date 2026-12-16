import pytest

from fai_core import IssueTracker, UnknownDefinitionError, discover, get
from fai_core.definitions.dev.issue_trackers.github_issues import GitHubIssues


def test_discover_returns_every_shipped_issue_tracker() -> None:
    assert {d for d in discover() if issubclass(d, IssueTracker)} == {GitHubIssues}


def test_get_returns_the_named_issue_tracker() -> None:
    assert get(IssueTracker, GitHubIssues.name) is GitHubIssues


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no issuetracker named 'nope'"):
        get(IssueTracker, "nope")
