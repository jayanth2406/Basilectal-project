"""
Play Store reviews scraper for Sources 1–5 (health apps) and 7–9 (social apps).
Uses google-play-scraper Python package. Parameterized by app package ID.
"""

from typing import Generator, Optional, Dict, Any
from datetime import datetime
import logging

from src.scrapers.base import BaseScraper
from src.schema import BasilectalItem
from src.common.item_id import compute_item_id

try:
    from google_play_scraper import reviews_all
except ImportError:
    reviews_all = None

logger = logging.getLogger(__name__)


class PlayStoreScraper(BaseScraper):
    """Scraper for Play Store reviews from Sources 1–5 and 7–9."""

    def __init__(self, source_code: int, app_package_id: str):
        """
        Initialize Play Store scraper.

        Args:
            source_code: Source identifier (1-5, 7-9)
            app_package_id: Package ID (e.g., "com.tml1mg" for Tata 1mg)
        """
        source_names = {
            1: "Tata 1mg",
            2: "PharmEasy",
            3: "Practo",
            4: "Apollo 24|7",
            5: "Netmeds",
            7: "ShareChat",
            8: "Moj",
            9: "Dailyhunt",
        }
        super().__init__(
            source_code=source_code,
            source_name=source_names.get(source_code, f"Play Store App {source_code}"),
            requests_per_second=1.0,  # Conservative rate limit
        )
        self.app_package_id = app_package_id

    def fetch(self, params: Optional[Dict[str, Any]] = None) -> Generator[BasilectalItem, None, None]:
        """
        Fetch reviews from Play Store app.

        Args:
            params: Optional dict with 'max_items' key to limit results

        Yields:
            BasilectalItem objects
        """
        if reviews_all is None:
            self.logger.log_error(
                "import_error",
                "google-play-scraper not installed",
            )
            return

        max_items = params.get("max_items", 200) if params else 200

        try:
            # Fetch reviews sorted by most recent first
            reviews = reviews_all(
                self.app_package_id,
                sleep_milliseconds=1000,  # Rate limiting: 1 sec between requests
                lang="en",
                country="in",
            )

            count = 0
            for review in reviews:
                if count >= max_items:
                    break

                try:
                    # Extract fields from review dict
                    review_text = review.get("content", "").strip()
                    if not review_text:
                        self.logger.log_item_rejected(None, "empty_review_text")
                        continue

                    # Parse review date
                    try:
                        posted_at = datetime.fromisoformat(
                            review.get("at", "").replace("Z", "+00:00")
                        )
                    except (ValueError, TypeError):
                        posted_at = datetime.utcnow()

                    # Compute item_id
                    item_id = compute_item_id(self.source_code, review_text)

                    # Build metadata
                    metadata = {
                        "reviewer_name": review.get("userName", ""),
                        "app_version": review.get("reviewCreatedVersion", ""),
                        "rating": review.get("score", 0),
                        "helpful_count": review.get("thumbsUpCount", 0),
                    }

                    # Create BasilectalItem
                    item = BasilectalItem(
                        item_id=item_id,
                        source=self.source_code,
                        retrieved_at=datetime.utcnow(),
                        posted_at=posted_at,
                        raw_text=review_text,
                        metadata_json=metadata,
                    )

                    self.rate_limiter.wait()
                    self.logger.log_item_fetched(item_id)
                    yield item
                    count += 1

                except Exception as e:
                    self.logger.log_error(
                        "review_parsing_error",
                        str(e),
                        item_id=None,
                    )
                    continue

        except Exception as e:
            self.logger.log_error(
                "scrape_error",
                f"Failed to fetch reviews for app {self.app_package_id}: {str(e)}",
            )
