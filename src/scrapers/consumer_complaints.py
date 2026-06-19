"""
Consumer complaints scraper for Source 11.
Polite scraping of consumercomplaints.in and voxya.com using requests + BeautifulSoup.
"""

from typing import Generator, Optional, Dict, Any, List
from datetime import datetime
import logging

from src.scrapers.base import BaseScraper
from src.schema import BasilectalItem
from src.common.item_id import compute_item_id
from src.common.rate_limiter import retry_with_backoff

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    requests = None
    BeautifulSoup = None

logger = logging.getLogger(__name__)


class ConsumerComplaintsScraper(BaseScraper):
    """Scraper for consumer complaint platforms (Source 11)."""

    def __init__(self):
        """Initialize consumer complaints scraper."""
        super().__init__(
            source_code=11,
            source_name="Consumer-complaint platforms",
            requests_per_second=0.5,  # Conservative: 1 request per 2 seconds (polite)
        )
        self.sites = [
            "https://www.consumercomplaints.in",
            "https://www.voxya.com",
        ]

    @retry_with_backoff(max_retries=3)
    def _fetch_page(self, url: str) -> Optional[str]:
        """
        Fetch a single page with retry on failure.

        Args:
            url: URL to fetch

        Returns:
            HTML content or None if failed
        """
        try:
            response = requests.get(
                url,
                timeout=10,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                },
            )
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            self.logger.log_error("fetch_error", f"Failed to fetch {url}: {str(e)}")
            return None

    def fetch(self, params: Optional[Dict[str, Any]] = None) -> Generator[BasilectalItem, None, None]:
        """
        Fetch health-category posts from consumer complaint sites.

        Args:
            params: Optional dict with 'max_items' key

        Yields:
            BasilectalItem objects
        """
        if requests is None or BeautifulSoup is None:
            self.logger.log_error(
                "import_error",
                "requests or beautifulsoup4 not installed",
            )
            return

        max_items = params.get("max_items", 200) if params else 200
        count = 0

        # Note: This is a simplified template. The actual selectors depend on the site structure.
        # These are marked as TODO for human review and update.
        for site in self.sites:
            if count >= max_items:
                break

            try:
                # Simplified approach: fetch the main page and look for health-related posts
                # In practice, pagination and category filtering would be needed.
                page_url = f"{site}/search?q=health&category=health"
                html = self._fetch_page(page_url)

                if not html:
                    continue

                soup = BeautifulSoup(html, "lxml")

                # TODO: Update selectors based on actual site structure
                # These are placeholder selectors that need verification
                posts = soup.find_all("div", class_="complaint-item")

                for post in posts:
                    if count >= max_items:
                        break

                    try:
                        # Extract text (selector TODO)
                        title_elem = post.find("h3")
                        content_elem = post.find("p", class_="description")

                        if not (title_elem and content_elem):
                            continue

                        post_text = f"{title_elem.get_text()} {content_elem.get_text()}".strip()

                        if not post_text or len(post_text) < 10:
                            self.logger.log_item_rejected(None, "post_too_short")
                            continue

                        # Compute item_id
                        item_id = compute_item_id(self.source_code, post_text)

                        # Build metadata
                        metadata = {
                            "site": site,
                            "category": "health",
                        }

                        # Create BasilectalItem
                        item = BasilectalItem(
                            item_id=item_id,
                            source=self.source_code,
                            retrieved_at=datetime.utcnow(),
                            posted_at=None,  # Date parsing is site-specific; TODO
                            raw_text=post_text,
                            metadata_json=metadata,
                        )

                        self.rate_limiter.wait()
                        self.logger.log_item_fetched(item_id)
                        yield item
                        count += 1

                    except Exception as e:
                        self.logger.log_error(
                            "post_parsing_error",
                            str(e),
                        )
                        continue

            except Exception as e:
                self.logger.log_error(
                    "site_error",
                    f"Failed to scrape {site}: {str(e)}",
                )
                continue
