import pytest

from fai_core import Notifier, UnknownDefinitionError, discover, get

SHIPPED = ["herdr", "slack"]


def test_discover_returns_every_shipped_notifier() -> None:
    assert sorted(d.name for d in discover() if issubclass(d, Notifier)) == SHIPPED


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no notifier named 'nope'"):
        get(Notifier, "nope")
