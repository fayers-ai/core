from fai_core import Capability, ConditionKind, Frontend, discover

SHIPPED = ["antigravity", "claude-code", "codex", "kiro", "opencode", "pi"]


def _frontends() -> dict[str, type[Frontend]]:
    return {d.name: d for d in discover() if issubclass(d, Frontend)}


def test_discover_returns_every_shipped_frontend() -> None:
    assert sorted(_frontends()) == SHIPPED


def test_capabilities() -> None:
    frontends = _frontends()
    assert Capability.SUBAGENTS in frontends["pi"].capabilities
    assert Capability.SUBAGENTS in frontends["claude-code"].capabilities
    assert ConditionKind.PATH in frontends["claude-code"].condition_kinds
    assert Capability.CONDITIONAL_LOADING in frontends["claude-code"].capabilities


def test_condition_kinds_of_every_shipped_frontend() -> None:
    expected = {
        "antigravity": set(),
        "claude-code": {ConditionKind.PATH},
        "codex": set(),
        "kiro": {ConditionKind.PATH},
        "opencode": set(),
        "pi": {
            ConditionKind.PATH,
            ConditionKind.ENV,
            ConditionKind.TOOL,
            ConditionKind.CWD,
            ConditionKind.UI_NONE,
        },
    }
    actual = {n: set(f.condition_kinds) for n, f in _frontends().items()}
    assert actual == expected
