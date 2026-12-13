"""The model kind."""

from __future__ import annotations

from typing import TYPE_CHECKING, ClassVar

from fai_core.definition import Definition

if TYPE_CHECKING:
    from fai_core.kinds.llm.model_provider import ModelProvider


class Model(Definition):
    """A model, served by one provider.

    A model class inherits capabilities and traits from its parent model class.
    """

    provider: ClassVar[type[ModelProvider]]
