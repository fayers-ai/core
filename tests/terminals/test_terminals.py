import pytest

from fai_core import Terminal, UnknownDefinitionError, discover, get
from fai_core.definitions.terminals.herdr import Herdr, HerdrApp


def test_discover_returns_every_shipped_terminal() -> None:
    assert {d for d in discover() if issubclass(d, Terminal)} == {Herdr, HerdrApp}


def test_get_returns_the_named_terminal() -> None:
    assert get(Terminal, Herdr.name) is Herdr


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no terminal named 'nope'"):
        get(Terminal, "nope")
