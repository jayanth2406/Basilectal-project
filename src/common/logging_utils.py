"""
Per-source logging utilities.
Logs scraping metrics (items fetched, rejected, rate-limit hits) to JSONL per source per day.
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any


class SourceLogger:
    """Per-source event logger writing to logs/scrape_{source}_{date}.jsonl"""

    def __init__(self, source_code: str, logs_dir: str = "logs"):
        """
        Initialize logger for a source.

        Args:
            source_code: Source identifier (1-13 or source name)
            logs_dir: Directory to write logs to (default: logs/)
        """
        self.source_code = str(source_code)
        self.logs_dir = Path(logs_dir)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        # Create the log file path: logs/scrape_{source}_{date}.jsonl
        date_str = datetime.utcnow().strftime("%Y%m%d")
        self.log_file = self.logs_dir / f"scrape_{self.source_code}_{date_str}.jsonl"

        # Python logging setup (for debug output)
        self.logger = logging.getLogger(f"source_{self.source_code}")

    def log_event(self, event_type: str, **details):
        """
        Log an event to the JSONL file and to Python logging.

        Args:
            event_type: Type of event (e.g., 'item_fetched', 'item_rejected', 'rate_limit_hit')
            **details: Additional fields to log (e.g., item_id, reason, status_code)

        Example:
            logger.log_event('item_fetched', item_id='1:abc123', status=200)
            logger.log_event('item_rejected', item_id='1:def456', reason='validation_failed')
        """
        event_record = {
            "timestamp": datetime.utcnow().isoformat(),
            "source": self.source_code,
            "event_type": event_type,
            **details,
        }

        # Write to JSONL
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(event_record) + "\n")

        # Also log to Python logger
        self.logger.info(f"{event_type}: {json.dumps(details)}")

    def log_item_fetched(self, item_id: str, status_code: int = 200, size_bytes: int = 0):
        """Log successful item fetch."""
        self.log_event(
            "item_fetched",
            item_id=item_id,
            status_code=status_code,
            size_bytes=size_bytes,
        )

    def log_item_rejected(self, item_id: Optional[str], reason: str):
        """Log rejected item with reason code."""
        self.log_event("item_rejected", item_id=item_id, reason=reason)

    def log_rate_limit_hit(self, retry_after: Optional[int] = None, attempt: int = 1):
        """Log HTTP 429 rate limit."""
        self.log_event(
            "rate_limit_hit",
            retry_after=retry_after,
            attempt=attempt,
        )

    def log_error(self, error_type: str, message: str, item_id: Optional[str] = None):
        """Log an error."""
        self.log_event(
            "error",
            error_type=error_type,
            message=message,
            item_id=item_id,
        )

    def get_summary(self) -> Dict[str, Any]:
        """Read the log file and return summary statistics."""
        if not self.log_file.exists():
            return {
                "source": self.source_code,
                "items_fetched": 0,
                "items_rejected": 0,
                "rate_limit_hits": 0,
                "errors": 0,
            }

        stats = {
            "source": self.source_code,
            "items_fetched": 0,
            "items_rejected": 0,
            "rate_limit_hits": 0,
            "errors": 0,
            "rejection_reasons": {},
        }

        with open(self.log_file, "r", encoding="utf-8") as f:
            for line in f:
                record = json.loads(line.strip())
                event_type = record.get("event_type")

                if event_type == "item_fetched":
                    stats["items_fetched"] += 1
                elif event_type == "item_rejected":
                    stats["items_rejected"] += 1
                    reason = record.get("reason", "unknown")
                    stats["rejection_reasons"][reason] = (
                        stats["rejection_reasons"].get(reason, 0) + 1
                    )
                elif event_type == "rate_limit_hit":
                    stats["rate_limit_hits"] += 1
                elif event_type == "error":
                    stats["errors"] += 1

        return stats
