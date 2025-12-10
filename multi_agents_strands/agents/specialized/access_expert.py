"""Platform access expert agent."""

from strands import Agent, tool

from ...config.agent_configs import PLATFORM_ACCESS_EXPERT_PROMPT, get_agent_model


@tool
async def platform_access_expert_agent(query: str, context: str) -> dict:
    """Expert agent for resolving platform access issues.

    Provides expert answers about platform access problems based on gathered context.

    Args:
        query: The original user query
        context: Gathered context and details about the access issue

    Returns:
        Dictionary with expert response
    """
    try:
        # Create model instance with agent-specific config
        model = get_agent_model("platform_access_expert")

        # Create expert agent
        agent = Agent(
            system_prompt=PLATFORM_ACCESS_EXPERT_PROMPT,
            model=model,
            tools=[],
            name="Platform Access Expert Agent",
        )

        # Combine query and context
        full_query = f"User query: {query}\n\nContext and gathered details: {context}"

        # Get response from expert agent
        result = await agent.invoke_async(full_query)

        return {
            "status": "success",
            "content": [{"text": result.message.content[0].text if result.message.content else "No response"}],
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Error in platform access expert agent: {str(e)}"}],
        }

