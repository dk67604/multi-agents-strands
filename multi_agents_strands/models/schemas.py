"""Pydantic models for structured outputs and data validation."""

from typing import Literal

from pydantic import BaseModel, Field


class RoutingResult(BaseModel):
    """Result from routing agent - determines Slack channel ID."""

    channel_id: str = Field(description="Slack channel ID where the request should be routed")


class ClassificationResult(BaseModel):
    """Result from question classifier agent - determines question category."""

    category: Literal["platform_access", "rate_limit"] = Field(
        description="Category of the question: platform_access or rate_limit"
    )
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Confidence score for the classification (0.0 to 1.0)",
    )


class GatheringResult(BaseModel):
    """Result from gathering detail agents."""

    details: dict = Field(description="Gathered details as a dictionary")
    missing_fields: list[str] = Field(
        default_factory=list, description="List of fields that are still missing"
    )
    is_complete: bool = Field(
        default=False, description="Whether all required details have been gathered"
    )


class UserConfirmation(BaseModel):
    """User confirmation for actions like rate limit updates."""

    confirmed: bool = Field(description="Whether the user confirmed the action")
    reason: str | None = Field(
        default=None, description="Optional reason for confirmation or rejection"
    )


class PlatformAccessDetails(BaseModel):
    """Structured details for platform access issues."""

    user_id: str | None = Field(default=None, description="User ID experiencing access issues")
    platform: str | None = Field(default=None, description="Platform name")
    access_type: str | None = Field(default=None, description="Type of access (read, write, admin)")
    error_message: str | None = Field(default=None, description="Error message if any")
    timestamp: str | None = Field(default=None, description="When the issue occurred")


class RateLimitDetails(BaseModel):
    """Structured details for rate limit issues."""

    current_limit: int | None = Field(default=None, description="Current rate limit value")
    requested_limit: int | None = Field(default=None, description="Requested new rate limit value")
    limit_type: str | None = Field(default=None, description="Type of rate limit (API, requests, etc.)")
    time_window: str | None = Field(default=None, description="Time window for the limit (e.g., 'per hour')")

