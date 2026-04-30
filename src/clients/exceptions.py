from __future__ import annotations


class ApiError(Exception):
    """Base exception for API-related errors."""


class RateLimitError(ApiError):
    """Raised when API rate limit is reached."""


class TemporaryApiError(ApiError):
    """Raised for transient API/network errors that may succeed on retry."""
