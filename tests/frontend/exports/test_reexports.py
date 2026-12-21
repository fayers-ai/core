from __future__ import annotations

import importlib
import inspect
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

import fai_core
from fai_core import ForkParam, Frontend, FrontendCapability, InstallKind, ToolRole
import fai_core.kinds
import fai_core.kinds.frontend
from fai_core.kinds.frontend import enums, frontend

if TYPE_CHECKING:
    from types import ModuleType

_README = Path(__file__).parents[3] / "README.md"
_NEW_TYPES = {
    "AgentDialect": frontend,
    "CliFacts": frontend,
    "HookInstall": enums,
    "McpToolNaming": frontend,
    "RuleFrontmatter": frontend,
    "RulesLayout": frontend,
}
_PACKAGES = [fai_core, fai_core.kinds, fai_core.kinds.frontend]


@pytest.mark.parametrize("package", _PACKAGES, ids=lambda package: package.__name__)
@pytest.mark.parametrize("name", sorted(_NEW_TYPES))
def test_a_new_frontend_type_is_importable_from_each_package(name: str, package: ModuleType) -> None:
    assert getattr(importlib.import_module(package.__name__), name) is getattr(_NEW_TYPES[name], name)


def test_the_package_export_lists_hold_each_new_type_and_agree() -> None:
    frontend_all = set(fai_core.kinds.frontend.__all__)
    assert set(_NEW_TYPES) <= frontend_all
    assert frontend_all <= set(fai_core.kinds.__all__)
    assert frontend_all <= set(fai_core.__all__)


def test_the_readme_names_each_public_frontend_class_variable_but_tools() -> None:
    readme = _README.read_text()
    class_variables = {
        name
        for name, annotation in inspect.get_annotations(Frontend).items()
        if "ClassVar" in str(annotation) and not name.startswith("_") and name != "tools"
    }
    assert [name for name in sorted(class_variables) if name not in readme] == []


def test_the_readme_names_each_member_of_the_frontend_enums() -> None:
    readme = _README.read_text()
    members = {member.name for enum in (FrontendCapability, ToolRole, InstallKind, ForkParam) for member in enum}
    assert [name for name in sorted(members) if name not in readme] == []
