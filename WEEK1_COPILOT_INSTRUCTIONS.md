# Week 1 — Build Instructions for Copilot

> **Read this first.** You are an AI coding assistant (Copilot). Your job is to do all the
> *normal AI-doable work* for Week 1 of this project: write every scraper, write the
> tagging-sheet generator, write the pass-rate computation, scaffold the IRB draft, and set
> up the repository. A human (Jayanth) will handle API registrations, manual tagging
> judgement, and the faculty sign-off.
>
> **The full project context is in `assignment.md`** (in the repo root). It contains the
> complete Phase 1 plan: the nine deliverables, the thirteen sources, the eleven subtasks,
> the unified data schema (Appendix A), and the 25-feature basilectal inventory (Appendix B).
> **Read `assignment.md` end-to-end before writing any code.** Everything you build in Week 1
> must conform to the schema and definitions in that file.

---

## 1. What Week 1 must produce

Only two things are due this week. Everything you build serves one of these two.

1. **The source-sampling pilot (subtask 4.1 in `assignment.md`).** Pull **200 items from each
   of the 13 sources**, hand-tag them on 3 boolean axes, and compute per-source pass rates.
   Output = a filled-in pass-rate table.

2. **The IRB submission draft (subtask 4.2 in `assignment.md`).** A draft IRB protocol
   document the faculty supervisor will sign. You only draft it; you do not submit it.

Your deliverable as the AI is: **all the code and scaffolding so the four humans only have to
(a) run commands, (b) do manual tagging, and (c) review the IRB draft.**

---

## 2. Division of work (for human reference — build so all four can run in parallel)

The repo must let four people work independently without stepping on each other. Build it so
each person owns a clean set of scraper modules and a clean slice of the output.

| Person | Sources they run | Approx items |
|---|---|---|
| **Jayanth** (lead) | Coordination, IRB draft, final table compilation | — |
| **Amit Verma** | Sources 1–5 (Play Store: Tata 1mg, PharmEasy, Practo, Apollo 24\|7, Netmeds) | 1,000 |
| **Sarthak Ritesh** | Sources 7, 8, 9 (ShareChat, Moj, Dailyhunt) + Source 11 (consumer complaints) | 800 |
| **Vinay Patil** | Source 10 (YouTube), Source 12 (Reddit), Source 6 (Amazon dataset) | 600 |

> Source 13 (speaker-elicited) is **blocked on IRB** and is **not** part of Week 1. Do not
> build a scraper for it. Build the other 12.

---

## 3. Repository structure to create

Create exactly this structure. Use clear, descriptive filenames.

```
repo-root/
├── assignment.md                 # PROVIDED BY HUMAN — the full Phase 1 plan. Read it first.
├── README.md                     # You write this: how to install + run everything.
├── requirements.txt              # You write this: all Python dependencies, pinned.
├── Makefile                      # You write this: one target per person + a "make pilot" all-in-one.
├── .gitignore                    # Standard Python + data-output ignores.
│
├── config/
│   ├── sources.yaml              # The 13 sources: codes, access methods, target N. From assignment §3.2.
│   ├── play_store_apps.yaml      # App package IDs for Play Store sources (humans confirm these live).
│   ├── youtube_videos.yaml       # Curated YouTube video/channel URLs (humans fill this).
│   └── feature_inventory.yaml    # The 25 basilectal features from Appendix B (id, name, example).
│
├── src/
│   ├── schema.py                 # The unified Appendix A schema as a validation model.
│   ├── common/
│   │   ├── rate_limiter.py       # Shared 1-req/sec limiter + exponential backoff.
│   │   ├── item_id.py            # Deterministic item_id = source + ':' + sha256(raw)[:16].
│   │   ├── io_utils.py           # Read/write Parquet + JSONL, partitioned by source.
│   │   └── logging_utils.py      # Per-source counters → logs/scrape_{source}_{date}.jsonl.
│   │
│   ├── scrapers/
│   │   ├── base.py               # Abstract scraper: every scraper exposes fetch(params) generator.
│   │   ├── play_store.py         # Sources 1–5, 7–9 (parameterised by app id). One module, many apps.
│   │   ├── youtube.py            # Source 10 (yt-dlp based, NO API key).
│   │   ├── reddit.py             # Source 12 (PRAW).
│   │   ├── consumer_complaints.py# Source 11 (requests + BeautifulSoup).
│   │   └── amazon_dataset.py     # Source 6 (load pre-collected HF dataset, filter health).
│   │
│   ├── run_pilot.py              # Pulls exactly 200 items per source for the 4.1 pilot.
│   └── compute_pass_rates.py     # Reads the tagged sheet → computes per-source + joint pass rates.
│
├── pilot/
│   ├── make_tagging_sheet.py     # Generates the empty tagging spreadsheet (one row per item).
│   └── tagging_guidelines.md     # You write this: exact rules for the 3 boolean tags.
│
├── irb/
│   └── irb_protocol_draft.md     # You draft this from assignment §4.2 + §4.4.
│
├── data/
│   ├── raw/                      # Raw scraped output (Parquet), partitioned by source. (gitignored)
│   └── pilot/                    # The 200-per-source pilot pulls + the tagging sheet. (gitignored)
│
└── logs/                         # Per-source scrape logs. (gitignored)
```

