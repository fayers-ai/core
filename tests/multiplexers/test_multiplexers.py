import pytest

from fai_core import Multiplexer, UnknownDefinitionError, discover, get
from fai_core.definitions.host.multiplexers.herdr import Herdr, HerdrApp


def test_discover_returns_every_shipped_multiplexer() -> None:
    assert {d for d in discover() if issubclass(d, Multiplexer)} == {Herdr, HerdrApp}


def test_get_returns_the_named_multiplexer() -> None:
    assert get(Multiplexer, Herdr.name) is Herdr


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no multiplexer named 'nope'"):
        get(Multiplexer, "nope")
