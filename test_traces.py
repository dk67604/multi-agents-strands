"""Test script to send sample traces to Zipkin via OpenTelemetry Collector."""

import time
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.sdk.resources import Resource


def setup_tracer():
    """Setup OpenTelemetry tracer with OTLP exporter."""
    # Create resource with service name
    resource = Resource.create({"service.name": "multi-agents-strands-test"})

    # Create tracer provider
    tracer_provider = TracerProvider(resource=resource)

    # Create OTLP exporter pointing to our collector
    otlp_exporter = OTLPSpanExporter(
        endpoint="http://localhost:4318/v1/traces",
    )

    # Add span processor
    span_processor = BatchSpanProcessor(otlp_exporter)
    tracer_provider.add_span_processor(span_processor)

    # Set global tracer provider
    trace.set_tracer_provider(tracer_provider)

    return trace.get_tracer(__name__)


def send_test_traces():
    """Send sample traces simulating multi-agent interactions."""
    tracer = setup_tracer()

    print("Sending test traces to OpenTelemetry Collector...")
    print("These will appear in Zipkin at http://localhost:9411\n")

    # Simulate coordinator agent trace
    with tracer.start_as_current_span("coordinator.process_query") as coordinator_span:
        coordinator_span.set_attribute("agent.name", "Coordinator Agent")
        coordinator_span.set_attribute("query", "I need help with platform access")
        coordinator_span.set_attribute("agent.type", "coordinator")

        time.sleep(0.1)  # Simulate processing time

        # Simulate parallel routing and classification
        with tracer.start_as_current_span("routing.determine_channel") as routing_span:
            routing_span.set_attribute("agent.name", "Routing Agent")
            routing_span.set_attribute("channel_id", "C123456")
            routing_span.set_attribute("agent.type", "routing")
            time.sleep(0.05)

        with tracer.start_as_current_span("classifier.categorize") as classifier_span:
            classifier_span.set_attribute("agent.name", "Question Classifier Agent")
            classifier_span.set_attribute("category", "platform_access")
            classifier_span.set_attribute("confidence", 0.95)
            classifier_span.set_attribute("agent.type", "classifier")
            time.sleep(0.05)

        # Simulate gathering agent
        with tracer.start_as_current_span("gathering.collect_details") as gathering_span:
            gathering_span.set_attribute("agent.name", "Platform Access Gathering Agent")
            gathering_span.set_attribute("agent.type", "gathering")
            gathering_span.set_attribute("category", "platform_access")

            # Simulate tool calls
            with tracer.start_as_current_span("tool.check_access_details") as tool_span:
                tool_span.set_attribute("tool.name", "check_access_details")
                tool_span.set_attribute("user_id", "user123")
                time.sleep(0.03)

            time.sleep(0.1)

        # Simulate expert agent
        with tracer.start_as_current_span("expert.provide_answer") as expert_span:
            expert_span.set_attribute("agent.name", "Platform Access Expert Agent")
            expert_span.set_attribute("agent.type", "expert")
            expert_span.set_attribute("category", "platform_access")
            time.sleep(0.15)

    print("✅ Test traces sent successfully!")
    print("\nTo view traces:")
    print("1. Open http://localhost:9411 in your browser")
    print("2. Click 'Run Query' to see all traces")
    print("3. Look for service: 'multi-agents-strands-test'")


if __name__ == "__main__":
    try:
        send_test_traces()
    except Exception as e:
        print(f"❌ Error sending traces: {e}")
        print("\nMake sure:")
        print("1. Docker containers are running: docker compose ps")
        print("2. OpenTelemetry Collector is accessible at http://localhost:4318")

