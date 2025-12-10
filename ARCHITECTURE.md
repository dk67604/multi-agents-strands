# Multi-Agent Strands System Architecture

## System Flow Diagram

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

## Architecture Components

### 1. Coordinator Agent
- **Role**: Main orchestrator that manages the overall workflow
- **Responsibilities**:
  - Coordinates parallel execution of routing and classification
  - Routes to appropriate gathering agents based on category
  - Handles user interactions for missing details
  - Manages confirmation flows (e.g., rate limit updates)
  - Routes to specialized expert agents for final answers

### 2. Routing Agent
- **Role**: Determines the appropriate Slack channel for the query
- **Output**: Slack channel ID
- **Execution**: Runs in parallel with Question Classifier

### 3. Question Classifier Agent
- **Role**: Categorizes user questions
- **Categories**: 
  - `platform_access` - Platform access issues
  - `rate_limit` - Rate limit/quota issues
- **Execution**: Runs in parallel with Routing Agent

### 4. Gathering Detail Agents
- **Platform Access Gathering Agent**:
  - Collects details about platform access issues
  - Uses `check_access_details` tool
  - Returns structured information about access problems
  
- **Rate Limit Gathering Agent**:
  - Retrieves current rate limit information
  - Uses `get_current_rate_limit` tool
  - Can update rate limits (with coordinator confirmation)
  - Uses `update_rate_limit` tool

### 5. Specialized Expert Agents
- **Platform Access Expert**: Provides solutions for platform access issues
- **Rate Limit Expert**: Provides solutions for rate limit issues
- Both agents receive gathered context and provide final answers

## Data Flow

1. **User Query** → Coordinator Agent
2. **Parallel Processing**:
   - Routing Agent → Slack Channel ID
   - Classifier Agent → Question Category
3. **Gathering Phase**:
   - Category-specific gathering agent collects details
   - Uses specialized tools to gather information
4. **Validation**:
   - Coordinator checks if all required details are present
   - If missing → Interactive user gathering
5. **Expert Phase**:
   - Coordinator routes to appropriate expert agent
   - Expert agent provides final answer using gathered context

## Tools

### Access Tools (`tools/access_tools.py`)
- `check_access_details()`: Gathers platform access-related information

### Rate Limit Tools (`tools/rate_limit_tools.py`)
- `get_current_rate_limit()`: Retrieves current rate limit settings
- `update_rate_limit()`: Updates rate limit (requires user confirmation)

## Telemetry & Observability

- **OpenTelemetry**: All agent interactions are traced
- **Zipkin UI**: View complete agent flow and interactions
- **Hooks**: Custom hooks log agent lifecycle events
- **Session Management**: Conversation history and state persistence



