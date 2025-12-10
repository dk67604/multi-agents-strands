"""Platform access gathering agent."""

from strands import Agent, tool

from ...config.agent_configs import PLATFORM_ACCESS_GATHERING_PROMPT, get_agent_model
from ...models.schemas import GatheringResult, PlatformAccessDetails
from ...tools.access_tools import check_access_details


@tool
async def platform_access_gathering_agent(query: str) -> dict:
    """Gather details about platform access issues.

    Collects information about access problems using specialized tools.

    Args:
        query: The user's query about platform access issues

    Returns:
        Dictionary with gathered details and missing fields
    """
    try:
        # Create model instance with agent-specific config
        model = get_agent_model("platform_access_gathering")

        # Create gathering agent with access tools
        agent = Agent(
            system_prompt=PLATFORM_ACCESS_GATHERING_PROMPT,
            model=model,
            tools=[check_access_details],
            name="Platform Access Gathering Agent",
        )

        # Get structured output with gathering details
        result = await agent.invoke_async(
            query,
            structured_output_model=PlatformAccessDetails,
        )

        # Convert to gathering result format
        details = result.model_dump(exclude_none=True)
        missing_fields = [
            key for key, value in details.items() if value is None or value == "unknown"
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
            "content": [{"text": f"Error in platform access gathering agent: {str(e)}"}],
        }

