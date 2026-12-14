"""Name helpers any class can use."""

import re


def kebab_name(cls: type) -> str:
    """Return the class name in kebab case, so `HerdrApp` is `herdr-app`."""
    return re.sub(r"(?<!^)(?=[A-Z])", "-", cls.__name__).lower()
