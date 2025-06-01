from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.exporter.jaeger.thrift import JaegerExporter
from opentelemetry.sdk.resources import SERVICE_NAME, Resource
from ..core.config import settings

def setup_tracing(service_name: str = "agent-orchestrator"):
    trace.set_tracer_provider(
        TracerProvider(
            resource=Resource.create({SERVICE_NAME: service_name})
        )
    )
    
    # Configure Jaeger Exporter
    jaeger_exporter = JaegerExporter(
        agent_host_name="localhost",
        agent_port=6831,
    )

    # For now, also log to console for debugging
    console_exporter = ConsoleSpanExporter()
    
    trace.get_tracer_provider().add_span_processor(
        BatchSpanProcessor(jaeger_exporter)
    )
    # trace.get_tracer_provider().add_span_processor(
    #     BatchSpanProcessor(console_exporter)
    # )

    return trace.get_tracer(__name__)

tracer = setup_tracing()
