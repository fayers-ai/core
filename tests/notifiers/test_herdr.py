import pytest

from fai_core import Notifier, UnknownDefinitionError, discover, get
from fai_core.definitions.signal.notifiers.herdr import Herdr


def test_discover_returns_every_shipped_notifier() -> None:
    assert {d for d in discover() if issubclass(d, Notifier)} == {Herdr}


def test_get_returns_the_named_notifier() -> None:
    assert get(Notifier, Herdr.name) is Herdr


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no notifier named 'nope'"):
        get(Notifier, "nope")
