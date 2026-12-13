"""Typed conditions a definition can be loaded under."""

from __future__ import annotations

from dataclasses import dataclass

from fai_core.kinds.frontend.enums import ConditionKind


@dataclass(frozen=True)
class Condition:
    """One condition: a kind and its value."""

    kind: ConditionKind
    value: str = ""

    @classmethod
    def parse(cls, text: str) -> Condition:
        """Parse `env:X`, `tool:X`, `cwd:X`, `ui:none` or a path glob (any other text).

        Returns:
            The parsed condition.

        Raises:
            ValueError: The text is empty or a typed condition has no value.
        """
        if not text:
            msg = "empty condition"
            raise ValueError(msg)
        for kind in ConditionKind:
            if kind is ConditionKind.PATH:
                continue
            if kind.valueless:
                if text == kind.value:
                    return cls(kind)
            elif text.startswith(f"{kind.value}:"):
                value = text[len(kind.value) + 1 :]
                if not value:
                    msg = f"condition {text!r} has no value"
                    raise ValueError(msg)
                return cls(kind, value)
        return cls(ConditionKind.PATH, text)

    def __str__(self) -> str:
        if self.kind is ConditionKind.PATH:
            return self.value
        if self.kind.valueless:
            return self.kind.value
        return f"{self.kind.value}:{self.value}"
