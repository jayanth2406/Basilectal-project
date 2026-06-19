"""
Rate limiter with exponential backoff for Web scraping.
Enforces per-source 1 request/sec default + exponential backoff on 429/5xx.
Hard max 5 retries per item per §4.3.
"""

import time
import asyncio
from typing import Callable, Any
from tenacity import (
    retry,
    wait_exponential,
    stop_after_attempt,
    retry_if_exception,
)
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """Per-source rate limiter with configurable RPS and exponential backoff."""

    def __init__(self, requests_per_second: float = 1.0, max_retries: int = 5):
        """
        Initialize rate limiter.

        Args:
            requests_per_second: Target rate (default 1.0 = 1 request/sec)
            max_retries: Maximum retry attempts on transient failures (default 5)
        """
        self.min_interval = 1.0 / requests_per_second
        self.last_request_time = 0.0
        self.max_retries = max_retries

    def wait(self):
        """Block until the next request is allowed."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request_time = time.time()

    async def wait_async(self):
        """Async version: yield until the next request is allowed."""
        elapsed = time.time() - self.last_request_time
        if elapsed < self.min_interval:
            await asyncio.sleep(self.min_interval - elapsed)
        self.last_request_time = time.time()


def should_retry(exception: Exception) -> bool:
    """
    Determine if an exception warrants a retry.
    Retries on HTTP 429 (rate limit), 5xx (server error), timeouts, connection errors.
    """
    import requests

    if isinstance(exception, requests.exceptions.Timeout):
        return True
    if isinstance(exception, requests.exceptions.ConnectionError):
        return True
    if isinstance(exception, requests.exceptions.HTTPError):
        status = exception.response.status_code
        return status == 429 or status >= 500
    return False


def retry_with_backoff(max_retries: int = 5):
    """
    Decorator factory for exponential backoff retry strategy.
    Retries with exponential backoff: 1s, 2s, 4s, 8s, 16s (max 32s).
    """

    def decorator(func: Callable) -> Callable:
        @retry(
            wait=wait_exponential(multiplier=1, min=1, max=32),
            stop=stop_after_attempt(max_retries),
            retry=retry_if_exception(should_retry),
            reraise=True,
        )
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)

        return wrapper

    return decorator
