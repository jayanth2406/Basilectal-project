# Basilectal Indian English Health-Query Corpus: Week 1 Build

**Phase 1 Execution Plan** — Source-Stratified Basilectal Indian English Health-Query Corpus

This repository contains the complete scaffolding, configuration, and tooling for Week 1 of the Basilectal project: collecting a source-sampling pilot from 13 online sources, hand-tagging the results on three boolean axes, and drafting an IRB protocol.

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Repository Structure](#repository-structure)
3. [Installation](#installation)
4. [Configuration](#configuration)
5. [Week 1 Deliverables](#week-1-deliverables)
6. [Running the Pilot](#running-the-pilot)
   - [For Amit (Sources 1–5)](#for-amit-sources-1--5)
   - [For Sarthak (Sources 7–9, 11)](#for-sarthak-sources-7--9-11)
   - [For Vinay (Sources 6, 10, 12)](#for-vinay-sources-6-10-12)
   - [Full Pilot](#full-pilot)
7. [Tagging and Pass-Rate Computation](#tagging-and-pass-rate-computation)
8. [IRB Protocol](#irb-protocol)
9. [Important Notes](#important-notes)

---

## Quick Start

```bash
# 1. Install dependencies
uv sync
uv run python -m spacy download en_core_web_sm

# 2. Configure sources (fill in Play Store app IDs, YouTube URLs, etc.)
# [See Configuration section below]

# 3. Set Reddit credentials (if running Reddit scraper)
export REDDIT_CLIENT_ID="..."
export REDDIT_CLIENT_SECRET="..."
export REDDIT_USER_AGENT="MyApp/1.0 by myusername"

# 4. Run the pilot (pick one)
uv run python -m src.run_pilot --sources all
uv run python -m src.run_pilot --sources play_store_health
uv run python -m src.run_pilot --sources play_store_social consumer_complaints
uv run python -m src.run_pilot --sources amazon youtube reddit

# 5. Generate tagging sheet
uv run python -m pilot.make_tagging_sheet

# 6. [Manual tagging in Excel]

# 7. Compute pass rates
uv run python -m src.compute_pass_rates
```

---

## Repository Structure

```
.
├── assignment.md                 # Project specification (read first)
├── WEEK1_COPILOT_INSTRUCTIONS.md # Week 1 build instructions for Copilot
├── README.md                     # This file
├── requirements.txt              # Python dependencies (pinned versions)
├── Makefile                      # Build targets for all steps
├── .gitignore                    # Standard Python + data ignores
│
├── config/                       # Configuration files
│   ├── sources.yaml              # The 13 sources (read-only reference)
│   ├── play_store_apps.yaml      # Play Store app package IDs [TODO: fill in]
│   ├── youtube_videos.yaml       # YouTube video/channel URLs [TODO: fill in]
│   └── feature_inventory.yaml    # The 25 basilectal features (reference)
│
├── src/                          # Core Python modules
│   ├── schema.py                 # Unified Appendix A schema + validation
│   ├── run_pilot.py              # Pilot driver: orchestrates all scrapers
│   ├── compute_pass_rates.py     # Reads tagged sheet → computes pass rates
│   │
│   ├── common/                   # Shared utilities
│   │   ├── item_id.py            # Deterministic item_id generation
│   │   ├── rate_limiter.py       # Rate limiting + exponential backoff
│   │   ├── logging_utils.py      # Per-source event logging
│   │   └── io_utils.py           # Parquet/JSONL I/O
│   │
│   └── scrapers/                 # Per-source scrapers
│       ├── base.py               # Abstract base class
│       ├── play_store.py         # Sources 1–5, 7–9 (Play Store reviews)
│       ├── youtube.py            # Source 10 (YouTube comments)
│       ├── reddit.py             # Source 12 (Reddit health subreddits)
│       ├── consumer_complaints.py# Source 11 (consumer complaint platforms)
│       └── amazon_dataset.py     # Source 6 (Amazon health product reviews)
│
├── pilot/                        # Tagging and pass-rate components
│   ├── make_tagging_sheet.py     # Generates Excel sheet for manual tagging
│   ├── tagging_guidelines.md     # Detailed tagging rules + worked examples
│   └── __init__.py
│
├── irb/                          # IRB protocol
│   ├── irb_protocol_draft.md     # Draft protocol (humans fill in TODOs)
│   └── __init__.py
│
├── data/                         # Data directories (gitignored)
│   ├── raw/                      # Raw scraped Parquet (partitioned by source)
│   └── pilot/                    # Pilot subset (200 per source) + tagged sheet
│
└── logs/                         # Per-source scraping logs (gitignored)
    └── scrape_*.jsonl
```

---

## Installation

### 1. Prerequisites

- `uv` 0.9+
- Python 3.11, pinned in `.python-version`

### 2. Install Dependencies

```bash
# Install packages into the project `.venv`
uv sync

# Install the optional spaCy model used by later de-identification work
uv run python -m spacy download en_core_web_sm

# This installs:
# - Web scraping: google-play-scraper, yt-dlp, praw, requests, beautifulsoup4
# - Data: pandas, pyarrow, datasets (Hugging Face)
# - Validation: pydantic, pyyaml
# - Utilities: tenacity (retry), openpyxl (Excel), tqdm (progress bars)
```

### 3. Reddit Setup (if running Reddit scraper)

Reddit requires free app credentials:

1. Go to https://www.reddit.com/prefs/apps
2. Create a new "personal use script" app (name it anything; description optional)
3. You'll receive `client_id` (under the app name) and `client_secret`
4. Set environment variables:

```bash
export REDDIT_CLIENT_ID="your_client_id"
export REDDIT_CLIENT_SECRET="your_client_secret"
export REDDIT_USER_AGENT="MyApp/1.0 by your_reddit_username"
```

---

## Configuration

### Sources Configuration: `config/sources.yaml`

Reference file listing all 13 sources. **Read-only; do not edit.**

### Play Store App IDs: `config/play_store_apps.yaml`

**You must fill this in before running Play Store scrapers (Sources 1–5, 7–9).**

For each app, find its package ID:

1. Go to the app's Play Store page (e.g., https://play.google.com/store/apps/details?id=com.tml1mg)
2. The package ID is in the URL after `id=` (e.g., `com.tml1mg` for Tata 1mg)
3. Verify by checking the app's name, icon, and review count match
4. Replace `[TODO: confirm from Play Store listing]` with the package ID

Example:

```yaml
play_store_apps:
  tata_1mg:
    package_id: "com.tml1mg"  # ← Fill this in
    app_name: "Tata 1mg"
    description: "Health app and pharmacy platform"
  pharmeasy:
    package_id: "com.pharmeasy"  # ← Fill this in
    # ... etc
```

### YouTube Video/Channel URLs: `config/youtube_videos.yaml`

**You must fill this in before running the YouTube scraper (Source 10).**

Paste 10–15 Indian health or home-remedy YouTube URLs:

- Include both formal-medical channels (likely acrolectal speakers) and folk-remedy/traditional medicine channels (likely basilectal).
- Examples:
  - Medical: https://www.youtube.com/c/VaidyamsterIndia, https://www.youtube.com/@DrPreranaReddy
  - Folk remedy/traditional: search for "Ayurveda", "home remedies", etc. in Indian English

Example:

```yaml
youtube_sources:
  channels:
    - "https://www.youtube.com/c/VaidyamsterIndia"
    - "https://www.youtube.com/@DrPreranaReddy"
    # ... add 8–13 more channels
  videos: []
```

---

## Week 1 Deliverables

By the end of Week 1, the four of you together will produce:

1. ✅ **Repo scaffolding** (all files created ✓)
2. ✅ **Schema and utilities** (all implemented ✓)
3. ✅ **12 scrapers** (all implemented ✓)
4. ✅ **Configuration files** with TODO placeholders (created ✓)
5. ⏳ **Pilot data**: 200 items × 12 sources = 2,400 items (run the scrapers)
6. ⏳ **Tagging sheet**: One Excel file with empty tag columns (run `make tagging-sheet`)
7. ⏳ **Manual tagging**: All 2,400 items tagged by the three students (humans do this)
8. ⏳ **Pass-rate report**: Markdown table with per-source and joint pass rates (run `make pass-rates`)
9. ✅ **Tagging guidelines** (written ✓)
10. ✅ **IRB protocol draft** (drafted ✓, humans fill in TODOs)
11. ✅ **README** (this file ✓)

---

## Running the Pilot

### For Amit (Sources 1–5)

**Your sources**: Tata 1mg, PharmEasy, Practo, Apollo 24|7, Netmeds (all Play Store health apps).

**Prerequisites**:
- Fill in `config/play_store_apps.yaml` with the 5 app package IDs.

**Run**:

```bash
make pilot-amit
```

or, manually:

```bash
uv run python -m src.run_pilot --sources play_store_health
```

**Output**:
- Parquet files in `data/pilot/source_{1,2,3,4,5}.parquet`
- Logs in `logs/scrape_*.jsonl`

---

### For Sarthak (Sources 7–9, 11)

**Your sources**: ShareChat, Moj, Dailyhunt (social apps via Play Store), Consumer complaints.

**Prerequisites**:
- Fill in `config/play_store_apps.yaml` with the 3 app package IDs for ShareChat, Moj, Dailyhunt.

**Run**:

```bash
make pilot-sarthak
```

or, manually:

```bash
uv run python -m src.run_pilot --sources play_store_social consumer_complaints
```

**Output**:
- Parquet files in `data/pilot/source_{7,8,9,11}.parquet`
- Logs in `logs/scrape_*.jsonl`

---

### For Vinay (Sources 6, 10, 12)

**Your sources**: Amazon health-product dataset, YouTube comments, Reddit health subreddits.

**Prerequisites**:
- Fill in `config/youtube_videos.yaml` with 10–15 YouTube video/channel URLs.
- Set Reddit environment variables (see [Installation](#3-reddit-setup-if-running-reddit-scraper)).

**Run**:

```bash
make pilot-vinay
```

or, manually:

```bash
uv run python -m src.run_pilot --sources amazon youtube reddit
```

**Output**:
- Parquet files in `data/pilot/source_{10,12}.parquet`
- Logs in `logs/scrape_*.jsonl`

---

### Full Pilot (All 12 Sources)

Runs all scrapers. Requires all configuration and Reddit setup.

```bash
make pilot-all
```

or:

```bash
uv run python -m src.run_pilot --sources all
```

---

## Tagging and Pass-Rate Computation

### Step 1: Generate Tagging Sheet

After running the pilot (and combining data from all three people), generate the Excel tagging sheet:

```bash
make tagging-sheet
```

**Output**: `data/pilot/tagging_sheet.xlsx`

The sheet has columns:

| Column | Content |
|--------|---------|
| `item_id` | Deterministic ID (for re-running) |
| `source` | Source number (1–12) |
| `raw_text` | The actual text to tag |
| `is_monolingual_english` | **[EMPTY] Tag: yes/no** |
| `is_health_relevant` | **[EMPTY] Tag: yes/no** |
| `has_2plus_basilectal_features` | **[EMPTY] Tag: yes/no** |
| `notes` | [EMPTY] For annotator comments |

### Step 2: Manual Tagging

All three students together tag all 2,400 items in the Excel file.

**Tagging guidelines** are in [pilot/tagging_guidelines.md](pilot/tagging_guidelines.md). Print it or keep it open while tagging.

**Tags**:

- **`is_monolingual_english`**: Is the text in English only (no substantial other-language tokens)?
- **`is_health_relevant`**: Does the text express a health question, symptom, or health experience?
- **`has_2plus_basilectal_features`**: Does it exhibit at least 2 of the 25 basilectal features from Appendix B of the assignment?

**When done**: Save the Excel file.

### Step 3: Compute Pass Rates

After tagging, compute the pass-rate table:

```bash
make pass-rates
```

This reads the completed Excel file and outputs:

- **Per-source pass rates**: For each source, % of items passing each filter and the joint filter.
- **Refined target N**: Based on the joint pass rate, what N do we need to reach 7,500 filtered items?
- **Markdown report**: `data/pilot/pass_rates_report.md`

**Example output**:

```markdown
| Source | Joint Pass Rate |
|--------|:--:|
| Source 1 | 15.0% |
| Source 2 | 12.5% |
| ... |
| JOINT | 13.2% |

Refined Target N: 56,818
```

---

## IRB Protocol

The IRB protocol draft is at **`irb/irb_protocol_draft.md`**.

**What you must do**:

1. Read the entire draft.
2. Fill in all fields marked `[TODO: human]`:
   - PI name and title
   - Institution and contact info
   - IRB office address/phone/email
   - Incentive amount for Phase 2 participants (if any)
   - Any institution-specific requirements
3. Hand the completed draft to Dr. Singh for faculty review and signature.
4. Dr. Singh will submit to the IRB office on your behalf.

**Key sections**:

- **§3**: Risk assessment (Phase 1 is minimal risk; Phase 2 is low risk)
- **§4**: De-identification procedure (regex stripping + spaCy NER)
- **§5**: Consent and data use (Phase 1 is public; Phase 2 requires consent)
- **§6**: Data retention and release policy
- **Appendix A**: Informed consent form template (for Phase 2)
- **Appendix B**: Data statement for public release

**Status**: Phase 1 (public data) is ready for submission. Phase 2 (elicited rewrites) is blocked until this IRB approval and will be submitted as a modification.

---

## Important Notes

### 1. Rate Limiting and Politeness

All scrapers respect rate limits:

- **Default**: 1 request per second for non-API sources
- **Polite sources** (consumer complaints): 1 request per 2 seconds
- **API sources**: Respect the API's documented quota
- **Exponential backoff**: On HTTP 429 or 5xx, automatically back off with exponential delays (max 5 retries per item)

Logs are written to `logs/scrape_{source}_{date}.jsonl` with per-item status.

### 2. De-Identification

The corpus **is not de-identified at scraping time**. De-identification happens in Phase 2 (post-filtering). For now, raw text is stored as-is.

### 3. Item Idempotency

Every item has a deterministic `item_id` = `source:sha256(raw_text)[:16]`.

Re-running a scraper will re-fetch the same items but will not duplicate them (the ID is the same). This is important for reproducibility and makes it safe to re-run if you stop partway through.

### 4. Quarantine Files

Items that fail validation are **never silently dropped**. They are written to a quarantine file: `data/quarantine/failed_items.jsonl` with the reason for failure.

### 5. No Source 13 in Week 1

Source 13 (speaker-elicited rewrites) is **blocked on IRB approval** and is **not** part of Week 1. Do not attempt to run it. It will be added after IRB clears.

### 6. Environment Variables

The only secrets are Reddit credentials. They are **never hardcoded**; they are read from environment variables:

```bash
export REDDIT_CLIENT_ID="..."
export REDDIT_CLIENT_SECRET="..."
export REDDIT_USER_AGENT="..."
```

---

## Help and Troubleshooting

### Makefile Targets

```bash
make help              # Print all targets
make install           # Install dependencies
make pilot-amit        # Amit's sources
make pilot-sarthak     # Sarthak's sources
make pilot-vinay       # Vinay's sources
make pilot-all         # All sources
make tagging-sheet     # Generate Excel sheet
make pass-rates        # Compute pass rates
make clean             # Remove logs
make clean-data        # Remove all data (⚠️  destructive)
```

### Common Issues

**Q: I got an error about missing `google-play-scraper`.**

A: Run `make install` to install all dependencies.

**Q: The Play Store scraper is not finding any items.**

A: Check that your app package IDs in `config/play_store_apps.yaml` are correct. Guessed IDs will fail silently. Use the Play Store website to confirm each ID.

**Q: Reddit scraper says "authentication failed".**

A: Did you set the three environment variables? Try:

```bash
echo $REDDIT_CLIENT_ID
echo $REDDIT_CLIENT_SECRET
echo $REDDIT_USER_AGENT
```

If they're empty, set them and try again.

**Q: How do I re-run a scraper if it failed halfway through?**

A: Just run the same command again. The item IDs are deterministic, so duplicates won't be created. Failed items are logged; review the logs to see what went wrong.

**Q: Where is the tagging sheet?**

A: After running `make tagging-sheet`, it will be at `data/pilot/tagging_sheet.xlsx`.

---

## Next Steps (After Week 1)

1. **Phase 2 (Student C leads)**:
   - De-identification pipeline (regex + spaCy NER)
   - Code-mixing detection and stratification
   - Health-relevance filtering (build a small classifier)
   - Basilectal-feature tagging at item and token level

2. **Phase 3 (Jayanth leads)**:
   - Cline-position scoring (weighted feature frequencies)
   - Cross-source distribution analysis (figures for paper)
   - Natural-vs-synthetic pilot evaluation
   - Power analysis for Phase 4 (elicited collection)

3. **Phase 4 (Once IRB clears)**:
   - Recruit elicited-rewrite speakers via Prolific
   - Full corpus release (validated subset public; training data DUA)

---

## References

- **Project specification**: `assignment.md` (full Phase 1 plan)
- **Copilot build instructions**: `WEEK1_COPILOT_INSTRUCTIONS.md`
- **Tagging guidelines**: `pilot/tagging_guidelines.md`
- **IRB protocol**: `irb/irb_protocol_draft.md`

---

## Authors and Contributors

- **Jayanth** (Phase 1 lead): Coordination, pilot, cline positioning, paper draft
- **Amit Verma**: Play Store health-app sources (1–5)
- **Sarthak Ritesh**: Social app sources (7–9), Consumer complaints
- **Vinay Patil**: Amazon dataset (6), YouTube source (10), Reddit source (12)
- **Dr. Neeraj Singh** (Faculty supervisor): Oversight, IRB, final review

---

## License

The corpus and all code are released under **CC-BY 4.0** (or other license TBD by Jayanth and Dr. Singh).

---

**Last updated**: Week 1, 2026  
**Questions?** Contact Jayanth or Dr. Singh.
