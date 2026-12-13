"""The levels a model sits at, from cheapest to most capable."""

from fai_core import Model


class Low(Model):
    """The cheapest and fastest models."""


class Mid(Model):
    """Models that balance cost and capability."""


class Frontier(Model):
    """The most capable models."""