---

## 4. Dependencies to put in `requirements.txt`

All free, no paid tiers. Pin reasonable recent versions.

- `google-play-scraper` — Sources 1–5, 7–9 (Play Store reviews). No API key.
- `yt-dlp` — Source 10 (YouTube comments). No API key.
- `praw` — Source 12 (Reddit). Needs free app credentials (human provides).
- `requests`, `beautifulsoup4`, `lxml` — Source 11 (consumer complaint sites).
- `datasets` (Hugging Face) — Source 6 (load the pre-collected Amazon Reviews dataset).
- `pandas`, `pyarrow` — Parquet I/O, the tagging sheet, pass-rate math.
- `pydantic` — implement the Appendix A schema + row validation.
- `pyyaml` — read the config files.
- `tenacity` — retry/backoff on HTTP 429/5xx.
- `openpyxl` — write the tagging sheet as `.xlsx` so humans can tag in Excel/Sheets.
- `tqdm` — progress bars during scraping.

---

## 5. Exact behaviour each component must have

### 5.1 The unified schema (`src/schema.py`)
- Implement **every field from Appendix A** of `assignment.md` as a validated model.
- For the Week 1 pilot, only these fields will actually be filled: `item_id`, `source`,
  `retrieved_at`, `posted_at`, `raw_text`, `metadata_json`. The rest stay null/empty (they
  get filled in later phases).
- Any row that fails validation is written to a **separate quarantine file**, never silently
  dropped. Log the `quarantine_reason`.

### 5.2 The `item_id` rule (`src/common/item_id.py`)
- Format **exactly**: `source_code + ':' + sha256(raw_content)[:16]`. This is in Appendix A.
- This makes fetching idempotent — re-running a scraper must not create duplicate rows.

### 5.3 Rate limiting + backoff (`src/common/rate_limiter.py`)
- Default **1 request per second** for non-API sources.
- Exponential backoff on HTTP 429 and 5xx, **hard max 5 retries** per item (from §4.3).
- Respect each official API's own documented quota where one is used.

### 5.4 Logging (`src/common/logging_utils.py`)
- Per source, write counters to `logs/scrape_{source}_{date}.jsonl`: items fetched, items
  rejected (with a reason code), rate-limit hits. This is mandated in §4.3.

### 5.5 Base scraper contract (`src/scrapers/base.py`)
- Every scraper exposes a single `fetch(params)` **generator** that yields schema-conforming
  records. This uniformity is required by §4.3 so the driver can orchestrate all of them.

### 5.6 Play Store scraper (`src/scrapers/play_store.py`)
- One module, parameterised by app package ID — covers Sources 1–5 and 7–9.
- App package IDs come from `config/play_store_apps.yaml`. **Leave the IDs as clearly-marked
  TODO placeholders** with a comment instructing the human to confirm each ID by opening the
  live Play Store listing (guessed IDs fail silently — this warning is in §4.3).
