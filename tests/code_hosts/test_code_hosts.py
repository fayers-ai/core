import pytest

from fai_core import CodeHost, CodeHostName, UnknownDefinitionError, discover, get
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


@pytest.mark.parametrize(
    ("host", "hostname", "api_url"),
    [
        (GitHub, "github.com", "https://api.github.com"),
        (GitLab, "gitlab.com", "https://gitlab.com/api/v4"),
        (Bitbucket, "bitbucket.org", "https://api.bitbucket.org/2.0"),
    ],
)
def test_code_host_holds_its_hostname_and_api_url(host: type[CodeHost], hostname: str, api_url: str) -> None:
    assert host.hostnames == (hostname,)
    assert host.api_url == api_url
    assert host.web_url() == f"https://{hostname}"


def test_repo_and_clone_urls_are_built_from_the_web_url() -> None:
    assert GitHub.repo_url("acme", "tool") == "https://github.com/acme/tool"
    assert GitHub.clone_url("acme", "tool") == "https://github.com/acme/tool.git"


@pytest.mark.parametrize(
    "remote",
    [
        "https://github.com/acme/tool.git",
        "ssh://git@github.com/acme/tool.git",
        "git@github.com:acme/tool.git",
    ],
)
def test_owns_remote_matches_standard_and_scp_urls(remote: str) -> None:
    assert GitHub.owns_remote(remote)
    assert not GitLab.owns_remote(remote)


def test_owns_remote_rejects_a_lookalike_host() -> None:
    assert not GitHub.owns_remote("https://github.com.evil.example/acme/tool.git")
    assert not GitHub.owns_remote("git@notgithub.com:acme/tool.git")


def test_code_host_names_match_the_shipped_code_hosts() -> None:
    hosts = {d.name for d in discover() if issubclass(d, CodeHost)}

    assert {n.value for n in CodeHostName} == hosts
