"""The model provider kind."""

from fai_core.definition import Definition


class ModelProvider(Definition):
    """Who serves a model: the service you call to run it, such as an inference host.

    A model provider is not a model. A `Model` is the model itself, and points to the
    one `ModelProvider` that serves it.
    """
