"""Question classifier agent that categorizes user questions."""

from strands import Agent, tool

from ..config.agent_configs import CLASSIFIER_PROMPT, get_agent_model
from ..models.schemas import ClassificationResult


@tool
async def classifier_agent(query: str) -> dict:
    """Classify a user question into a category.

    Categorizes the question as either "platform_access" or "rate_limit".

    Args:
        query: The user's query/question

    Returns:
        Dictionary with status, category, and confidence
    """
    try:
        # Create model instance with agent-specific config
        model = get_agent_model("classifier")

        # Create classifier agent
        agent = Agent(
            system_prompt=CLASSIFIER_PROMPT,
            model=model,
            tools=[],
            name="Question Classifier Agent",
        )

        # Get structured output
        result = await agent.invoke_async(
            query,
            structured_output_model=ClassificationResult,
        )

        return {
            "status": "success",
            "content": [
                {
                    "text": f"Category: {result.category}, Confidence: {result.confidence}"
                }
            ],
        }
    except Exception as e:
        return {
            "status": "error",
            "content": [{"text": f"Error in classifier agent: {str(e)}"}],
        }

