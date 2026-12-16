import pytest

from fai_core import OperatingSystem, UnknownDefinitionError, discover, get
from fai_core.definitions.host.operating_systems.linux import Linux
from fai_core.definitions.host.operating_systems.mac import Mac
from fai_core.definitions.host.operating_systems.windows import Windows
from fai_core.discovery import discover as discover_with


def test_discover_returns_every_shipped_operating_system() -> None:
    found = {d for d in discover() if issubclass(d, OperatingSystem)}
    assert found == {Linux, Mac, Windows}


def test_get_returns_the_named_operating_system() -> None:
    assert get(OperatingSystem, Linux.name) is Linux


def test_get_reports_an_unknown_name() -> None:
    with pytest.raises(UnknownDefinitionError, match="no operatingsystem named 'nope'"):
        get(OperatingSystem, "nope")


def test_windows_is_unsupported_and_the_others_are_supported() -> None:
    assert not Windows.supported
    assert Mac.supported
    assert Linux.supported


def test_an_overlay_operating_system_is_discovered() -> None:
    class Plan9(OperatingSystem):
        pass

    class FakeEntryPoint:
        name = Plan9.name

        def load(self) -> type[OperatingSystem]:
            return Plan9

    found = discover_with(entry_points=[FakeEntryPoint()])  # type: ignore[list-item]
    assert Plan9 in found
