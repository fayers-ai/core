import pytest

from fai_core import FrontendCapability
from fai_core.definitions.ai.frontends.pi import Pi


def test_asking_for_the_cross_provider_capability_warns_it_is_deprecated() -> None:
    with pytest.warns(DeprecationWarning, match="(?i)cross.provider.delegates"):
        Pi.has(FrontendCapability.CROSS_PROVIDER_DELEGATES)
