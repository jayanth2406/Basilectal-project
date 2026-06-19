"""
Pilot driver: orchestrates all 12 scrapers to pull exactly 200 items per source.
Runs per-person (e.g., python -m src.run_pilot --sources play_store).
"""

import argparse
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional
import yaml

from src.scrapers.play_store import PlayStoreScraper
from src.scrapers.youtube import YouTubeScraper
from src.scrapers.reddit import RedditScraper
from src.scrapers.consumer_complaints import ConsumerComplaintsScraper
from src.scrapers.amazon_dataset import AmazonDatasetScraper
from src.common.io_utils import CorpusIO
from src.schema import BasilectalItem

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def load_config(config_dir: str = "config") -> Dict[str, Any]:
    """Load configuration from YAML files."""
    config = {}

    # Load sources
    sources_path = Path(config_dir) / "sources.yaml"
    if sources_path.exists():
        with open(sources_path, "r") as f:
            config["sources"] = yaml.safe_load(f)

    # Load Play Store apps
    apps_path = Path(config_dir) / "play_store_apps.yaml"
    if apps_path.exists():
        with open(apps_path, "r") as f:
            config["play_store_apps"] = yaml.safe_load(f)

    # Load YouTube videos
    youtube_path = Path(config_dir) / "youtube_videos.yaml"
    if youtube_path.exists():
        with open(youtube_path, "r") as f:
            config["youtube_videos"] = yaml.safe_load(f)

    return config


def run_play_store_pilot(
    config: Dict[str, Any],
    output_subdir: str = "pilot",
    source_codes: Optional[set[int]] = None,
) -> Dict[int, list[BasilectalItem]]:
    """Run Play Store scrapers for Sources 1–5, 7–9."""
    results = {}
    play_store_config = config.get("play_store_apps", {}).get("play_store_apps", {})

    source_app_mapping = {
        1: "tata_1mg",
        2: "pharmeasy",
        3: "practo",
        4: "apollo_247",
        5: "netmeds",
        7: "sharechat",
        8: "moj",
        9: "dailyhunt",
    }

    for source_code, app_key in source_app_mapping.items():
        if source_codes is not None and source_code not in source_codes:
            continue
        try:
            app_config = play_store_config.get(app_key, {})
            package_id = app_config.get("package_id", "")

            if "[TODO" in package_id or not package_id:
                logger.warning(
                    f"Source {source_code} ({app_key}): package_id not configured. "
                    f"Skipping. Please set play_store_apps.yaml."
                )
                results[source_code] = []
                continue

            logger.info(f"Scraping Source {source_code} ({app_key}, package: {package_id})")
            scraper = PlayStoreScraper(source_code=source_code, app_package_id=package_id)

            items = list(scraper.fetch(params={"max_items": 200}))
            results[source_code] = items

            logger.info(f"  -> Fetched {len(items)} items")

            # Write to Parquet
            if items:
                io = CorpusIO()
                io.write_parquet(items, source_code, output_dir=output_subdir)

        except Exception as e:
            logger.error(f"Error scraping Source {source_code}: {str(e)}")
            results[source_code] = []

    return results


def run_youtube_pilot(config: Dict[str, Any], output_subdir: str = "pilot") -> Dict[int, List[BasilectalItem]]:
    """Run YouTube scraper for Source 10."""
    results = {}

    try:
        youtube_config = config.get("youtube_videos", {})
        youtube_config = youtube_config.get("youtube_sources", youtube_config)
        video_urls = youtube_config.get("videos", [])
        channel_urls = youtube_config.get("channels", [])

        all_urls = video_urls + channel_urls

        if any("[TODO" in str(u) for u in all_urls) or not all_urls:
            logger.warning(
                "Source 10 (YouTube): video/channel URLs not configured. "
                "Skipping. Please set youtube_videos.yaml."
            )
            results[10] = []
            return results

        logger.info(f"Scraping Source 10 (YouTube) with {len(all_urls)} URLs")
        scraper = YouTubeScraper()

        items = list(scraper.fetch(params={"video_urls": all_urls, "max_items": 200}))
        results[10] = items

        logger.info(f"  -> Fetched {len(items)} items")

        # Write to Parquet
        if items:
            io = CorpusIO()
            io.write_parquet(items, 10, output_dir=output_subdir)

    except Exception as e:
        logger.error(f"Error scraping Source 10 (YouTube): {str(e)}")
        results[10] = []

    return results


