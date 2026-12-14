"""Name helpers any class can use."""

import re


def kebab_name(cls: type, *, brand: bool = False) -> str:
    """Return the class name in kebab case, so `HerdrApp` is `herdr-app`.

    With `brand`, a capital starts a new word only when at least three lowercase letters follow it,
    so `GitHubActions` is `github-actions`.
    """
    pattern = r"(?<=[a-z])(?=[A-Z][a-z]{3})" if brand else r"(?<!^)(?=[A-Z])"
    return re.sub(pattern, "-", cls.__name__).lower()
