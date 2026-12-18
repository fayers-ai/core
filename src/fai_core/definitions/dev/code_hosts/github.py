"""The GitHub code host."""

from fai_core import CodeHost


class GitHub(CodeHost):
    """The GitHub code host."""

    hostnames = ("github.com",)
    api_url = "https://api.github.com"
