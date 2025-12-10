"""Routing agent that determines Slack channel ID for requests."""

from strands import Agent, tool

from ..config.agent_configs import ROUTING_PROMPT, get_agent_model
from ..models.schemas import RoutingResult


@tool
async def routing_agent(query: str) -> dict:
    """Route a user query to the appropriate Slack channel.

    Analyzes the query and determines which Slack channel ID the request should be routed to.

    Args:
        query: The user's query/question

    Returns:
        Dictionary with status and Slack channel ID
    """
    try:
        # Create model instance with agent-specific config
        model = get_agent_model("routing")

        # Create routing agent
        agent = Agent(
            system_prompt=ROUTING_PROMPT,
            model=model,
            tools=[],
            name="Routing Agent",
        )

        # Get structured output
        result = await agent.invoke_async(
            query,
            structured_output_model=RoutingResult,
        )

        return {
            "status": "success",
            "content": [{"text": result.channel_id}],
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Error in routing agent: {str(e)}"}],
        }

