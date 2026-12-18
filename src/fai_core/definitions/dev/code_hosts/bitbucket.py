"""The Bitbucket code host."""

from fai_core import CodeHost


class Bitbucket(CodeHost):
    """The Bitbucket code host."""

    hostnames = ("bitbucket.org",)
    api_url = "https://api.bitbucket.org/2.0"
