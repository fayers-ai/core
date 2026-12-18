"""The code host kind."""

from enum import StrEnum, auto
from typing import ClassVar
from urllib.parse import urlparse

from fai_core.definition import Definition, KebabName


class CodeHostName(StrEnum):
    """The name of each shipped code host, as `CodeHost.name` gives it."""

    BITBUCKET = auto()
    GITHUB = auto()
    GITLAB = auto()


class CodeHost(KebabName, Definition):
    """A host for code repositories."""

    hostnames: ClassVar[tuple[str, ...]]
    api_url: ClassVar[str]

    @classmethod
    def _derived_name(cls) -> str:
        """Return the lowercased class name, so `GitHub` is one word."""
        return cls.__name__.lower()

    @classmethod
    def web_url(cls) -> str:
        """Return the site URL, built from the first hostname."""
        return f"https://{cls.hostnames[0]}"

    @classmethod
    def repo_url(cls, owner: str, repo: str) -> str:
        """Return the web URL of a repo."""
        return f"{cls.web_url()}/{owner}/{repo}"

    @classmethod
    def clone_url(cls, owner: str, repo: str) -> str:
        """Return the HTTPS clone URL of a repo."""
        return f"{cls.repo_url(owner, repo)}.git"

    @classmethod
    def owns_remote(cls, remote: str) -> bool:
        """Return whether a git remote URL, standard or scp-like, points at one of the hostnames exactly."""
        if "://" in remote:
            return urlparse(remote).hostname in cls.hostnames
        return remote.split("@", 1)[-1].split(":", 1)[0] in cls.hostnames
