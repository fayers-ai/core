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
