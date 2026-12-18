import pytest

from fai_core import Condition, ConditionKind, Frontend, FrontendCapability


@pytest.mark.parametrize(
    ("text", "kind", "value"),
    [
        ("src/**/*.py", ConditionKind.PATH, "src/**/*.py"),
        ("env:HOME", ConditionKind.ENV, "HOME"),
        ("tool:git", ConditionKind.TOOL, "git"),
        ("cwd:/work/x", ConditionKind.CWD, "/work/x"),
        ("ui:none", ConditionKind.UI_NONE, ""),
        ("foo:bar/*.py", ConditionKind.PATH, "foo:bar/*.py"),
        ("c:/x/**", ConditionKind.PATH, "c:/x/**"),
        ("ui:other", ConditionKind.PATH, "ui:other"),
    ],
)
def test_parse_round_trip(text: str, kind: ConditionKind, value: str) -> None:
    condition = Condition.parse(text)
    assert condition == Condition(kind, value)
    assert str(condition) == text


@pytest.mark.parametrize("text", ["env:", "tool:", ""])
def test_parse_rejects_invalid(text: str) -> None:
    with pytest.raises(ValueError, match="condition"):
        Condition.parse(text)


def test_new_frontend_needs_no_edit_to_conditions() -> None:
    class Fresh(Frontend):
        name = "fresh"
        display_name = "Fresh"
        rules_label = "rules"
        condition_kinds = frozenset({ConditionKind.ENV, ConditionKind.UI_NONE})

    assert Fresh.has(FrontendCapability.CONDITIONAL_LOADING)
    parsed = [Condition.parse(t) for t in ("env:X", "ui:none")]
    assert {c.kind for c in parsed} == Fresh.condition_kinds
