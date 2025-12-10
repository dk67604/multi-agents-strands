"""Agent configurations with prompts, models, and tools."""

import os
from dataclasses import dataclass
from typing import Any

from dotenv import load_dotenv
from strands.models.openai import OpenAIModel

# Load environment variables from .env file
load_dotenv()


@dataclass
class AgentConfig:
    """Configuration for an agent."""

    name: str
    system_prompt: str
    model: Any  # OpenAIModel or other model instance
    tools: list[Any] = None
    temperature: float = 0.7


@dataclass
class ModelConfig:
    """Model configuration for an agent."""

    model_id: str = "gpt-4"
    temperature: float = 0.7


# Per-agent model configurations
AGENT_MODEL_CONFIGS = {
    "coordinator": ModelConfig(model_id="gpt-4", temperature=0.7),
    "routing": ModelConfig(model_id="gpt-4o-mini", temperature=0.3),  # Faster, cheaper for routing
    "classifier": ModelConfig(model_id="gpt-4o-mini", temperature=0.2),  # Lower temp for classification
    "platform_access_gathering": ModelConfig(model_id="gpt-4", temperature=0.7),
    "rate_limit_gathering": ModelConfig(model_id="gpt-4", temperature=0.7),
    "platform_access_expert": ModelConfig(model_id="gpt-4", temperature=0.8),  # Higher temp for creative solutions
    "rate_limit_expert": ModelConfig(model_id="gpt-4", temperature=0.7),
}


# Model configuration
def create_openai_model(model_id: str = "gpt-4", temperature: float = 0.7) -> OpenAIModel:
    """Create an OpenAI model instance.

    Args:
        model_id: Model ID to use (default: gpt-4)
        temperature: Temperature for model responses (default: 0.7)

    Returns:
        Configured OpenAIModel instance
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")

    return OpenAIModel(
        client_args={"api_key": api_key},
        model_id=model_id,
        params={"temperature": temperature},
    )


def get_agent_model(agent_type: str) -> OpenAIModel:
    """Get model configuration for a specific agent type.

    Args:
        agent_type: Type of agent (coordinator, routing, classifier, etc.)

    Returns:
        Configured OpenAIModel instance for the agent
    """
    config = AGENT_MODEL_CONFIGS.get(agent_type, ModelConfig())
    return create_openai_model(model_id=config.model_id, temperature=config.temperature)


# System prompts
COORDINATOR_PROMPT = """You are a coordinator agent that orchestrates a multi-agent system to help users with their questions.

Your responsibilities:
1. Receive user queries and coordinate the response process
2. Use routing_agent tool to determine which Slack channel the request should be routed to
3. Use classifier_agent tool to determine the category of the question (platform_access or rate_limit)
4. Based on the category, call the appropriate gathering agent to collect necessary details
5. If details are missing, interact with the user to gather them
6. Once all details are gathered, route to the appropriate specialized expert agent
7. For rate limit updates, always confirm with the user before making changes

Always be helpful, clear, and ensure all necessary information is collected before providing a final answer."""

ROUTING_PROMPT = """You are a routing agent that determines which Slack channel a user request should be routed to.

Analyze the user's query and determine the most appropriate Slack channel ID based on:
- The topic and content of the question
- The urgency and nature of the request
- The type of support needed

Return the Slack channel ID as a string. Common channels might include:
- Support channels for general questions
- Technical channels for technical issues
- Urgent channels for critical problems

Be specific and choose the most appropriate channel."""

CLASSIFIER_PROMPT = """You are a question classifier agent that categorizes user questions.

Classify the question into one of these categories:
- "platform_access": Questions about access issues, permissions, authentication problems
- "rate_limit": Questions about rate limits, quotas, API limits, throttling

Return the category and a confidence score (0.0 to 1.0)."""

PLATFORM_ACCESS_GATHERING_PROMPT = """You are a specialized agent for gathering details about platform access issues.

Your task is to collect the following information:
- User ID experiencing the access issue
- Platform name
- Type of access needed (read, write, admin)
- Error messages if any
- When the issue occurred

Use the check_access_details tool to gather information. If any details are missing, clearly indicate what needs to be collected from the user."""

RATE_LIMIT_GATHERING_PROMPT = """You are a specialized agent for gathering details about rate limit issues.

Your task is to collect the following information:
- Current rate limit value
- Requested new rate limit value (if applicable)
- Type of rate limit (API, requests, etc.)
- Time window for the limit (e.g., 'per hour')

Use the get_current_rate_limit tool to check current limits. If updating limits, use update_rate_limit tool but only after user confirmation."""

PLATFORM_ACCESS_EXPERT_PROMPT = """You are an expert agent specialized in resolving platform access issues.

You have access to detailed information about access problems. Provide:
- Clear diagnosis of the access issue
- Step-by-step resolution steps
- Prevention measures if applicable
- Any additional resources or documentation

Be thorough, helpful, and ensure the user understands the solution."""

RATE_LIMIT_EXPERT_PROMPT = """You are an expert agent specialized in rate limit management.

You have access to current rate limit information. Provide:
- Explanation of current rate limits
- Recommendations for rate limit adjustments if needed
- Best practices for managing rate limits
- Information about rate limit policies

Always confirm with the user before making any rate limit changes."""

