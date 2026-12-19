from typing import ClassVar

import pytest

from fai_core import Frontend, FrontendCapability, ToolRole


def test_tool_name_returns_the_native_name_of_a_mapped_role_and_none_for_a_missing_one() -> None:
    class Mapped(Frontend):
        name = "mapped"
        display_name = "Mapped"
        rules_label = "rules"
        native_tools: ClassVar[dict[ToolRole, str]] = {ToolRole.SHELL: "run_shell"}

    assert Mapped.tool_name(ToolRole.SHELL) == "run_shell"
    assert Mapped.tool_name(ToolRole.WORKFLOW) is None


def test_code_mode_env_without_code_mode_names_the_class() -> None:
    with pytest.raises(ValueError, match="NoCodeMode"):

        class NoCodeMode(Frontend):
            name = "no-code-mode"
            display_name = "No Code Mode"
            rules_label = "rules"
            code_mode_env = "NO_CODE_MODE"


def test_code_mode_env_with_code_mode_is_accepted() -> None:
    class WithCodeMode(Frontend):
        name = "with-code-mode"
        display_name = "With Code Mode"
        rules_label = "rules"
        capabilities = frozenset({FrontendCapability.CODE_MODE})
        code_mode_env = "WITH_CODE_MODE"

    assert WithCodeMode.has(FrontendCapability.CODE_MODE)


@pytest.mark.parametrize("missing", ["display_name", "rules_label"])
def test_a_frontend_without_a_required_label_names_the_attribute(missing: str) -> None:
    attrs = {"name": "unlabelled", "display_name": "Unlabelled", "rules_label": "rules"}
    del attrs[missing]

    with pytest.raises(ValueError, match=missing):
        type("Unlabelled", (Frontend,), attrs)
