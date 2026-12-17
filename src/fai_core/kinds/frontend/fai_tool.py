"""The fai tool kind."""

from fai_core.definition import Definition, KebabName
from fai_core.text.kebab import kebab_name


class FaiTool(KebabName, Definition):
    """A tool that fai manages and gives the agent. `name` is the name the agent calls it by.

    It derives from the class name in snake case, so `ForkList` is `fork_list`.
    A frontend lists the ones it provides in `Frontend.tools`.
    """

    @classmethod
    def _derived_name(cls) -> str:
        return kebab_name(cls).replace("-", "_")
