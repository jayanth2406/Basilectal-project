.PHONY: help install pilot pilot-all tagging-sheet pass-rates irb-draft readme \
         clean clean-data lint test

help:
	@echo "Basilectal Project: Week 1 Build Targets"
	@echo "=========================================="
	@echo ""
	@echo "Setup:"
	@echo "  make install              - Install Python dependencies"
	@echo ""
	@echo "Pilot Data Collection:"
	@echo "  make pilot-all            - Run all 12 scrapers (full pilot)"
	@echo "  make pilot-play-store     - Run Play Store scrapers (Sources 1–5, 7–9)"
	@echo "  make pilot-play-store-health - Run Play Store health apps (Sources 1–5)"
	@echo "  make pilot-play-store-social - Run Play Store social apps (Sources 7–9)"
	@echo "  make pilot-youtube        - Run YouTube scraper (Source 10)"
	@echo "  make pilot-reddit         - Run Reddit scraper (Source 12)"
	@echo "  make pilot-consumer       - Run consumer complaints scraper (Source 11)"
	@echo "  make pilot-amazon         - Run Amazon dataset scraper (Source 6)"
	@echo ""
	@echo "Per-Person Targets (for parallel work):"
	@echo "  make pilot-amit           - Amit: Play Store health apps (Sources 1-5)"
	@echo "  make pilot-sarthak        - Sarthak: ShareChat/Moj/Dailyhunt (7–9) + Consumer (11)"
	@echo "  make pilot-vinay          - Vinay: Amazon (6), YouTube (10), Reddit (12)"
	@echo ""
	@echo "Post-Collection:"
	@echo "  make tagging-sheet        - Generate Excel tagging sheet"
	@echo "  make pass-rates           - Compute pass rates from tagged data"
	@echo "  make irb-draft            - (Reminder: draft is in irb/)"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean                - Remove logs and temporary files"
	@echo "  make clean-data           - Remove all scraped data (destructive)"
	@echo ""

install:
	uv sync
	uv run python -m spacy download en_core_web_sm
	@echo ""
	@echo "Dependencies installed"
	@echo ""
	@echo "NEXT STEPS FOR REDDIT:"
	@echo "  1. Register a free Reddit app: https://www.reddit.com/prefs/apps"
	@echo "  2. Set environment variables:"
	@echo "     export REDDIT_CLIENT_ID='...'"
	@echo "     export REDDIT_CLIENT_SECRET='...'"
	@echo "     export REDDIT_USER_AGENT='MyApp/1.0 by myusername'"
	@echo ""

pilot-all:
	uv run python -m src.run_pilot --sources all

pilot-play-store:
	uv run python -m src.run_pilot --sources play_store

pilot-play-store-health:
	uv run python -m src.run_pilot --sources play_store_health

pilot-play-store-social:
	uv run python -m src.run_pilot --sources play_store_social

pilot-youtube:
	uv run python -m src.run_pilot --sources youtube

pilot-reddit:
	uv run python -m src.run_pilot --sources reddit

pilot-consumer:
	uv run python -m src.run_pilot --sources consumer_complaints

pilot-amazon:
	uv run python -m src.run_pilot --sources amazon

# Per-person targets for parallel work
pilot-amit:
	@echo "Amit: Running Play Store health apps (Sources 1-5)..."
	uv run python -m src.run_pilot --sources play_store_health

pilot-sarthak:
	@echo "Sarthak: Running Social apps (Sources 7–9) + Consumer complaints (Source 11)..."
	uv run python -m src.run_pilot --sources play_store_social consumer_complaints

pilot-vinay:
	@echo "Vinay: Running Amazon (Source 6), YouTube (Source 10), and Reddit (Source 12)..."
	uv run python -m src.run_pilot --sources amazon youtube reddit

tagging-sheet:
	uv run python -m pilot.make_tagging_sheet

pass-rates:
	uv run python -m src.compute_pass_rates

clean:
	find . -type f -name "*.log" -delete
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf logs/scrape_*.jsonl
	@echo "Cleaned logs and cache"

clean-data:
	@echo "WARNING: This will delete all scraped data in data/"
	@read -p "Continue? (yes/no) " confirm; \
	if [ "$$confirm" = "yes" ]; then \
		rm -rf data/raw/* data/pilot/*; \
		echo "Data cleared"; \
	else \
		echo "Cancelled"; \
	fi

# Information targets
irb-draft:
	@echo "IRB protocol draft is at: irb/irb_protocol_draft.md"
	@echo "After review, hand to Dr. Singh for faculty sign-off."

readme:
	@echo "README.md provides full setup and usage instructions."

.DEFAULT_GOAL := help
