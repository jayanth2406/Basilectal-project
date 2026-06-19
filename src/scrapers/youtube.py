"""
YouTube comments scraper for Source 10.
Uses yt-dlp to extract comments from videos (no API key, no quota).
"""

from typing import Generator, Optional, Dict, Any, List
from datetime import datetime
import logging

from src.scrapers.base import BaseScraper
from src.schema import BasilectalItem
from src.common.item_id import compute_item_id

try:
    import yt_dlp
except ImportError:
    yt_dlp = None

logger = logging.getLogger(__name__)


class YouTubeScraper(BaseScraper):
    """Scraper for YouTube comments on health/home-remedy channels (Source 10)."""

    def __init__(self):
        """Initialize YouTube scraper."""
        super().__init__(
            source_code=10,
            source_name="YouTube (health & home-remedy channels)",
            requests_per_second=0.5,  # Conservative: 1 request per 2 seconds
        )

    def fetch(self, params: Optional[Dict[str, Any]] = None) -> Generator[BasilectalItem, None, None]:
        """
        Fetch comments from YouTube videos.

        Args:
            params: Dict with 'video_urls' (list) and optional 'max_items'

        Yields:
            BasilectalItem objects
        """
        if yt_dlp is None:
            self.logger.log_error(
                "import_error",
                "yt-dlp not installed",
            )
            return

        video_urls = params.get("video_urls", []) if params else []
        max_items = params.get("max_items", 200) if params else 200

        if not video_urls:
            self.logger.log_error(
                "config_error",
                "No video_urls provided in params",
            )
            return

        count = 0
        for video_url in video_urls:
            if count >= max_items:
                break

            try:
                ydl_opts = {
                    "quiet": True,
                    "no_warnings": True,
                    "extract_flat": True,
                    "skip_unavailable_videos": True,
                }

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    # Get video info
                    info = ydl.extract_info(video_url, download=False)

                    # Extract comments (if available)
                    comments = info.get("comments", [])
                    if not comments:
                        self.logger.log_item_rejected(None, "no_comments_available")
                        continue

                    for comment in comments:
                        if count >= max_items:
                            break

                        try:
                            comment_text = comment.get("text", "").strip()
                            if not comment_text:
                                continue

                            # Compute item_id
                            item_id = compute_item_id(self.source_code, comment_text)

                            # Build metadata
                            metadata = {
                                "video_id": info.get("id", ""),
                                "video_title": info.get("title", ""),
                                "channel": info.get("uploader", ""),
                                "author": comment.get("author", ""),
                                "timestamp": comment.get("timestamp", None),
                            }

                            # Create BasilectalItem
                            item = BasilectalItem(
                                item_id=item_id,
                                source=self.source_code,
                                retrieved_at=datetime.utcnow(),
                                posted_at=datetime.utcfromtimestamp(comment.get("timestamp", 0))
                                if comment.get("timestamp")
                                else None,
                                raw_text=comment_text,
                                metadata_json=metadata,
                            )

                            self.rate_limiter.wait()
                            self.logger.log_item_fetched(item_id)
                            yield item
                            count += 1

                        except Exception as e:
                            self.logger.log_error(
                                "comment_parsing_error",
                                str(e),
                            )
                            continue

            except Exception as e:
                self.logger.log_error(
                    "video_fetch_error",
                    f"Failed to fetch comments from {video_url}: {str(e)}",
                )
                continue