- Pull reviews **sorted by most-recent-first**, capped at the target N (200 for the pilot).
- Store `posted_at` (original review date) and the reviewer's **app version** in `metadata_json`.

### 5.7 YouTube scraper (`src/scrapers/youtube.py`)
- Use **`yt-dlp`** to extract comments — **no API key, no quota**.
- Read the list of video URLs from `config/youtube_videos.yaml`. Leave it as a clearly-marked
  empty list with a comment telling the human to paste 10–15 Indian health / home-remedy video
  URLs (mix formal-medical and folk-remedy channels deliberately, per §4.3).
- Store the channel/video ID in `metadata_json`.

### 5.8 Reddit scraper (`src/scrapers/reddit.py`)
- Use **PRAW** against `r/IndiaHealth`, `r/AskDocsIndia`, and health-tagged posts from `r/india`.
- Read credentials from environment variables (`REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`,
  `REDDIT_USER_AGENT`). **Do not hardcode credentials.** Add a note in the README telling the
  human to register a free Reddit app (takes ~10 minutes) and set these env vars.
- Store subreddit name in `metadata_json`.

### 5.9 Consumer-complaints scraper (`src/scrapers/consumer_complaints.py`)
- `requests` + `BeautifulSoup` against **consumercomplaints.in** and **voxya.com**.
- Restrict to **health-category** posts only.
- **Polite scraping: 1 request per 2 seconds**, honour `robots.txt` (this is in §4.3).
- This site's HTML structure may change — write the selectors clearly and add comments so a
  human can fix them if the layout differs.

### 5.10 Amazon source (`src/scrapers/amazon_dataset.py`)
- **Do not scrape Amazon and do not use PA-API.** Instead load a **pre-collected public
  dataset** via Hugging Face `datasets` (the McAuley Amazon Reviews dataset is the standard
  one). Filter to health-relevant categories: Supplements, Vitamins, Health Monitors, OTC
  Medication, Ayurveda, Diabetic Care, Personal Care (the category list is in §4.3).
- Sample 200 items for the pilot. Store the product category in `metadata_json`.
- Add a README note that this replaces the gated Amazon/Flipkart API with a free equivalent.

### 5.11 Pilot driver (`src/run_pilot.py`)
- Orchestrates **all 12 scrapers**, pulling **exactly 200 items each, unfiltered** (the pilot
  measures raw pass rates, so no filtering here — per §4.1).
- Writes each source's pull to `data/pilot/{source}.parquet`.
- Respects per-source rate limits via the shared limiter.
- Must be runnable per-person (e.g. `python -m src.run_pilot --sources play_store`) so the
  four people can run their own slices independently.

### 5.12 Tagging sheet generator (`pilot/make_tagging_sheet.py`)
- Reads all `data/pilot/*.parquet` and produces **one `.xlsx` file** with one row per item.
- Columns, in order: `item_id`, `source`, `raw_text`, then three **empty** columns for human
  tagging: `is_monolingual_english`, `is_health_relevant`, `has_2plus_basilectal_features`.
- Add a 4th empty column `notes` for annotator comments.
- The three tag columns must accept only `yes`/`no` (add a dropdown data-validation if openpyxl
  allows it). Pre-fill nothing — humans fill these.

### 5.13 Tagging guidelines (`pilot/tagging_guidelines.md`)
- You write the exact rules for the three boolean tags, taken from §4.1:
  1. **`is_monolingual_english`** — the item is monolingual English (judge by visual inspection;
     a sentence with substantial Romanized Hindi/other-language tokens = no).
  2. **`is_health_relevant`** — expresses a health information need OR reports a symptom/health
     experience. App bugs, delivery complaints, pricing = no.
  3. **`has_2plus_basilectal_features`** — exhibits **at least two** features from the 25-feature
     inventory in Appendix B. Include the feature list inline with one example each so taggers
     don't have to flip to the appendix.
