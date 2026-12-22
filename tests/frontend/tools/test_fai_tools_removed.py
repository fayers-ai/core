from __future__ import annotations

import importlib
from typing import TYPE_CHECKING

import pytest

from fai_core.definitions.ai.frontends.pi import Pi

if TYPE_CHECKING:
    from collections.abc import Callable

    from fai_core import Frontend


@pytest.mark.parametrize(
    "module_name",
    ["fai_core.definitions.ai.fai_tools", "fai_core.kinds.frontend.fai_tool"],
)
def test_the_fai_tool_modules_cannot_be_imported(module_name: str) -> None:
    with pytest.raises(ModuleNotFoundError):
        importlib.import_module(module_name)


@pytest.mark.parametrize("module_name", ["fai_core", "fai_core.kinds", "fai_core.kinds.frontend"])
def test_the_package_exports_no_fai_tool_kind(module_name: str) -> None:
    module = importlib.import_module(module_name)

    assert not hasattr(module, "FaiTool")
    assert "FaiTool" not in module.__all__


@pytest.mark.parametrize("attribute", ["tools", "has_tool"])
def test_a_shipped_frontend_has_no_fai_tool_attribute(shipped_frontend: type[Frontend], attribute: str) -> None:
    assert not hasattr(shipped_frontend, attribute)


@pytest.mark.parametrize("attribute", ["tools", "has_tool"])
def test_a_frontend_like_pi_has_no_fai_tool_attribute(
    frontend_like: Callable[..., type[Frontend]], attribute: str
) -> None:
    assert not hasattr(frontend_like(Pi), attribute)
