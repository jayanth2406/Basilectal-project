"""
Tagging sheet generator: reads pilot Parquet files and generates Excel sheet for manual tagging.
"""

import argparse
from pathlib import Path
from typing import List

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

from src.common.io_utils import CorpusIO
from src.schema import BasilectalItem


def create_tagging_sheet(
    output_file: str = "data/pilot/tagging_sheet.xlsx",
    pilot_dir: str = "data/pilot",
) -> Path:
    """
    Generate Excel tagging sheet from pilot Parquet files.

    Columns: item_id, source, raw_text, [3 empty tag columns], notes

    Args:
        output_file: Path to output Excel file
        pilot_dir: Directory containing pilot Parquet files

    Returns:
        Path to generated file
    """
    output_path = Path(output_file)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Collect all items from pilot Parquet files
    io = CorpusIO()
    pilot_path = Path(pilot_dir)
    all_items = []

    if pilot_path.exists():
        for parquet_file in sorted(pilot_path.glob("source_*.parquet")):
            items = io.read_parquet(
                source_code=int(parquet_file.stem.split("_")[1]),
                output_dir="pilot",
            )
            all_items.extend(items)

    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Tagging"

    # Header row
    headers = [
        "item_id",
        "source",
        "raw_text",
        "is_monolingual_english",
        "is_health_relevant",
        "has_2plus_basilectal_features",
        "notes",
    ]

    # Style header row
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF")

    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col_idx, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    # Add data rows
    for row_idx, item in enumerate(all_items, start=2):
        ws.cell(row=row_idx, column=1, value=item.item_id)
        ws.cell(row=row_idx, column=2, value=item.source)
        ws.cell(row=row_idx, column=3, value=item.raw_text)
        # Columns 4–6 left empty for tagging
        # Column 7 (notes) left empty

    # Set column widths
    ws.column_dimensions["A"].width = 20  # item_id
    ws.column_dimensions["B"].width = 8   # source
    ws.column_dimensions["C"].width = 50  # raw_text
    ws.column_dimensions["D"].width = 20  # is_monolingual_english
    ws.column_dimensions["E"].width = 20  # is_health_relevant
    ws.column_dimensions["F"].width = 25  # has_2plus_basilectal_features
    ws.column_dimensions["G"].width = 25  # notes

    # Add data validation for tag columns (yes/no dropdowns)
    dv_yes_no = DataValidation(
        type="list",
        formula1='"yes,no"',
        allow_blank=True,
    )
    ws.add_data_validation(dv_yes_no)

    # Apply validation to tag columns (D, E, F)
    for row in range(2, len(all_items) + 2):
        for col in ["D", "E", "F"]:
            dv_yes_no.add(ws[f"{col}{row}"])

    # Freeze header row
    ws.freeze_panes = "A2"

    # Save workbook
    wb.save(output_path)
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Generate tagging sheet for pilot data")
    parser.add_argument(
        "--output",
        default="data/pilot/tagging_sheet.xlsx",
        help="Output Excel file (default: data/pilot/tagging_sheet.xlsx)",
    )
    parser.add_argument(
        "--pilot-dir",
        default="data/pilot",
        help="Directory with pilot Parquet files (default: data/pilot)",
    )

    args = parser.parse_args()

    output_path = create_tagging_sheet(
        output_file=args.output,
        pilot_dir=args.pilot_dir,
    )

    print(f"Tagging sheet created: {output_path}")
    print(f"\nInstructions:")
    print(f"1. Open the Excel file: {output_path}")
    print(f"2. For each row, fill in the three tag columns with 'yes' or 'no':")
    print(f"   - is_monolingual_english: Is the text monolingual English?")
    print(f"   - is_health_relevant: Does it express a health info need or symptom?")
    print(f"   - has_2plus_basilectal_features: Does it exhibit 2+ basilectal features?")
    print(f"3. Save the file when done")
    print(f"4. Run: uv run python -m src.compute_pass_rates --tagging-sheet {args.output}")


if __name__ == "__main__":
    main()
