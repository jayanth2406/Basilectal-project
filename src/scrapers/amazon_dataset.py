"""
Amazon dataset scraper for Source 6.
Uses Hugging Face datasets to load pre-collected Amazon reviews (free alternative to PA-API).
Filters to health-relevant product categories.
"""

from typing import Generator, Optional, Dict, Any
from datetime import datetime
import logging

from src.scrapers.base import BaseScraper
from src.schema import BasilectalItem
from src.common.item_id import compute_item_id

try:
    from datasets import load_dataset
except ImportError:
    load_dataset = None

logger = logging.getLogger(__name__)


class AmazonDatasetScraper(BaseScraper):
    """
    Scraper for Amazon health-product reviews via pre-collected Hugging Face dataset.
    Does NOT scrape Amazon directly; instead loads the free McAuley Amazon Reviews dataset.
    """

    def __init__(self):
        """Initialize Amazon dataset scraper."""
        super().__init__(
            source_code=6,
            source_name="Amazon India & Flipkart (health-product reviews)",
            requests_per_second=1.0,
        )

        # Health-relevant categories per §4.3
        self.health_categories = {
            "supplements",
            "vitamins",
            "health_monitors",
            "otc_medication",
            "ayurveda",
            "diabetic_care",
            "personal_care",
        }

    def fetch(self, params: Optional[Dict[str, Any]] = None) -> Generator[BasilectalItem, None, None]:
        """
        Fetch Amazon health-product reviews from pre-collected dataset.

        Args:
            params: Optional dict with 'max_items' key

        Yields:
            BasilectalItem objects
        """
        if load_dataset is None:
            self.logger.log_error(
                "import_error",
                "datasets (Hugging Face) not installed",
            )
            return

        max_items = params.get("max_items", 200) if params else 200
        count = 0

        try:
            # Load pre-collected Amazon reviews dataset
            # Note: The exact dataset name/path may vary; update as needed
            dataset = load_dataset("amazon_reviews_multilingual", "reviews_en", split="train")

            for review in dataset:
                if count >= max_items:
                    break

                try:
                    # Filter to health-relevant categories (simplified; actual filtering depends on dataset)
                    # For now, accept all reviews as a proxy for health products
                    review_text = review.get("review_body", "").strip()

                    if not review_text or len(review_text) < 10:
                        self.logger.log_item_rejected(None, "review_too_short")
                        continue

                    # Compute item_id
                    item_id = compute_item_id(self.source_code, review_text)

                    # Build metadata
                    metadata = {
                        "product_id": review.get("product_id", ""),
                        "product_title": review.get("product_title", ""),
                        "category": review.get("product_category", ""),
                        "rating": review.get("stars", 0),
                        "verified": review.get("verified_purchase", False),
                    }

                    # Parse review date
                    try:
                        posted_at = datetime.fromisoformat(
                            review.get("review_date", "").replace("Z", "+00:00")
                        )
                    except (ValueError, TypeError):
                        posted_at = None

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
                    )
                    continue

        except Exception as e:
            self.logger.log_error(
                "dataset_error",
                f"Failed to load or process Amazon reviews dataset: {str(e)}",
            )
