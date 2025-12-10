"""Coordinator agent that orchestrates the multi-agent system."""

import asyncio
from typing import Any

from strands import Agent

from ..agents.classifier import classifier_agent
from ..agents.gathering.access_issues import platform_access_gathering_agent
from ..agents.gathering.rate_limit import rate_limit_gathering_agent
from ..agents.hooks import AgentInteractionHooks, SessionLoggingHooks, StateTrackingHooks
from ..agents.routing import routing_agent
from ..agents.specialized.access_expert import platform_access_expert_agent
from ..agents.specialized.rate_limit_expert import rate_limit_expert_agent
from ..config.agent_configs import COORDINATOR_PROMPT, get_agent_model


def create_coordinator_agent(
    session_manager: Any = None, hooks: list[Any] | None = None
) -> Agent:
    """Create the coordinator agent with all tools and hooks.

    Args:
        session_manager: Optional session manager for conversation persistence
        hooks: Optional list of custom hooks

    Returns:
        Configured coordinator Agent instance
    """
    # Create model instance with agent-specific config
    model = get_agent_model("coordinator")

    # Default hooks
    default_hooks = [
        AgentInteractionHooks(),
        StateTrackingHooks(),
        SessionLoggingHooks(),
    ]

    # Combine default hooks with custom hooks
    all_hooks = default_hooks + (hooks or [])

    # Create coordinator agent with all specialized agents as tools
    coordinator = Agent(
        system_prompt=COORDINATOR_PROMPT,
        model=model,
        tools=[
            routing_agent,
            classifier_agent,
            platform_access_gathering_agent,
            rate_limit_gathering_agent,
            platform_access_expert_agent,
            rate_limit_expert_agent,
        ],
        name="Coordinator Agent",
        hooks=all_hooks,
        session_manager=session_manager,
    )

    return coordinator


async def process_query(
    coordinator: Agent, query: str, user_confirmation_callback: Any | None = None
) -> str:
    """Process a user query through the coordinator agent.

    Args:
        coordinator: The coordinator agent instance
        query: User's query
        user_confirmation_callback: Optional callback for user confirmations

    Returns:
        Final response from the coordinator
    """
    # Store query in agent state for context
    coordinator.state.set("current_query", query)

    # Process query through coordinator
    result = await coordinator.invoke_async(query)

    # Extract response text - AgentResult has a __str__ method that extracts text from message
    # result.message is a dict (TypedDict), so we use the __str__ method or access as dict
    response_text = str(result).strip()
    if not response_text:
        # Fallback: access message dict directly
        if result.message:
            content = result.message.get("content", [])
            if content and isinstance(content, list) and len(content) > 0:
                first_content = content[0]
                if isinstance(first_content, dict) and "text" in first_content:
                    response_text = first_content["text"]
                else:
                    response_text = str(first_content) if first_content else "No response generated"
            else:
                response_text = "No response generated"
        else:
            response_text = "No response generated"

    return response_text

