"""The telemetry backend kind."""

from enum import StrEnum
from typing import ClassVar

from fai_core.definition import Definition


class TelemetryAuth(StrEnum):
    """How a telemetry backend receives the project key."""

    BODY_API_KEY = "body-api-key"
    BEARER_HEADER = "bearer-header"


class TelemetryBackend(Definition):
    """A backend that receives telemetry."""

    endpoint: ClassVar[str]
    capture_path: ClassVar[str]
    batch_path: ClassVar[str]
    auth: ClassVar[TelemetryAuth]
