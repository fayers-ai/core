import pytest

from fai_core import CodeHost, UnknownDefinitionError, discover, get
from fai_core.definitions.code_hosts.bitbucket import Bitbucket
from fai_core.definitions.code_hosts.github import GitHub
from fai_core.definitions.code_hosts.gitlab import GitLab


def test_discover_returns_every_shipped_code_host() -> None:
    assert {d for d in discover() if issubclass(d, CodeHost)} == {Bitbucket, GitHub, GitLab}


def test_get_returns_the_named_code_host() -> None:
    assert get(CodeHost, GitHub.name) is GitHub


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no codehost named 'nope'"):
        get(CodeHost, "nope")