- Include 3–4 fully worked examples (item text → all three tags decided → why).

### 5.14 Pass-rate computation (`src/compute_pass_rates.py`)
- Reads the **completed** tagging `.xlsx`.
- Computes, **per source**: pass rate for each of the 3 filters individually, and the **joint
  pass rate** (item passes all three).
- Computes the **refined target N** for the full corpus using the formula in §4.1:
  `target_N_raw ≈ desired_filtered_N / joint_pass_rate`.
- Outputs a clean markdown table (one row per source) ready to paste into the source registry,
  and **flags any source whose joint pass rate is below 5%** with a placeholder for the
  one-line justification (required by §4.1's acceptance criterion).

### 5.15 IRB draft (`irb/irb_protocol_draft.md`)
- Draft a minimal-risk IRB protocol from §4.2 and §4.4. It must cover:
  - **Scope**: minimal-risk research on (i) publicly posted online text and (ii) speaker-elicited
    rewrites to be collected later.
  - **De-identification procedure** (summarise §4.4: regex stripping of phone/email/Aadhaar/URLs/
    mentions, spaCy NER → typed placeholders, target de-id recall ≥ 95%).
  - **Consent form** outline for the future elicited rewrites.
  - **Data-retention policy**.
  - **Release plan**: validated evaluation subset public; training data via documented procedure
    or selective release.
- Mark every place that needs a human decision (institution-specific fields, PI name, retention
  duration) as a clearly-labelled `[TODO: human]`.

---

## 6. Things you (Copilot) must NOT do

- **Do not** build a Source 13 (elicited) scraper — it's IRB-blocked and out of scope for Week 1.
- **Do not** use the Amazon PA-API or Flipkart Affiliate API — use the free HF dataset instead.
- **Do not** use the YouTube Data API — use `yt-dlp` (no key, no quota).
- **Do not** hardcode any credentials — read Reddit creds from environment variables.
- **Do not** invent app package IDs, YouTube URLs, or product lists — leave clearly-marked
  TODO placeholders for the humans to fill.
- **Do not** apply any filtering during the pilot pull — the pilot measures *unfiltered* pass
  rates (per §4.1).
- **Do not** drop rows silently — failed rows go to a quarantine file with a reason.

---

## 7. What humans will do (so you know where your job ends)

- Confirm Play Store app package IDs from live listings → fill `config/play_store_apps.yaml`.
- Paste 10–15 YouTube video URLs → fill `config/youtube_videos.yaml`.
- Register a free Reddit app and set the env vars.
- Run their assigned scraper slice.
- Do the manual tagging in the generated `.xlsx`.
- Review and complete the IRB draft, get faculty signature.

---

## 8. Deliverables checklist for end of Week 1

- [ ] Repo scaffolded exactly as in §3, installs cleanly via `requirements.txt`.
- [ ] All 12 scrapers written and runnable via the Makefile / `run_pilot.py`.
- [ ] `config/` files present with clearly-marked TODO placeholders.
- [ ] Tagging sheet generator produces a clean per-item `.xlsx`.
- [ ] `tagging_guidelines.md` written with the 25-feature list inline + worked examples.
- [ ] `compute_pass_rates.py` produces the per-source + joint pass-rate markdown table.
- [ ] `irb_protocol_draft.md` drafted with human-TODO markers.
- [ ] `README.md` explains setup, per-person run commands, and the human steps.

---

## 9. Build order (suggested for Copilot)

1. Read `assignment.md` fully.
2. Scaffold repo + `requirements.txt` + `.gitignore`.
3. Implement `src/schema.py`, then `src/common/*` (item_id, rate_limiter, logging, io).
4. Implement `src/scrapers/base.py`, then each scraper.
5. Implement `src/run_pilot.py` + the Makefile.
6. Implement `pilot/make_tagging_sheet.py` + write `tagging_guidelines.md`.
7. Implement `src/compute_pass_rates.py`.
8. Draft `irb/irb_protocol_draft.md`.
9. Write `README.md` last, documenting everything above.
