"""
Compute pass rates from the completed tagging sheet.
Reads the Excel file, computes per-source and joint pass rates, and outputs markdown table.
"""

import argparse
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd

def load_tagging_sheet(excel_path: str) -> pd.DataFrame:
    """
    Load the completed tagging sheet.

    Args:
        excel_path: Path to the Excel file

    Returns:
        DataFrame with columns: item_id, source, is_monolingual_english, is_health_relevant, has_2plus_basilectal_features
    """
    df = pd.read_excel(excel_path, sheet_name="Tagging")
    
    # Clean: convert yes/no to boolean
    tag_cols = [
        "is_monolingual_english",
        "is_health_relevant",
        "has_2plus_basilectal_features",
    ]
    for col in tag_cols:
        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
            .str.lower()
            .map({"yes": True, "no": False})
        )
    
    return df


def compute_pass_rates(df: pd.DataFrame) -> Dict[str, Dict[str, float]]:
    """
    Compute pass rates per source and joint.

    Args:
        df: Tagging sheet DataFrame

    Returns:
        Dict mapping source ID (or "JOINT") to counts and rates.
    """
    results = {}

    # Per-source pass rates
    for source in sorted(df["source"].unique()):
        source_df = df[df["source"] == source]
        total = len(source_df)

        joint_mask = (
            (source_df["is_monolingual_english"] == True)
            & (source_df["is_health_relevant"] == True)
            & (source_df["has_2plus_basilectal_features"] == True)
        )

        results[f"Source {source}"] = _rate_row(source_df, joint_mask, total)

    # Joint pass rate (all sources combined)
    total_all = len(df)
    joint_mask_all = (
        (df["is_monolingual_english"] == True)
        & (df["is_health_relevant"] == True)
        & (df["has_2plus_basilectal_features"] == True)
    )
    results["JOINT"] = _rate_row(df, joint_mask_all, total_all)

    return results


def _rate_row(df: pd.DataFrame, joint_mask: pd.Series, total: int) -> Dict[str, float]:
    """Build one count/rate row for the report."""
    def pct(count: int) -> float:
        return (count / total * 100) if total > 0 else 0.0

    mono = int((df["is_monolingual_english"] == True).sum())
    health = int((df["is_health_relevant"] == True).sum())
    features = int((df["has_2plus_basilectal_features"] == True).sum())
    joint = int(joint_mask.sum())

    return {
        "total": total,
        "mono_passed": mono,
        "mono_rate": pct(mono),
        "health_passed": health,
        "health_rate": pct(health),
        "features_passed": features,
        "features_rate": pct(features),
        "joint_passed": joint,
        "joint_rate": pct(joint),
    }


def compute_refined_target_n(
    joint_pass_rate: float,
    desired_filtered_n: int = 7500,
) -> int:
    """
    Compute refined target N using the formula from §4.1:
    target_N_raw ~= desired_filtered_N / joint_pass_rate

    Args:
        joint_pass_rate: Joint pass rate (0-100)
        desired_filtered_n: Desired number of filtered items (default 7500)

    Returns:
        Refined target N (raw, pre-filter)
    """
    if joint_pass_rate == 0:
        return desired_filtered_n * 20  # Conservative default

    return int(desired_filtered_n / (joint_pass_rate / 100))


def generate_markdown_table(
    pass_rates: Dict[str, Dict[str, float]],
    refined_target_n: int,
) -> str:
    """
    Generate markdown table with pass-rate results.

    Args:
        pass_rates: Dict from compute_pass_rates()
        refined_target_n: Refined target N

    Returns:
        Markdown table string
    """
    lines = [
        "# Pass-Rate Table: Week 1 Pilot Results",
        "",
        "| Source | Monolingual English | Health Relevant | 2+ Basilectal Features | Joint Pass Rate |",
        "|--------|:--:|:--:|:--:|:--:|",
    ]

    flagged_sources = []
    for source_name, row in sorted(pass_rates.items()):
        if source_name == "JOINT":
            continue
        if row["joint_rate"] < 5:
            flagged_sources.append(source_name)
        lines.append(
            "| "
            f"{source_name} | "
            f"{int(row['mono_passed'])}/{int(row['total'])} ({row['mono_rate']:.1f}%) | "
            f"{int(row['health_passed'])}/{int(row['total'])} ({row['health_rate']:.1f}%) | "
            f"{int(row['features_passed'])}/{int(row['total'])} ({row['features_rate']:.1f}%) | "
            f"{int(row['joint_passed'])}/{int(row['total'])} ({row['joint_rate']:.1f}%) |"
        )

    joint = pass_rates["JOINT"]
    lines.append(
        "| "
        f"**JOINT** | "
        f"**{int(joint['mono_passed'])}/{int(joint['total'])} ({joint['mono_rate']:.1f}%)** | "
        f"**{int(joint['health_passed'])}/{int(joint['total'])} ({joint['health_rate']:.1f}%)** | "
        f"**{int(joint['features_passed'])}/{int(joint['total'])} ({joint['features_rate']:.1f}%)** | "
        f"**{int(joint['joint_passed'])}/{int(joint['total'])} ({joint['joint_rate']:.1f}%)** |"
    )

    if flagged_sources:
        flag_lines = [
            f"- {source}: [TODO: human] Add one-line justification or drop/replace source."
            for source in flagged_sources
        ]
    else:
        flag_lines = ["None."]

    lines.extend(
        [
            "",
            "## Refined Target N",
            f"Based on joint pass rate, refined target N(raw) = {refined_target_n:,}",
            "",
            "**Sources flagged (joint pass rate < 5%)**:",
            *flag_lines,
            "",
        ]
    )

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Compute pass rates from completed tagging sheet"
    )
    parser.add_argument(
        "--tagging-sheet",
        default="data/pilot/tagging_sheet.xlsx",
        help="Path to completed tagging Excel file",
    )
    parser.add_argument(
        "--output",
        default="data/pilot/pass_rates_report.md",
        help="Path to output markdown report",
    )

    args = parser.parse_args()

    tagging_sheet_path = Path(args.tagging_sheet)
    if not tagging_sheet_path.exists():
        print(f"Error: {tagging_sheet_path} not found")
        print("Please run: uv run python -m pilot.make_tagging_sheet")
        print("Then tag the items in the Excel file and re-run this script.")
        return

    # Load and compute
    print(f"Loading tagging sheet: {tagging_sheet_path}")
    df = load_tagging_sheet(str(tagging_sheet_path))

    print(f"Computing pass rates for {len(df)} items...")
    pass_rates = compute_pass_rates(df)

    # Extract joint pass rate
    joint_pass_rate = pass_rates["JOINT"]["joint_rate"]

    # Compute refined target N
    refined_target_n = compute_refined_target_n(joint_pass_rate)

    # Generate markdown table
    markdown = generate_markdown_table(pass_rates, refined_target_n)

    # Write report
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(markdown)

    print(f"\nReport written to: {output_path}\n")
    print(markdown)
    print(f"\n{'='*70}")
    print(f"ACTION ITEMS:")
    print(f"{'='*70}")
    print(f"1. Review the pass-rate table above")
    print(f"2. For sources with <5% joint pass rate, add a 1-line justification")
    print(f"3. Update {args.output} with those justifications")
    print(f"4. Hand to Jayanth for the source registry")


if __name__ == "__main__":
    main()
