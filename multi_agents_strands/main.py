"""Main entry point for the multi-agents strands application."""

import asyncio
import os

from dotenv import load_dotenv

from .agents.coordinator import create_coordinator_agent, process_query
from .config.session import create_session_manager
from .config.telemetry import setup_telemetry

# Load environment variables from .env file
load_dotenv()


async def main() -> None:
    """Main function to demonstrate the multi-agent system."""
    # Initialize telemetry FIRST (before creating any agents)
    print("Setting up telemetry...")
    setup_telemetry()

    # Create session manager
    session_id = os.getenv("SESSION_ID", "default_session")
    print(f"Creating session manager with ID: {session_id}")
    session_manager = create_session_manager(session_id=session_id)

    # Create coordinator agent with session management
    print("Creating coordinator agent...")
    coordinator = create_coordinator_agent(session_manager=session_manager)

    # Example query
    query = "I'm having trouble accessing the platform. Can you help?"
    print(f"\nProcessing query: {query}\n")

    # Process query through coordinator
    response = await process_query(coordinator, query)

    print(f"\nResponse: {response}")


if __name__ == "__main__":
    asyncio.run(main())
