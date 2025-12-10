"""Custom hooks for tracking agent interactions and state."""

from strands.hooks import HookProvider, HookRegistry
from strands.hooks.events import (
    AfterInvocationEvent,
    AfterToolCallEvent,
    BeforeInvocationEvent,
    BeforeToolCallEvent,
    MessageAddedEvent,
)


class AgentInteractionHooks(HookProvider):
    """Hooks for logging agent-to-agent interactions."""

    def register_hooks(self, registry: HookRegistry) -> None:
        """Register hooks for agent interactions."""
        registry.add_callback(BeforeInvocationEvent, self.log_agent_start)
        registry.add_callback(AfterInvocationEvent, self.log_agent_end)
        registry.add_callback(BeforeToolCallEvent, self.log_tool_call_start)
        registry.add_callback(AfterToolCallEvent, self.log_tool_call_end)

    def log_agent_start(self, event: BeforeInvocationEvent) -> None:
        """Log when an agent starts processing."""
        print(f"[HOOK] Agent '{event.agent.name}' starting invocation")

    def log_agent_end(self, event: AfterInvocationEvent) -> None:
        """Log when an agent completes processing."""
        print(f"[HOOK] Agent '{event.agent.name}' completed invocation")

    def log_tool_call_start(self, event: BeforeToolCallEvent) -> None:
        """Log when a tool is about to be called."""
        tool_name = event.selected_tool.tool_name if hasattr(event.selected_tool, "tool_name") else "unknown"
        print(f"[HOOK] Agent '{event.agent.name}' calling tool: {tool_name}")

    def log_tool_call_end(self, event: AfterToolCallEvent) -> None:
        """Log when a tool call completes."""
        tool_name = event.selected_tool.tool_name if hasattr(event.selected_tool, "tool_name") else "unknown"
        print(f"[HOOK] Agent '{event.agent.name}' completed tool call: {tool_name}")


class StateTrackingHooks(HookProvider):
    """Hooks for tracking agent state changes."""

    def register_hooks(self, registry: HookRegistry) -> None:
        """Register hooks for state tracking."""
        registry.add_callback(AfterInvocationEvent, self.track_state_changes)

    def track_state_changes(self, event: AfterInvocationEvent) -> None:
        """Track state changes after agent invocation."""
        if hasattr(event.agent, "state") and event.agent.state:
            state_dict = event.agent.state.get() if hasattr(event.agent.state, "get") else dict(event.agent.state)
            print(f"[HOOK] Agent '{event.agent.name}' state: {state_dict}")


class SessionLoggingHooks(HookProvider):
    """Hooks for logging session events."""

    def register_hooks(self, registry: HookRegistry) -> None:
        """Register hooks for session logging."""
        registry.add_callback(MessageAddedEvent, self.log_message_added)
        registry.add_callback(AfterInvocationEvent, self.log_session_state)

    def log_message_added(self, event: MessageAddedEvent) -> None:
        """Log when a message is added to the conversation."""
        session_id = (
            event.agent.session_manager.session_id
            if hasattr(event.agent, "session_manager") and event.agent.session_manager
            else "no-session"
        )
        print(f"[HOOK] Session '{session_id}': Message added to agent '{event.agent.name}'")

    def log_session_state(self, event: AfterInvocationEvent) -> None:
        """Log session state after invocation."""
        if hasattr(event.agent, "session_manager") and event.agent.session_manager:
            session_id = event.agent.session_manager.session_id
            print(f"[HOOK] Session '{session_id}': Agent '{event.agent.name}' invocation completed")