def run_reddit_pilot(output_subdir: str = "pilot") -> Dict[int, List[BasilectalItem]]:
    """Run Reddit scraper for Source 12."""
    results = {}

    try:
        logger.info("Scraping Source 12 (Reddit)")
        scraper = RedditScraper()

        items = list(scraper.fetch(params={"max_items": 200}))
        results[12] = items

        logger.info(f"  -> Fetched {len(items)} items")

        # Write to Parquet
        if items:
            io = CorpusIO()
            io.write_parquet(items, 12, output_dir=output_subdir)

    except Exception as e:
        logger.error(f"Error scraping Source 12 (Reddit): {str(e)}")
        results[12] = []

    return results


def run_consumer_complaints_pilot(output_subdir: str = "pilot") -> Dict[int, List[BasilectalItem]]:
    """Run consumer complaints scraper for Source 11."""
    results = {}

    try:
        logger.info("Scraping Source 11 (Consumer complaints)")
        scraper = ConsumerComplaintsScraper()

        items = list(scraper.fetch(params={"max_items": 200}))
        results[11] = items

        logger.info(f"  -> Fetched {len(items)} items")

        # Write to Parquet
        if items:
            io = CorpusIO()
            io.write_parquet(items, 11, output_dir=output_subdir)

    except Exception as e:
        logger.error(f"Error scraping Source 11 (Consumer complaints): {str(e)}")
        results[11] = []

    return results


def run_amazon_pilot(output_subdir: str = "pilot") -> Dict[int, List[BasilectalItem]]:
    """Run Amazon dataset scraper for Source 6."""
    results = {}

    try:
        logger.info("Scraping Source 6 (Amazon dataset)")
        scraper = AmazonDatasetScraper()

        items = list(scraper.fetch(params={"max_items": 200}))
        results[6] = items

        logger.info(f"  -> Fetched {len(items)} items")

        # Write to Parquet
        if items:
            io = CorpusIO()
            io.write_parquet(items, 6, output_dir=output_subdir)

    except Exception as e:
        logger.error(f"Error scraping Source 6 (Amazon): {str(e)}")
        results[6] = []

    return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Run the source-sampling pilot: fetch 200 items per source."
    )
    parser.add_argument(
        "--sources",
        nargs="+",
        default=["all"],
        choices=[
            "all",
            "play_store",
            "play_store_health",
            "play_store_social",
            "youtube",
            "reddit",
            "consumer_complaints",
            "amazon",
        ],
        help="Which sources to scrape (default: all)",
    )
    parser.add_argument(
        "--config-dir",
        default="config",
        help="Path to config directory (default: config/)",
    )

    args = parser.parse_args()

    config = load_config(config_dir=args.config_dir)
    all_results = {}

    logger.info("=" * 70)
    logger.info("BASILECTAL PROJECT: WEEK 1 SOURCE-SAMPLING PILOT")
    logger.info("=" * 70)

    if "all" in args.sources or "play_store" in args.sources:
        logger.info("\n[1/5] Play Store scrapers (Sources 1–5, 7–9)")
        all_results.update(run_play_store_pilot(config))
    else:
        if "play_store_health" in args.sources:
            logger.info("\n[1/5] Play Store health apps (Sources 1–5)")
            all_results.update(run_play_store_pilot(config, source_codes={1, 2, 3, 4, 5}))

        if "play_store_social" in args.sources:
            logger.info("\n[1/5] Play Store social/general apps (Sources 7–9)")
            all_results.update(run_play_store_pilot(config, source_codes={7, 8, 9}))

    if "all" in args.sources or "youtube" in args.sources:
        logger.info("\n[2/5] YouTube scraper (Source 10)")
        all_results.update(run_youtube_pilot(config))

    if "all" in args.sources or "reddit" in args.sources:
        logger.info("\n[3/5] Reddit scraper (Source 12)")
        all_results.update(run_reddit_pilot())

    if "all" in args.sources or "consumer_complaints" in args.sources:
        logger.info("\n[4/5] Consumer complaints scraper (Source 11)")
        all_results.update(run_consumer_complaints_pilot())

    if "all" in args.sources or "amazon" in args.sources:
        logger.info("\n[5/5] Amazon dataset scraper (Source 6)")
        all_results.update(run_amazon_pilot())

    logger.info("\n" + "=" * 70)
    logger.info("PILOT SUMMARY")
    logger.info("=" * 70)

    total_items = 0
    for source_code in sorted(all_results.keys()):
        items = all_results[source_code]
        logger.info(f"Source {source_code:2d}: {len(items):4d} items")
        total_items += len(items)

    logger.info(f"TOTAL: {total_items} items")
    logger.info("\nNext steps:")
    logger.info("1. Review data in data/pilot/ (Parquet files)")
    logger.info("2. Run: uv run python -m pilot.make_tagging_sheet")
    logger.info("3. Manual tagging in the generated Excel file")
    logger.info("4. Run: uv run python -m src.compute_pass_rates")


if __name__ == "__main__":
    main()
