"""The model author enum."""

from enum import StrEnum, auto


class ModelAuthor(StrEnum):
    """Who released a model."""

    ANTHROPIC = auto()
    GOOGLE = auto()
    OPENAI = auto()
