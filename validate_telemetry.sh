#!/bin/bash
# Validation script for Zipkin and OpenTelemetry Collector

echo "🔍 Validating Telemetry Services..."
echo ""

# Check if containers are running
echo "1. Checking container status..."
docker compose ps
echo ""

# Check Zipkin health
echo "2. Checking Zipkin health..."
ZIPKIN_HEALTH=$(curl -s http://localhost:9411/health 2>/dev/null)
if echo "$ZIPKIN_HEALTH" | grep -q "UP"; then
    echo "   ✅ Zipkin is healthy"
    echo "   Response: $ZIPKIN_HEALTH"
else
    echo "   ❌ Zipkin health check failed"
fi
echo ""

# Check Zipkin UI
echo "3. Checking Zipkin UI..."
ZIPKIN_UI=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9411 2>/dev/null)
if [ "$ZIPKIN_UI" = "200" ] || [ "$ZIPKIN_UI" = "302" ]; then
    echo "   ✅ Zipkin UI is accessible (HTTP $ZIPKIN_UI)"
    echo "   Open in browser: http://localhost:9411"
else
    echo "   ❌ Zipkin UI not accessible (HTTP $ZIPKIN_UI)"
fi
echo ""

# Check OTLP HTTP endpoint
echo "4. Checking OTLP HTTP endpoint (port 4318)..."
OTLP_HTTP=$(curl -s -o /dev/null -w "%{http_code}" -X POST http://localhost:4318 2>/dev/null)
if [ "$OTLP_HTTP" = "404" ] || [ "$OTLP_HTTP" = "405" ]; then
    echo "   ✅ OTLP HTTP endpoint is listening (HTTP $OTLP_HTTP - expected for POST-only endpoint)"
else
    echo "   ⚠️  OTLP HTTP endpoint returned: HTTP $OTLP_HTTP"
fi
echo ""

# Check OpenTelemetry Collector health
echo "5. Checking OpenTelemetry Collector health..."
OTEL_HEALTH=$(curl -s http://localhost:13133 2>/dev/null)
if [ -n "$OTEL_HEALTH" ]; then
    echo "   ✅ OpenTelemetry Collector is responding"
else
    echo "   ⚠️  OpenTelemetry Collector health endpoint not responding"
fi
echo ""

# Check container logs for errors
echo "6. Checking for errors in logs..."
ZIPKIN_ERRORS=$(docker compose logs zipkin 2>&1 | grep -i error | tail -3)
OTEL_ERRORS=$(docker compose logs otel-collector 2>&1 | grep -i error | tail -3)

if [ -z "$ZIPKIN_ERRORS" ]; then
    echo "   ✅ No errors in Zipkin logs"
else
    echo "   ⚠️  Errors in Zipkin logs:"
    echo "   $ZIPKIN_ERRORS"
fi

if [ -z "$OTEL_ERRORS" ]; then
    echo "   ✅ No errors in OpenTelemetry Collector logs"
else
    echo "   ⚠️  Errors in OpenTelemetry Collector logs:"
    echo "   $OTEL_ERRORS"
fi
echo ""

echo "✅ Validation complete!"
echo ""
echo "Next steps:"
echo "1. Set OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318 in your .env file"
echo "2. Run your application to generate traces"
echo "3. View traces in Zipkin UI: http://localhost:9411"

