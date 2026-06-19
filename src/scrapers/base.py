"""Base scraper class defining the contract for all source scrapers.
Every scraper exposes a fetch(params) generator yielding schema-conforming records.
"""

from abc import ABC, abstractmethod
from typing import Generator, Dict, Any, Optional
from src.schema import BasilectalItem
from src.common.logging_utils import SourceLogger
from src.common.rate_limiter import RateLimiter


class BaseScraper(ABC):
    """
    Abstract base class for all scrapers.
    Every scraper must implement fetch() as a generator yielding BasilectalItem objects.
    """

    def __init__(
        self,
        source_code: int,
        source_name: str,
        requests_per_second: float = 1.0,
        max_retries: int = 5,
    ):
        """
        Initialize base scraper.

        Args:
            source_code: Source identifier (1-13)
            source_name: Human-readable source name
            requests_per_second: Rate limit (default 1.0 = 1 req/sec)
            max_retries: Maximum retry attempts (default 5)
        """
        self.source_code = source_code
        self.source_name = source_name
        self.rate_limiter = RateLimiter(
            requests_per_second=requests_per_second,
            max_retries=max_retries,
        )
        self.logger = SourceLogger(source_code=source_code)

    @abstractmethod
    def fetch(self, params: Optional[Dict[str, Any]] = None) -> Generator[BasilectalItem, None, None]:
        """
        Fetch items from the source.
        Must be implemented by each scraper.

        Args:
            params: Source-specific parameters (e.g., app_id for Play Store, channel_url for YouTube)

        Yields:
            BasilectalItem objects, one per item fetched
        """
        pass

    def _validate_and_log(self, item: BasilectalItem) -> bool:
        """
        Validate a single item and log the result.

        Args:
            item: The item to validate

        Returns:
            True if valid, False if quarantined
        """
        try:
            # Validation happens automatically in BasilectalItem constructor
            self.logger.log_item_fetched(item.item_id)
            return True
        except Exception as e:
            self.logger.log_item_rejected(
                item_id=getattr(item, "item_id", None),
                reason=f"validation_failed: {str(e)}",
            )
            return False
