import pytest

from fai_core import CodeHost, UnknownDefinitionError, discover, get
from fai_core.definitions.dev.code_hosts.bitbucket import Bitbucket
from fai_core.definitions.dev.code_hosts.github import GitHub
from fai_core.definitions.dev.code_hosts.gitlab import GitLab


def test_discover_returns_every_shipped_code_host() -> None:
    assert {d for d in discover() if issubclass(d, CodeHost)} == {Bitbucket, GitHub, GitLab}


def test_get_returns_the_named_code_host() -> None:
    assert get(CodeHost, GitHub.name) is GitHub


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no codehost named 'nope'"):
        get(CodeHost, "nope")


def test_every_code_host_resolves_back_from_its_own_name() -> None:
    hosts = [d for d in discover() if issubclass(d, CodeHost)]

    assert len({h.name for h in hosts}) == len(hosts)
    assert all(get(CodeHost, h.name) is h for h in hosts)
