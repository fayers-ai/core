"""The terminal kind."""

from fai_core.capability import Capability
from fai_core.definition import Definition, DerivedName


class TerminalCapability(Capability):
    """One behaviour a terminal supports."""

    MULTIPLEXER = "multiplexer"


class Terminal(DerivedName, Definition):
    """A terminal that agents run in."""

    capability_type = TerminalCapability
