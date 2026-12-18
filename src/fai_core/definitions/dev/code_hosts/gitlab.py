"""The GitLab code host."""

from fai_core import CodeHost


class GitLab(CodeHost):
    """The GitLab code host."""

    hostnames = ("gitlab.com",)
    api_url = "https://gitlab.com/api/v4"
