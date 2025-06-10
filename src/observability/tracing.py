from contextlib import contextmanager
from typing import Optional

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter

from ..core.config import settings
from ..core.logging import logger


def setup_tracing() -> trace.Tracer:
    """Initialize OpenTelemetry tracing with OTLP exporter."""
    resource = Resource.create({SERVICE_NAME: settings.APP_NAME})
    provider = TracerProvider(resource=resource)

    # Add OTLP exporter if endpoint is configured
    if settings.OTEL_EXPORTER_OTLP_ENDPOINT:
        otlp_exporter = OTLPSpanExporter(endpoint=settings.OTEL_EXPORTER_OTLP_ENDPOINT)
        provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
        logger.info(f"OpenTelemetry OTLP exporter configured: {settings.OTEL_EXPORTER_OTLP_ENDPOINT}")
    else:
        # Fallback to console exporter for local development
        console_exporter = ConsoleSpanExporter()
        provider.add_span_processor(BatchSpanProcessor(console_exporter))
        logger.info("OpenTelemetry console exporter configured (no OTLP endpoint set).")

    trace.set_tracer_provider(provider)
    return trace.get_tracer(__name__)


# Global tracer instance
tracer = setup_tracing()


@contextmanager
def trace_operation(name: str, attributes: Optional[dict] = None):
    """Context manager for creating a traced span."""
    with tracer.start_as_current_span(name) as span:
        if attributes:
            for key, value in attributes.items():
                span.set_attribute(key, str(value))
        try:
            yield span
        except Exception as e:
            span.record_exception(e)
            span.set_status(trace.StatusCode.ERROR, str(e))
            raise
