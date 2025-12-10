"""Tools for rate limit operations."""

from strands import tool

# In-memory storage for rate limits (in production, use a database)
_rate_limits: dict[str, int] = {
    "default": 1000,  # Default rate limit
}


@tool
def get_current_rate_limit(limit_type: str = "default") -> dict:
    """Get the current rate limit for a given limit type.

    Args:
        limit_type: Type of rate limit to check (default: "default")

    Returns:
        Dictionary with current rate limit information
    """
    current_limit = _rate_limits.get(limit_type, _rate_limits["default"])

    return {
        "status": "success",
        "content": [
            {
                "text": f"Current rate limit for '{limit_type}': {current_limit} requests per hour"
            }
        ],
    }


@tool
def update_rate_limit(limit_type: str, new_limit: int, require_confirmation: bool = True) -> dict:
    """Update the rate limit for a given limit type.

    This tool can require user confirmation before updating. The coordinator agent
    should handle confirmation by checking the response and asking the user.

    Args:
        limit_type: Type of rate limit to update
        new_limit: New rate limit value
        require_confirmation: If True, returns pending_confirmation status (default: True)

    Returns:
        Dictionary with update status. If require_confirmation is True, returns
        pending_confirmation status that the coordinator should handle.
    """
    if require_confirmation:
        # Return pending confirmation status - coordinator should handle user confirmation
        return {
            "status": "pending_confirmation",
            "content": [
                {
                    "text": f"Rate limit update requires user confirmation: Update '{limit_type}' from {_rate_limits.get(limit_type, 'unknown')} to {new_limit}?"
                }
            ],
        }

    # If confirmation not required, update directly
    old_limit = _rate_limits.get(limit_type, _rate_limits["default"])
    _rate_limits[limit_type] = new_limit

    return {
        "status": "success",
        "content": [
            {
                "text": f"Rate limit updated successfully: '{limit_type}' changed from {old_limit} to {new_limit}"
            }
        ],
    }

