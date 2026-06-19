"""
Deterministic item_id generation.
Format: source_code + ':' + sha256(raw_content)[:16]
This makes fetching idempotent and globally unique.
"""

import hashlib
from typing import Union


def compute_item_id(source_code: Union[str, int], raw_content: str) -> str:
    """
    Generate deterministic item_id from source code and raw content.

    Args:
        source_code: The source identifier (1-13)
        raw_content: The raw text content to hash

    Returns:
        item_id in format "source_code:hexhash[:16]"

    Example:
        >>> compute_item_id(1, "I have fever since two days")
        "1:a3f7b2c1e9d5f4a6"
    """
    source_code = str(source_code).strip()

    # Normalize raw_content: strip whitespace, lower-case, encode to UTF-8
    normalized = raw_content.strip().lower().encode("utf-8")

    # Compute SHA256 and take first 16 hex chars
    hash_obj = hashlib.sha256(normalized)
    hash_hex = hash_obj.hexdigest()[:16]

    return f"{source_code}:{hash_hex}"
