"""OTLP telemetry setup that is a no-op by default.

Wires global OpenTelemetry tracer + meter providers to an OTLP/HTTP collector.
Returns ``False`` and emits nothing unless explicitly enabled *and* given an
endpoint, so local dev and the test suite never export.

Framework instrumentation (FastAPI, SQLAlchemy, boto, …) is app-specific, so it
is not baked in here: pass those as ``instrumentors`` callables to run once setup
succeeds.

Requires the optional ``otel`` extra: ``pip install groundwork[otel]``.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Iterable

logger = logging.getLogger(__name__)


def parse_otlp_headers(raw: str) -> dict[str, str]:
    """Parse ``'k1=v1,k2=v2'`` into a dict. Values may contain ``'='`` (e.g. base64)."""
    out: dict[str, str] = {}
    for pair in raw.split(","):
        pair = pair.strip()
        if not pair or "=" not in pair:
            continue
        key, value = pair.split("=", 1)
        out[key.strip()] = value.strip()
    return out


def setup_otlp(
    *,
    enabled: bool,
    endpoint: str,
    service_name: str,
    headers: str = "",
    environment: str = "production",
    instrumentors: Iterable[Callable[[], None]] | None = None,
) -> bool:
    """Install global tracer + meter providers exporting to an OTLP/HTTP endpoint.

    No-op (returns ``False``) when ``enabled`` is false or ``endpoint`` is empty,
    so local/test runs never emit. Returns ``True`` when telemetry is activated.

    ``endpoint`` is the OTLP/HTTP base; ``/v1/traces`` and ``/v1/metrics`` are
    appended. ``headers`` is the raw ``'k=v,k=v'`` string (e.g. an auth header).
    Any ``instrumentors`` are invoked after the providers are set — use them for
    framework-specific wiring like ``FastAPIInstrumentor.instrument_app(app)``.
    """
    if not enabled:
        logger.info("telemetry disabled")
        return False
    if not endpoint:
        logger.warning("telemetry enabled but endpoint is empty; skipping")
        return False

    from opentelemetry import metrics, trace
    from opentelemetry.exporter.otlp.proto.http.metric_exporter import (
        OTLPMetricExporter,
    )
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
    from opentelemetry.sdk.resources import SERVICE_NAME, Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor

    parsed_headers = parse_otlp_headers(headers)
    resource = Resource.create(
        {SERVICE_NAME: service_name, "deployment.environment": environment}
    )
    base = endpoint.rstrip("/")

    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(
        BatchSpanProcessor(
            OTLPSpanExporter(endpoint=f"{base}/v1/traces", headers=parsed_headers)
        )
    )
    trace.set_tracer_provider(tracer_provider)

    metric_reader = PeriodicExportingMetricReader(
        OTLPMetricExporter(endpoint=f"{base}/v1/metrics", headers=parsed_headers)
    )
    metrics.set_meter_provider(
        MeterProvider(resource=resource, metric_readers=[metric_reader])
    )

    for instrument in instrumentors or ():
        instrument()

    logger.info("telemetry active → %s", base)
    return True
