"""The herdr terminals."""

from fai_core import Terminal
from fai_core.kinds.host.terminal import TerminalCapability


class Herdr(Terminal):
    """The herdr terminal."""

    capabilities = frozenset({TerminalCapability.MULTIPLEXER})


class HerdrApp(Terminal):
    """The herdr app terminal."""

    capabilities = frozenset({TerminalCapability.MULTIPLEXER})
