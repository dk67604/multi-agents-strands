"""Telemetry setup for tracing agent interactions."""

import os

from strands.telemetry.config import StrandsTelemetry


def setup_telemetry() -> StrandsTelemetry:
    """Setup Strands telemetry for tracing agent interactions.

    Returns:
        Configured StrandsTelemetry instance
    """
    telemetry = StrandsTelemetry()

    # Enable console exporter only if explicitly requested (for debugging)
    # Set ENABLE_CONSOLE_TELEMETRY=true to see verbose console output
    if os.getenv("ENABLE_CONSOLE_TELEMETRY", "false").lower() == "true":
        telemetry.setup_console_exporter()

    # Enable OTLP exporter if endpoint is configured (for production)
    otlp_endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT")
    if otlp_endpoint:
        telemetry.setup_otlp_exporter()

    # Disable metrics export to Zipkin (Zipkin doesn't support metrics)
    # Metrics are still collected but not exported to avoid 404 errors
    # telemetry.setup_meter(
    #     enable_console_exporter=False,
    #     enable_otlp_exporter=False,
    # )

    return telemetry

