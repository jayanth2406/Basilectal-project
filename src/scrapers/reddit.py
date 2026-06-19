"""
Reddit scraper for Source 12.
Uses PRAW (Python Reddit API Wrapper) against r/IndiaHealth, r/AskDocsIndia, and health-tagged posts.
"""

from typing import Generator, Optional, Dict, Any, List
from datetime import datetime
import logging
import os

from src.scrapers.base import BaseScraper
from src.schema import BasilectalItem
from src.common.item_id import compute_item_id

try:
    import praw
except ImportError:
    praw = None

logger = logging.getLogger(__name__)


class RedditScraper(BaseScraper):
    """Scraper for Reddit health subreddits (Source 12, acrolectal control)."""

    def __init__(self):
        """Initialize Reddit scraper with credentials from environment variables."""
        super().__init__(
            source_code=12,
            source_name="Reddit (health subreddits)",
            requests_per_second=1.0,
        )
        self.subreddits = ["IndiaHealth", "AskDocsIndia", "india"]

    def _authenticate(self) -> Optional[praw.Reddit]:
        """
        Authenticate with Reddit API using environment variables.

        Required environment variables:
        - REDDIT_CLIENT_ID
        - REDDIT_CLIENT_SECRET
        - REDDIT_USER_AGENT

        Returns:
            praw.Reddit instance if successful, None otherwise
        """
        if praw is None:
            self.logger.log_error("import_error", "praw not installed")
            return None

        try:
            client_id = os.getenv("REDDIT_CLIENT_ID")
            client_secret = os.getenv("REDDIT_CLIENT_SECRET")
            user_agent = os.getenv("REDDIT_USER_AGENT")

            if not all([client_id, client_secret, user_agent]):
                self.logger.log_error(
                    "auth_error",
                    "Missing Reddit credentials in environment variables: "
                    "REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT",
                )
                return None

            reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=user_agent,
            )
            return reddit

        except Exception as e:
            self.logger.log_error("auth_error", f"Reddit authentication failed: {str(e)}")
            return None

    def fetch(self, params: Optional[Dict[str, Any]] = None) -> Generator[BasilectalItem, None, None]:
        """
        Fetch posts from Reddit health subreddits.

        Args:
            params: Optional dict with 'max_items' key

        Yields:
            BasilectalItem objects
        """
        reddit = self._authenticate()
        if reddit is None:
            return

        max_items = params.get("max_items", 200) if params else 200
        count = 0

        try:
            for subreddit_name in self.subreddits:
                if count >= max_items:
                    break

                try:
                    subreddit = reddit.subreddit(subreddit_name)

                    # Get posts (sorted by new, limit pulled per subreddit)
                    posts = subreddit.new(limit=max_items // len(self.subreddits) + 10)

                    for post in posts:
                        if count >= max_items:
                            break

                        try:
                            # Skip stickied/removed posts
                            if post.stickied or post.removed_by_category:
                                continue

                            # Combine title and selftext
                            post_text = f"{post.title}. {post.selftext}".strip()
                            if not post_text or len(post_text) < 10:
                                self.logger.log_item_rejected(None, "post_too_short")
                                continue

                            # Compute item_id
                            item_id = compute_item_id(self.source_code, post_text)

                            # Build metadata
                            metadata = {
                                "subreddit": subreddit_name,
                                "post_id": post.id,
                                "author": str(post.author) if post.author else "[deleted]",
                                "score": post.score,
                                "num_comments": post.num_comments,
                                "is_self": post.is_self,
                            }

                            # Create BasilectalItem
                            item = BasilectalItem(
                                item_id=item_id,
                                source=self.source_code,
                                retrieved_at=datetime.utcnow(),
                                posted_at=datetime.utcfromtimestamp(post.created_utc),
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
                        "subreddit_error",
                        f"Failed to fetch from r/{subreddit_name}: {str(e)}",
                    )
                    continue

        except Exception as e:
            self.logger.log_error("fetch_error", f"Reddit fetch failed: {str(e)}")
