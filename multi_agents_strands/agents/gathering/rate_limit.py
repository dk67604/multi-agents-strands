"""Rate limit gathering agent."""

from strands import Agent, tool

from ...config.agent_configs import RATE_LIMIT_GATHERING_PROMPT, get_agent_model
from ...models.schemas import GatheringResult, RateLimitDetails
from ...tools.rate_limit_tools import get_current_rate_limit, update_rate_limit


@tool
async def rate_limit_gathering_agent(query: str) -> dict:
    """Gather details about rate limit issues.

    Collects information about rate limits and can update them with user confirmation.

    Args:
        query: The user's query about rate limit issues

    Returns:
        Dictionary with gathered details and missing fields
    """
    try:
        # Create model instance with agent-specific config
        model = get_agent_model("rate_limit_gathering")

        # Create gathering agent with rate limit tools
        agent = Agent(
            system_prompt=RATE_LIMIT_GATHERING_PROMPT,
            model=model,
            tools=[get_current_rate_limit, update_rate_limit],
            name="Rate Limit Gathering Agent",
        )

        # Get structured output with rate limit details
        result = await agent.invoke_async(
            query,
            structured_output_model=RateLimitDetails,
        )

        # Convert to gathering result format
        details = result.model_dump(exclude_none=True)
        missing_fields = [
            key for key, value in details.items() if value is None
        ]

        gathering_result = GatheringResult(
            details=details,
            missing_fields=missing_fields,
            is_complete=len(missing_fields) == 0,
        )

        return {
            "status": "success",
            "content": [
                {
                    "text": f"Gathered details: {gathering_result.details}, Missing: {gathering_result.missing_fields}, Complete: {gathering_result.is_complete}"
                }
            ],
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Error in rate limit gathering agent: {str(e)}"}],
        }

