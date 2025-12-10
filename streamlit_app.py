"""Streamlit chat interface for the multi-agent system."""

import asyncio
import os
import uuid

import streamlit as st
from dotenv import load_dotenv

from multi_agents_strands.agents.coordinator import create_coordinator_agent, process_query
from multi_agents_strands.config.session import create_session_manager
from multi_agents_strands.config.telemetry import setup_telemetry

# Load environment variables from .env file
load_dotenv()

# Initialize telemetry (only once)
if "telemetry_initialized" not in st.session_state:
    setup_telemetry()
    st.session_state.telemetry_initialized = True

# Initialize session
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# Initialize coordinator agent
@st.cache_resource
def get_coordinator_agent(session_id: str):
    """Get or create coordinator agent for the session."""
    session_manager = create_session_manager(session_id=session_id)
    return create_coordinator_agent(session_manager=session_manager)


# Page configuration
st.set_page_config(
    page_title="Multi-Agent Strands System",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 Multi-Agent Strands System")
st.markdown("Chat with our intelligent multi-agent system that routes questions and provides expert answers.")

# Sidebar for agent flow visualization
with st.sidebar:
    st.header("Agent Flow")
    st.info("Watch the agent interactions in real-time")

    if "agent_flow" not in st.session_state:
        st.session_state.agent_flow = []

    # Display agent flow
    if st.session_state.agent_flow:
        st.subheader("Recent Activity")
        for activity in st.session_state.agent_flow[-5:]:  # Show last 5
            st.text(f"• {activity}")

    st.divider()
    st.caption(f"Session ID: {st.session_state.session_id}")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Show agent flow details if available
        if "agent_details" in message:
            with st.expander("Agent Flow Details"):
                st.json(message["agent_details"])

# Chat input
if prompt := st.chat_input("Ask a question about platform access or rate limits..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Get coordinator agent
    coordinator = get_coordinator_agent(st.session_state.session_id)

    # Track agent activity
    st.session_state.agent_flow.append(f"User query: {prompt[:50]}...")

    # Process query
    with st.chat_message("assistant"):
        with st.status("Processing your query...", expanded=False) as status:
            status.update(label="Coordinator agent processing...", state="running")

            try:
                # Process query asynchronously
                response = asyncio.run(process_query(coordinator, prompt))

                status.update(label="Response generated", state="complete")

                # Display response
                st.markdown(response)

                # Add assistant message to chat history
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": response,
                        "agent_details": {
                            "session_id": st.session_state.session_id,
                            "agent_name": coordinator.name,
                        },
                    }
                )

                # Track completion
                st.session_state.agent_flow.append("Response generated successfully")

            except Exception as e:
                error_msg = f"Error processing query: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
                st.session_state.agent_flow.append(f"Error: {str(e)}")

# Footer
st.divider()
st.caption(
    "This system uses multiple specialized agents: Routing, Classification, Gathering, and Expert agents."
)

