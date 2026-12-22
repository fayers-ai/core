import pytest

from fai_core import FrontendCapability


def test_the_cross_provider_delegates_capability_no_longer_exists() -> None:
    with pytest.raises(ValueError, match="cross-provider-delegates"):
        FrontendCapability("cross-provider-delegates")
