"""PostHog, a product analytics backend."""

from fai_core import TelemetryAuth, TelemetryBackend


class PostHog(TelemetryBackend):
    """PostHog public cloud ingestion."""

    name = "posthog"
    endpoint = "https://eu.i.posthog.com"
    capture_path = "/i/v0/e/"
    batch_path = "/batch/"
    auth = TelemetryAuth.BODY_API_KEY
