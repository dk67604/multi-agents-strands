"""Tests for main module."""

import pytest
from multi_agents_strands.main import main


@pytest.mark.asyncio
async def test_main() -> None:
    """Test main function runs without errors."""
    await main()
    assert True  # Placeholder assertion

