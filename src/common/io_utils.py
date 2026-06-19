"""
I/O utilities for Parquet and JSONL serialization.
Handles per-source partitioning and schema validation.
"""

import json
from pathlib import Path
from typing import List, Iterator, Dict, Any, Optional
import pandas as pd
import pyarrow.parquet as pq
import pyarrow as pa

from src.schema import BasilectalItem, QuarantineRecord


class CorpusIO:
    """Handle reading/writing corpus data in Parquet format, partitioned by source."""

    def __init__(self, data_dir: str = "data"):
        """
        Initialize I/O handler.

        Args:
            data_dir: Base directory for corpus data (default: data/)
        """
        self.data_dir = Path(data_dir)
        self.raw_dir = self.data_dir / "raw"
        self.pilot_dir = self.data_dir / "pilot"
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.pilot_dir.mkdir(parents=True, exist_ok=True)

    def write_parquet(
        self,
        items: List[BasilectalItem],
        source_code: int,
        output_dir: Optional[str] = None,
    ) -> Path:
        """
        Write items to Parquet, one file per source.

        Args:
            items: List of validated BasilectalItem objects
            source_code: Source identifier (1-13)
            output_dir: Subdirectory within data/ (default: raw/)

        Returns:
            Path to written Parquet file
        """
        target_dir = self.raw_dir if output_dir is None else self.data_dir / output_dir
        target_dir.mkdir(parents=True, exist_ok=True)

        # Convert to list of dicts
        records = [item.dict() for item in items]

        # Create DataFrame and write Parquet
        df = pd.DataFrame(records)
        output_path = target_dir / f"source_{source_code:02d}.parquet"

        df.to_parquet(output_path, index=False, compression="snappy")
        return output_path

    def read_parquet(self, source_code: int, output_dir: Optional[str] = None) -> List[BasilectalItem]:
        """
        Read items from Parquet for a given source.

        Args:
            source_code: Source identifier (1-13)
            output_dir: Subdirectory within data/ (default: raw/)

        Returns:
            List of BasilectalItem objects
        """
        target_dir = self.raw_dir if output_dir is None else self.data_dir / output_dir
        parquet_path = target_dir / f"source_{source_code:02d}.parquet"

        if not parquet_path.exists():
            return []

        df = pd.read_parquet(parquet_path)
        items = [BasilectalItem(**row.to_dict()) for _, row in df.iterrows()]
        return items

    def write_jsonl(
        self,
        items: List[BasilectalItem],
        output_path: str,
    ) -> Path:
        """
        Write items to JSONL format.

        Args:
            items: List of validated BasilectalItem objects
            output_path: Path to output JSONL file (relative to data_dir)

        Returns:
            Path to written JSONL file
        """
        full_path = self.data_dir / output_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        with open(full_path, "w", encoding="utf-8") as f:
            for item in items:
                f.write(item.json() + "\n")

        return full_path

    def read_jsonl(self, input_path: str) -> List[BasilectalItem]:
        """
        Read items from JSONL format.

        Args:
            input_path: Path to JSONL file (relative to data_dir)

        Returns:
            List of BasilectalItem objects
        """
        full_path = self.data_dir / input_path

        if not full_path.exists():
            return []

        items = []
        with open(full_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    item = BasilectalItem(**json.loads(line))
                    items.append(item)

        return items

    def write_quarantine(
        self,
        records: List[QuarantineRecord],
        output_path: str = "quarantine/failed_items.jsonl",
    ) -> Path:
        """
        Write quarantine records for items that failed validation.

        Args:
            records: List of QuarantineRecord objects
            output_path: Path to output quarantine file

        Returns:
            Path to written quarantine file
        """
        full_path = self.data_dir / output_path
        full_path.parent.mkdir(parents=True, exist_ok=True)

        with open(full_path, "a", encoding="utf-8") as f:
            for record in records:
                f.write(record.json() + "\n")

        return full_path
