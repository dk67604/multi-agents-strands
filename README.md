# Multi-Agents Strands

A multi-agents system using strands architecture.

## Architecture Overview

The system implements a hierarchical multi-agent architecture where:

1. **Coordinator Agent** (orchestrator) manages the overall flow
2. **Routing Agent** and **Question Classifier Agent** run in parallel to determine Slack channel and question category
3. **Gathering Detail Agents** (one per category) collect necessary information using specialized tools
4. **Specialized Expert Agents** (multi-agent system) provide final answers based on gathered context

### System Flow

```mermaid
flowchart TD
    User[User Query] --> Coordinator[Coordinator Agent]
    Coordinator --> Parallel{Parallel Execution}
    Parallel --> RoutingAgent[Routing Agent<br/>Returns Slack Channel ID]
    Parallel --> ClassifierAgent[Question Classifier Agent<br/>Returns Category]
    RoutingAgent --> Coordinator
    ClassifierAgent --> Coordinator
    Coordinator --> GatheringAgent{Gathering Detail Agent<br/>Based on Category}
    GatheringAgent -->|Platform Access| AccessGatherer[Platform Access<br/>Gathering Agent]
    GatheringAgent -->|Rate Limit| RateLimitGatherer[Rate Limit<br/>Gathering Agent]
    AccessGatherer --> AccessTools[Access Tools:<br/>Check Access Details]
    RateLimitGatherer --> RateLimitTools[Rate Limit Tools:<br/>Check Current Limit<br/>Update Rate Limit]
    AccessGatherer --> Coordinator
    RateLimitGatherer --> Coordinator
    Coordinator --> MissingDetails{Missing Details?}
    MissingDetails -->|Yes| UserGather[User Gathering<br/>Interactive]
    MissingDetails -->|No| SpecializedAgents[Specialized Expert Agents<br/>Multi-Agent System]
    UserGather --> Coordinator
    Coordinator --> SpecializedAgents
    SpecializedAgents --> FinalResponse[Final Response]
```

## Setup

### Prerequisites

- Python 3.11 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Docker and Docker Compose (for telemetry/tracing)

### Installation

1. Create a virtual environment:
```bash
uv venv
```

2. Activate the virtual environment:
```bash
source .venv/bin/activate  # On Linux/macOS
# or
.venv\Scripts\activate  # On Windows
```

3. Install dependencies:
```bash
uv pip install -e ".[dev]"
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Telemetry Setup (Optional)

To enable distributed tracing with Zipkin:

**In a separate terminal (optional, for tracing):**
1. Start Zipkin and OpenTelemetry Collector:
```bash
docker compose up -d
```

**Note**: Use `docker compose` (v2, Docker plugin) not `docker-compose` (v1, deprecated). If you get a `distutils` error, you need Docker Compose v2.

2. Set the OTLP endpoint in your `.env` file:
```bash
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4318
```

3. Validate the services are running:

**Quick validation:**
```bash
./validate_telemetry.sh
```

**Manual validation:**
```bash
# Check container status (both should be "Up")
docker compose ps

# Expected output should show:
# - zipkin: Up (healthy)
# - otel-collector: Up

# Check logs for any errors
docker compose logs zipkin --tail 10
docker compose logs otel-collector --tail 10

# Test Zipkin health endpoint
curl http://localhost:9411/health
# Should return: {"status":"UP","zipkin":{"status":"UP"}}

# Test OpenTelemetry Collector health
curl http://localhost:13133
# Should return collector health status

# Verify ports are accessible
curl -I http://localhost:9411   # Zipkin UI (should return 200)
curl -I http://localhost:4318   # OTLP HTTP endpoint (may return 405, which is OK)
```

**Quick validation checklist:**
- ✅ Both containers show "Up" status
- ✅ Zipkin health endpoint returns `{"status":"UP"}`
- ✅ Zipkin UI accessible at http://localhost:9411
- ✅ No errors in container logs

4. Access Zipkin UI at: http://localhost:9411
   - Open in your browser to view traces
   - You should see the Zipkin web interface

5. Stop the services when done:
```bash
docker compose down
```

The OpenTelemetry Collector will:
- Receive OTLP traces from your agents (port 4318 for HTTP, 4317 for gRPC)
- Convert and export them to Zipkin
- You can view all agent interactions and traces in the Zipkin UI

## Development

### Running the project

**Option 1: Streamlit Chat Interface (Recommended)**
```bash
# In one terminal - Start Streamlit (includes the multi-agent system)
streamlit run streamlit_app.py
```
Then open http://localhost:8501 in your browser to chat with the multi-agent system.

**Option 2: CLI Entry Point**
```bash
# In one terminal - Run the CLI version
python -m multi_agents_strands.main
```

**Note:** You only need to run ONE of these - Streamlit includes the full multi-agent system. The CLI version is for testing without the UI.

### Code Quality

Format code:
```bash
black .
```

Lint code:
```bash
ruff check .
```

Type checking:
```bash
mypy .
```

### Testing

Run tests:
```bash
pytest
```

## Project Structure

```
multi-agents-strands/
├── multi_agents_strands/    # Main package
│   ├── __init__.py
│   └── main.py               # Entry point
├── tests/                    # Test files
├── pyproject.toml           # Project configuration
├── README.md                # This file
└── .gitignore              # Git ignore rules
```

## License

MIT

