"""The fai tool kind."""

import warnings

from fai_core.definition import Definition, KebabName
from fai_core.text.kebab import kebab_name


class FaiTool(KebabName, Definition):
    """A tool that fai manages and gives the agent. `name` is the name the agent calls it by.

    It derives from the class name in snake case, so `ForkList` is `fork_list`.
    A frontend lists the ones it provides in `Frontend.tools`.

    Deprecated. The kind goes in fai-core 0.10.0. Defining a subclass outside fai_core warns.
    """

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        if cls.__module__.partition(".")[0] != "fai_core":
            msg = f"{cls.__name__}: FaiTool is deprecated and goes in fai-core 0.10.0"
            warnings.warn(msg, DeprecationWarning, stacklevel=2)

    @classmethod
    def _derived_name(cls) -> str:
        return kebab_name(cls).replace("-", "_")


class DeprecatedTools:
    """The value of `Frontend.tools`. Reading it warns and gives the fai tools it holds."""

    def __init__(self, tools: frozenset[type[FaiTool]]) -> None:
        self.tools = tools

    def __get__(self, instance: object, owner: type | None = None) -> frozenset[type[FaiTool]]:
        warnings.warn("Frontend.tools is deprecated and goes in fai-core 0.10.0", DeprecationWarning, stacklevel=2)
        return self.tools
