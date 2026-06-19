**Phase 1 Execution Plan**

**Source-Stratified Basilectal Indian English Health-Query Corpus**

**Project summary**

People who speak Indian English in their own everyday way — leaving out "the" and "a," saying things like "I am having fever since two days" or "my mother she having BP" — get worse answers from small AI medical assistants than people who write in textbook English. Our earlier IJCAI workshop paper showed this using made-up basilectal sentences that we created with rules. The problem is that real people don't talk like our rules; they talk in their own way, which is messier and more interesting. So this project does three things. First, we collect actual health questions and health complaints that real Indian English speakers write online — from Play Store reviews of health apps, Amazon and Flipkart reviews of health products, YouTube comments, consumer-complaint sites, and a small set of rewrites we will get from real speakers. Second, we measure how far from textbook English each piece of text is, using a scoring system we will build, and we check whether small medical AI models give worse answers on the further-from-textbook text. Third, we build a fix — a small helper model that quietly rewrites the user's question into a form the medical AI can understand, without changing what the user means, and without needing the internet. The goal is to publish this at a top NLP conference. The key idea you will hear throughout the project: when the AI gives a bad answer, that is the AI's failure to serve the speaker, not the speaker's failure to talk "properly."


# **1. What Phase 1 Builds**
Phase 1 produces a source-stratified, cline-positioned corpus of online Indian English health text and a reproducible pipeline that estimates each item's distance from the acrolectal (textbook) standard. The corpus and the estimator are independently publishable as a workshop or Findings paper, and they also serve as the data foundation for the rest of the project.

Phase 1 hands forward five things:

- A 7,000–10,000-item, de-identified corpus of online Indian English health text, drawn from thirteen sources across five strata (in-domain primary, out-of-domain volume, non-app natural, acrolectal control, and a small controlled-elicited arm).
- A feature-frequency distribution measured empirically from the corpus, used later to build synthetic perturbation variants that match real feature densities rather than guessed ones.
- A reusable basilectal-feature tagger covering ~25 Indian English features at the item and token level, with reported precision and recall, packaged for release.
- A cline-position estimator that places each item on a 0 (acrolect) to 100 (deep basilect) scale, with empirically-derived weights and a documented derivation.
- A 100-item pilot measurement comparing how small medical-QA models behave on naturally-grounded basilectal queries versus rule-generated synthetic variants, with a power analysis sizing the full evaluation collection.
# **2. Deliverables**
Nine deliverables, each owned. Each is a hard gate: until it is signed off, downstream work does not begin.

|**ID**|**Deliverable**|**Form**|**Owner**|
| :- | :- | :- | :- |
|D1|Source registry, ToS notes, IRB protocol|Markdown table with one row per source + signed IRB submission acknowledgement|Phase 1 lead|
|D2|Scraping codebase|Git repository, one module per source, reproducible via a single 'make scrape' invocation|Student B|
|D3|Raw corpus (50,000–80,000 items pre-filter)|Parquet, schema-validated, partitioned by source; raw-HTML/JSON in a separate bucket|Student B|
|D4|Filtered health-relevant subset (~7,000–10,000 items)|Parquet, with per-source filter pass-rates reported|Student C|
|D5|Basilectal-feature tagger|Pip-installable Python package; model card; per-feature precision and recall on a held-out 300-item set|Student C|
|D6|Cline-position estimator and scored corpus|Python script + scored corpus + one-page methods note on weight derivation|Phase 1 lead|
|D7|Cross-source distribution analysis|Notebook + four figures + a draft section for the paper|Phase 1 lead|
|D8|Natural-vs-synthetic pilot (100 items)|Notebook + results table + 1-page memo with go/no-go recommendation|Phase 1 lead|
|D9|Power analysis for the next-phase elicited collection|1-page memo with effect sizes, variances, and recommended N|Phase 1 lead|
# **3. Source Selection**
## **3.1 Selection criteria**
Each candidate source is evaluated against six criteria. A source is included only if it satisfies at least four of the six.

|**Criterion**|**Definition**|**Why it matters**|
| :- | :- | :- |
|In-domain|Content reasonably likely to express a health information need or describe a health symptom or concern|Required for the primary corpus; relaxed for distribution-comparator sources|
|Basilectal-friendly|Demographic and writing register such that lower-cline Indian English is plausible|The corpus's defining property|
|English-monolingual fraction|At least 25% of items are monolingual English (Code-Mixing Index ≤ 5)|Below this, the source becomes a code-mixing study, not a basilectal-English one|
|Accessible|Official API exists or polite scraping is permitted by Terms of Service and robots.txt|Required for reproducibility and ethics review|
|Volume|At least 5,000 items obtainable at a 1 request per second rate|Statistical power for per-source claims|
|ToS-compatible|Public posts only, no closed-group scraping|Required so the corpus can be released|
## **3.2 The thirteen sources**
Thirteen sources across five strata. The target Ns are pre-filter; expected pass rates through the filters are 5–25% depending on the source.

|**#**|**Source**|**Stratum**|**Access method**|**Target N (raw)**|**Cline expectation**|
| :- | :- | :- | :- | :- | :- |
|1|Tata 1mg — Play Store reviews|A. In-domain primary|google-play-scraper (Python)|5,000|Meso to lower-meso|
|2|PharmEasy — Play Store reviews|A. In-domain primary|google-play-scraper|5,000|Meso to lower-meso|
|3|Practo — Play Store reviews|A. In-domain primary|google-play-scraper|4,000|Meso (acrolect skew possible)|
|4|Apollo 24|7 — Play Store reviews|A. In-domain primary|google-play-scraper|4,000|Meso|
|5|Netmeds — Play Store reviews|A. In-domain primary|google-play-scraper|4,000|Meso to lower-meso|
|6|Amazon India / Flipkart — health-product reviews (supplements, OTC, BP monitors, glucose meters, Ayurveda)|A. In-domain primary|Amazon PA-API 5.0; Flipkart Affiliate API; polite fallback scraping|8,000|Meso to basilectal|
|7|ShareChat — Play Store reviews|B. Out-of-domain basilectal volume|google-play-scraper|5,000|Lower-meso to basilectal|
|8|Moj — Play Store reviews|B. Out-of-domain basilectal volume|google-play-scraper|3,000|Lower-meso to basilectal|
|9|Dailyhunt — Play Store reviews|B. Out-of-domain basilectal volume|google-play-scraper|4,000|Meso to lower-meso|
|10|YouTube comments on Indian health and home-remedy channels (curated channel list of 30–50 channels)|C. Non-app natural|YouTube Data API v3 (official)|15,000|Wide spread; mid-cline modal|
|11|Consumer-complaint platforms (consumercomplaints.in; voxya.com)|C. Non-app natural|requests + BeautifulSoup, robots-respecting|8,000|Meso to lower-meso|
|12|Reddit r/IndiaHealth, r/AskDocsIndia, r/india (health-tagged threads)|D. Acrolectal control|PRAW (official Reddit API)|5,000|Acrolect to upper-meso|
|13|Speaker-elicited paired rewrites of LiveQA/MedQuAD items|E. Controlled elicited arm|Prolific + academic and diaspora networks; IRB-gated|300 paired|Targeted lower-meso and basilectal|
## **3.3 Notes on key sources**
Two sources warrant explicit justification because they carry disproportionate weight in the design.

- **Amazon India and Flipkart health-product reviews (Source 6).** Health-app reviews capture delivery, pricing, and app-bug complaints, only a small fraction of which express a health information need. Product reviews for supplements, OTC medicines, BP monitors, glucose meters, and Ayurvedic products are different in kind: reviewers routinely describe symptoms, treatment outcomes, and concerns in their own words. This is the strongest in-domain basilectal source available.
- **Reddit health subreddits as acrolectal control (Source 12).** Without an acrolectal control source, the cline-distribution analysis cannot demonstrate that the basilectal-leaning sources actually differ from the acrolectal end. Reddit's Indian-English health subreddits are reliably acrolectal because of the demographic that uses Reddit, which is exactly the contrast needed for the distribution figure to carry signal.
- **Speaker-elicited rewrites (Source 13).** Online text is known to skew mesolectal; the deepest basilectal layer requires controlled elicitation. A small set (~300 paired) of basilectal/low-proficiency Indian-English speakers rewriting standard reference health questions in their own variety gives a controlled, matched arm. This source is blocked until IRB approval clears; the other twelve sources proceed in parallel.
# **4. Subtask Breakdown**
Eleven subtasks executed in dependency order. Subtask 4.2 (Terms-of-Service notes and IRB submission) and 4.4 (de-identification) run in parallel with scraping rather than gating it.
## **4.1 Source-sampling pilot**
Owner: Phase 1 lead.

Purpose: replace the plausibility argument behind the 13-source list with evidence. The output is a pass-rate table that survives reviewer scrutiny.

Procedure:

1. For each of the 13 sources, retrieve 200 items via the official API (or polite scraping where API is absent), without filtering.
1. Hand-tag each item on three Boolean axes: (a) monolingual English by visual inspection, (b) expresses a health information need or symptom report, (c) exhibits at least two basilectal features from the inventory in Appendix B.
1. Compute per-source pass rates for each filter and the joint pass rate.
1. Refine target Ns in §3.2 based on observed joint pass rates: target\_N(raw) ≈ desired\_filtered\_N divided by joint\_pass\_rate.

Acceptance: pass-rate table written into the source registry with per-source numbers and a one-line justification for any source whose joint pass rate falls below 5%.
## **4.2 Terms-of-Service notes and IRB submission**
Owner: Phase 1 lead, with Dr. Singh signing the IRB.

ToS procedure: for each of the 13 sources, record (a) the clause governing automated access, (b) the robots.txt directive, (c) whether an official API exists, (d) any research-use carve-out, (e) the redistribution policy for the resulting corpus. Any source whose status is ambiguous receives explicit sign-off from Dr. Singh; if sign-off cannot be given, the source is dropped and replaced.

IRB protocol scope: minimal-risk research on (i) publicly posted online text and (ii) speaker-elicited rewrites collected later. The protocol states the de-identification procedure (4.4), the consent form for elicited rewrites, the data-retention policy, and the release plan (validated evaluation subset public; training data documented procedure or selective release).

Scraping of unambiguously-public sources via official APIs (YouTube Data API, Reddit PRAW) is permitted to begin in parallel with IRB. Elicited collection (Source 13) and any data release activity is blocked until IRB clears.
## **4.3 Per-source scraping infrastructure**
Owner: Student B.

All thirteen scrapers commit to the unified schema in Appendix A. Each scraper is a separate Python module under src/scrapers/, exposing a single fetch(query\_params) generator. The driver script src/run\_scrape.py orchestrates all sources with per-source rate limiters.

Engineering rules (non-negotiable):

- Conservative rate limits: 1 request per second for non-API sources; respect each official API's documented quota.
- Persist raw HTML or raw JSON alongside extracted text, in a separate raw/ bucket.
- Idempotent fetching: every item has a deterministic item\_id (source + content hash) so re-runs do not duplicate.
- Logging: per-source counters for items fetched, items rejected (with reason code), and rate-limit hits, written to logs/scrape\_{source}\_{date}.jsonl.
- Backoff: exponential on HTTP 429 and 5xx, with a hard maximum of 5 retries per item.

Per-source notes:

- **Sources 1–5, 7–9 (Play Store reviews):** use the google-play-scraper Python package. App package IDs must be confirmed by opening the live listing — guessed IDs break silently. Pull all available reviews sorted by most recent first, capped at the target N. Store the original posted-date and reviewer's app-version as covariates.
- **Source 6 (Amazon / Flipkart product reviews):** use Amazon Product Advertising API (PA-API 5.0) for Amazon and the Flipkart Affiliate API for Flipkart. If API access is delayed, fall back to a curated category list of ~50 health products per platform and a polite scraper that respects robots.txt with a 2-second delay. Required categories: Supplements, Vitamins, Health Monitors, OTC Medication, Ayurveda, Diabetic Care, Personal Care.
- **Source 10 (YouTube comments):** YouTube Data API v3 with project quota 10,000 units/day; commentThreads.list costs 1 unit per call. Channel selection: 30–50 channels curated by Dr. Singh and the team for Indian audience and health/home-remedy content. Include both formal-medical channels (likely acrolectal) and folk-remedy channels (likely lower-cline) deliberately.
- **Source 11 (consumer complaints):** consumercomplaints.in and voxya.com. Both have public, indexable post pages. Restrict to health-category posts. Polite scraping at 1 request per 2 seconds; honour robots.txt.
- **Source 12 (Reddit):** PRAW (Python Reddit API Wrapper) against r/IndiaHealth, r/AskDocsIndia, and health-tagged posts from r/india.
- **Source 13 (speaker-elicited):** blocked on IRB. Once cleared, recruit via Prolific (filter: India residence, fluent in Hindi, self-reported intermediate-or-below English fluency) and through Dr. Singh's academic and diaspora networks for the deeper-basilectal layer. Each participant rewrites 5–10 reference health questions in their own variety; reference identity preserved so the pair is matched.
## **4.4 De-identification pipeline**
Owner: Student C.

Procedure:

1. Strip URLs, @-mentions, hashtags carrying personal information, phone numbers (regex), email patterns (regex), and Aadhaar-like 12-digit sequences.
1. Apply spaCy NER (en\_core\_web\_lg, with a fine-tuned Indian-English adaptation if time permits) to identify person names, locations, and organisations.
1. Replace with typed placeholders: [USER], [LOC], [ORG], [PHONE], [EMAIL], [ID]. Crucially, do NOT redact to a single placeholder — preserve type, because some basilectal features (article omission around proper nouns) are conditioned on noun type.
1. Hand-annotate a 200-item evaluation set independently by two students; report de-identification recall against this set. Target recall ≥ 95%.

Acceptance: de-id recall report exists, with the value ≥ 95% or a documented action plan for the gap.
## **4.5 Language identification and code-mixing separation**
Owner: Student C.

Off-the-shelf LID (fastText-176, langdetect) performs poorly on Romanized Hindi-English code-mixing. The pipeline uses dedicated tooling:

1. Run bhasha-LID (or, as a fallback, the L3Cube CMI tagger) at word level on every item.
1. Compute the Das & Gambäck Code-Mixing Index (CMI) per item: CMI = 100 × (1 − max\_lang\_count / total\_lang\_tokens) for items with both Hindi and English tokens; CMI = 0 for monolingual items.
1. Stratify items into three buckets: monolingual English (CMI ≤ 5), low code-mixing (5 < CMI ≤ 30), heavy code-mixing (CMI > 30).
1. The basilectal-Indian-English candidate pool is the monolingual-English bucket. The low code-mixing bucket is retained as an optional contrast condition. The heavy code-mixing bucket is set aside; it is the object of code-switching research, not this project.

Acceptance: per-source CMI-bucket distribution table is reported.
## **4.6 Health-relevance filtering**
Owner: Student C.

Realistic expectation: per-source pass rates of 5–20%. The pipeline below makes those pass rates measurable and reportable.

1. Build a 400-item labeled training set: 200 positive (health-information-seeking or health-experience-reporting) and 200 negative (logistics, app bugs, unrelated content), drawn proportionally from the 13 sources.
1. Three students annotate the same 100 items independently; report Krippendorff's α with nominal distance. Disagreements are adjudicated by the Phase 1 lead. Below α = 0.65, the guidelines are rewritten and a second round is run.
1. Fine-tune a small classifier (multilingual XLM-R-base, or BioClinicalBERT if monolingual-English performance is preferred) on the labeled set using stratified 5-fold cross-validation. Report F1 and per-class precision and recall.
1. Apply the classifier at a precision-optimized threshold (target precision ≥ 0.85) across all CMI-monolingual items from all 13 sources.
1. Report per-source pass rates.
## **4.7 Basilectal-feature tagger**
Owner: Student C, with Phase 1 lead review. This is the methodological-novelty payload of Phase 1.

Existing Indian-English feature taggers operate at the type level (the feature is present in the variety) rather than the item level (this specific item exhibits feature F at position P). For cline positioning, item-level tags are required.

Build process:

1. Adopt the initial inventory of ~25 Indian-English basilectal features in Appendix B, drawn from eWAVE, Multi-VALUE's Indian English profile, Lange (2020), and Sailaja (2009). The inventory is refined empirically by observed frequency in the seed corpus.
1. For each feature, implement a deterministic detector based on POS-pattern matching (using stanza or spaCy) and morphosyntactic rules. The detector emits (feature\_id, token\_span) tuples.
1. Where the deterministic detector is known to false-positive (e.g., article omission requires noun-type context; progressive-with-statives requires the verb to be on a stative list), train a small classifier (logistic regression on local lexical and POS context, or DistilBERT-base fine-tuned) on a small annotated set to filter false positives.
1. Build a held-out 300-item test set, hand-annotated by two students; report per-feature precision and recall, and feature-level Krippendorff's α with nominal distance.
1. Package as a pip-installable Python library indeng-features with a model card stating training data, expected use, and known failure modes.

Acceptance: per-feature precision and recall reported; macro-averaged F1 ≥ 0.70 across the 25 features.
## **4.8 Cline-position estimator**
Owner: Phase 1 lead.

For each item i, compute:

`    `cline\_score(i) = Σ\_f  w\_f × (count\_f(i) / token\_count(i)) × 1000

where w\_f is the feature's basilectal centrality weight, derived empirically as follows. For each feature f, compute the ratio of its frequency in a hand-curated basilectal seed set (~100 items, curated by Dr. Singh and team) to its frequency in ICE-India (the acrolectal reference). Features common in both varieties receive low weight; features that strongly distinguish basilectal from acrolectal receive high weight. Normalise weights so they sum to 1.

Items are then placed on a continuous 0 (acrolect) to 100 (deep basilect) scale by rescaling the score distribution. Cluster into three bins (acrolect / mesolect / basilect-leaning) using a 3-component Gaussian Mixture Model, with bin labels assigned by the rank of bin means.

Justification for the weighting choice: without empirical weights, the cline score reduces to a feature count, which measures feature density rather than cline distance. Empirical weights tied to the basilectal-versus-acrolectal frequency ratio give a defensible answer to "why is this a cline measurement."

Acceptance: scored corpus delivered with per-item cline\_score, plus a one-page methods note describing weight derivation.
## **4.9 Cross-source distribution analysis**
Owner: Phase 1 lead.

Outputs (each becomes a figure or table in the paper):

- Figure 1: stacked density of cline scores per source, with sources ordered by median score. Expected pattern: Reddit at the low end; the five health apps in a middle band; Amazon/Flipkart health-product reviews and YouTube health-channel comments with the widest spread; ShareChat, Moj, and Dailyhunt with the longest right tail.
- Figure 2: per-source GMM mixture weights (% acrolect / mesolect / basilect-leaning) as a stacked bar.
- Table A: per-source N, pass-rates at each filter stage, mean cline score, GMM bin proportions.
- Table B: projection of ICE-India and CORINNE through the same cline estimator, demonstrating that existing Indian-English corpora do not cover the lower decile observed in this corpus.

Headline quantitative claim to target: "online Indian English health text from sources X and Y exhibits N% of items below the lower decile of ICE-India's projected cline distribution."
## **4.10 Natural-vs-synthetic pilot**
Owner: Phase 1 lead.

Purpose: test the project's headline claim before committing to full evaluation collection.

1. Sample 100 items from the lower-cline bin of the corpus (cline\_score in the top 25% of the distribution; basilect-leaning by GMM assignment).
1. Run all six models from the prior IJCAI workshop paper (refreshed to current public checkpoints) on these 100 items, with deterministic decoding.
1. Generate a matched synthetic arm: for each of the 100 items, apply the prior paper's synthetic-perturbation procedure to the corresponding reference-standard item, at feature-frequency stratification matched per-item. Both arms must have matched feature densities — this is essential to interpret the comparison.
1. Compute BERTScore-F1, ROUGE-L, and Medical Concept Overlap recall for both arms. Report paired bootstrap 95% confidence intervals.
1. Write a 1-page memo with the headline number: synthetic-versus-natural mean delta on the primary metric, CI overlap status, and a go/no-go recommendation.

Decision rule: if delta ≥ 2 BERTScore-F1 points with non-overlapping 95% CIs, proceed to A\*-level framing. If delta < 1 with overlapping CIs, pivot the framing toward the cline-measurement contribution as primary and the divergence as secondary.
## **4.11 Power analysis**
Owner: Phase 1 lead.

From the pilot's observed effect size and variances, compute the required N for the full elicited collection:

`    `N\_required = (z\_(1−α/2) + z\_(1−β))² × (σ²\_natural + σ²\_synthetic) / Δ²

for α = 0.05, β = 0.20 (80% power), and Δ equal to the pilot's observed delta on the primary metric. The result will almost certainly lie between 300 and 800 items per condition; use it to size the elicited rewrite collection from the IRB-approved Prolific recruitment.
# **5. Roles and Responsibilities**
Three students plus faculty supervision. Roles are owned, not shared; cross-help is welcome but accountability is single.

|**Role**|**Person**|**Responsibilities**|
| :- | :- | :- |
|Phase 1 lead|Jayanth|Owns D1, D6, D7, D8, D9. Coordinates between Student B and Student C. Runs the source-sampling pilot (4.1), the cline-position estimator (4.8), the cross-source distribution analysis (4.9), the natural-vs-synthetic pilot (4.10), and the power analysis (4.11). Author of the draft paper section.|
|Engineering lead|Student B|Owns D2, D3. Builds and runs all 13 scrapers (4.3). Maintains the unified schema (Appendix A). Owns the raw bucket and the rate-limiting and retry infrastructure. Pair-codes the LID/CMI step with Student C.|
|Annotation lead|Student C|Owns D4, D5. Builds the de-identification pipeline (4.4), the LID/CMI separation (4.5), the health-relevance filter (4.6), and the basilectal-feature tagger (4.7). Coordinates inter-annotator agreement rounds with the lead and Student B.|
|Faculty supervisor|Dr. Neeraj Singh|Weekly touchpoints. Signs ToS notes (4.2) and IRB protocol (4.2). Curates the YouTube channel list and the Amazon/Flipkart product category list (4.3). Provides the basilectal seed set for cline-weight derivation (4.8). Final reviewer of D6, D7, D8, D9.|
# **6. Quality Gates**
A gate is a numeric or binary criterion that, if not satisfied, halts downstream work until remedied. Soft gates can be bypassed with the faculty supervisor's written approval; hard gates cannot.

|**Gate**|**Criterion**|**Type**|
| :- | :- | :- |
|IRB submitted|Email acknowledgement from Mahindra IRB office on file|Hard|
|Source pass-rate table exists|13-row table with per-source numbers for the three filters and the joint rate; under-5% sources flagged with justification|Soft|
|CMI distribution reported|Per-source CMI-bucket counts written to logs/; monolingual-English fraction per source ≥ 10% (or source dropped)|Hard|
|De-id recall ≥ 95%|Hand-annotated 200-item de-id evaluation set; recall computed and ≥ 95% (or remediation plan exists)|Hard|
|Annotator agreement α ≥ 0.65|Krippendorff's α on the health-relevance training set; below threshold, guidelines are revised and a second round run|Hard|
|Per-source filter pass rates|13-row table of post-filter pass rates; any source falling below 1% pass-rate triggers a one-line justification or drop|Soft|
|Feature tagger macro-F1 ≥ 0.70|On the held-out 300-item set; per-feature precision and recall reported|Hard|
|Cline weights documented|One-page methods note explaining w\_f derivation; basilectal seed set described|Hard|
|Distribution figures and tables exist|Figures 1–2 and Tables A–B drafted to a quality suitable for paper inclusion|Soft|
|Go/no-go memo issued|1-page memo with pilot delta, CI status, and a single recommendation|Hard|
# **7. Risk Register**

|**Risk**|**Lik.**|**Imp.**|**Mitigation**|**Owner**|
| :- | :- | :- | :- | :- |
|IRB approval delayed, blocking elicited collection (Source 13) and any data release|M|M|Front-load all 12 API-based sources; Phase 1 publishable output does not depend on Source 13. Elicited rewrites can extend into the next phase if necessary.|Faculty|
|Google Play scraping rate-limited or IP-blocked|M|M|Use google-play-scraper with realistic User-Agent at 1 req/sec; per-app rotation; resume-able fetching. Fall back to a smaller per-app N if needed.|Student B|
|YouTube Data API quota exhaustion (10k units/day)|M|L|Apply for higher quota at Week 1 (free, takes 1–2 weeks). Until granted, restrict to the curated channel list and prioritise comments per video.|Student B|
|Amazon/Flipkart API access denied or delayed|M|M|Apply for Amazon PA-API 5.0 and Flipkart Affiliate API immediately. Fall back to a curated category-level polite scraper respecting robots.txt.|Student B|
|Health-relevance pass rate < 5% across most sources|M|H|Treat the low pass-rate finding as a paper-worthy observation; rebalance source mix toward Amazon/Flipkart product reviews and YouTube comments, which have the highest expected health-relevance.|Phase 1 lead|
|Annotator agreement below α = 0.65 on the first round|M|L|Standard remediation: rewrite the guidelines, hold a calibration session, run a second round on a fresh sample.|Student C|
|Feature tagger macro-F1 below 0.70|M|M|Restrict the inventory to the top-N features with the highest individual F1; drop ambiguous features. A smaller-but-cleaner inventory is preferable to a larger-but-noisier one.|Student C|
|Natural-vs-synthetic pilot shows no divergence|M|H|Pivot the project framing: the cline-measurement contribution becomes primary; the comparison becomes a secondary finding. The corpus and tagger remain publishable.|Phase 1 lead|
|Online corpus skews mesolectal (anticipated)|H|M|Phase 1 framing already accounts for this: the contribution is cline-positioned characterisation. The elicited arm (Source 13) pushes toward the deeper-basilectal end.|Faculty|
|Students B and C bottleneck on each other|L|M|Weekly 30-minute B↔C sync; pair-code the LID/CMI handoff and the filter-tagger handoff.|Phase 1 lead|
# **Appendix A. Unified Data Schema**
Every scraper writes records conforming to this schema. Records that fail validation are written to a separate quarantine partition.

|**Field**|**Type**|**Description**|
| :- | :- | :- |
|item\_id|string|Deterministic ID. Format: source\_code + ':' + sha256(raw\_content)[:16].|
|source|string|Source code: tata1mg, pharmeasy, practo, apollo247, netmeds, amazon\_health, flipkart\_health, sharechat, moj, dailyhunt, youtube\_health, complaints, reddit\_india\_health, elicited.|
|retrieved\_at|ISO-8601 string|UTC timestamp of retrieval.|
|posted\_at|ISO-8601 string or null|Original posting timestamp where available.|
|raw\_text|string|Raw textual content before any cleaning.|
|clean\_text|string|After de-identification and normalisation; consumed by downstream stages.|
|metadata\_json|JSON string|Source-specific extras: app version, channel ID, product category, subreddit, etc.|
|language\_id\_primary|string|Primary language code, e.g. en, hi, mr.|
|lang\_confidence|float|Language-ID confidence in [0, 1].|
|cmi|float|Code-Mixing Index (Das & Gambäck); 0 for monolingual.|
|cmi\_bucket|string|One of: monolingual\_en, low\_cm, heavy\_cm.|
|health\_relevance\_score|float|Classifier output in [0, 1].|
|health\_relevant\_flag|boolean|True if health\_relevance\_score ≥ threshold (precision ≥ 0.85).|
|feature\_tags|JSON array|List of (feature\_id, token\_span) tuples emitted by the feature tagger.|
|feature\_count|integer|Total feature occurrences.|
|cline\_score|float|Per-item cline score in [0, 100].|
|cline\_bin|string|GMM-assigned bin: acrolect, mesolect, basilect\_leaning.|
|deidentified\_flag|boolean|True after the de-id pipeline has been applied.|
|quarantine\_reason|string or null|If non-null, this record failed validation.|
# **Appendix B. Initial Basilectal Feature Inventory**
Twenty-five features drawn from eWAVE, Multi-VALUE's Indian English profile, Lange (2020), and Sailaja (2009). The inventory is initial; it will be refined empirically based on observed frequency in the seed corpus.

|**#**|**Feature**|**Example (illustrative)**|**Source**|
| :- | :- | :- | :- |
|F01|Copula deletion (be)|he doctor at this clinic|eWAVE F57|
|F02|Progressive with stative verbs|I am knowing the symptoms|eWAVE F88|
|F03|Invariant tag isn't it|you took medicine isn't it|eWAVE F165|
|F04|Definite article omission|I went to hospital yesterday|eWAVE F62|
|F05|Indefinite article omission|doctor said I have fever|eWAVE F61|
|F06|Article over-extension|the doctor told the medicine is good|eWAVE-adjacent|
|F07|Prepositional substitution (since for for)|I have fever since two days|Lange 2020|
|F08|Reduplication for intensity / distribution|small small spots are coming|Sailaja 2009|
|F09|Focus-marker only postposed|yesterday only it started|Lange 2020|
|F10|Resumptive pronoun in relative clauses|the medicine which you gave it|Multi-VALUE / eWAVE|
|F11|Non-canonical word order (OV residue)|tablet to take when|Sailaja 2009|
|F12|Topic-comment fronting|my mother she having BP|eWAVE F195|
|F13|Pluralisation of mass nouns|informations about the disease|eWAVE F55|
|F14|Number agreement gaps (existential there)|there is many doctors|eWAVE F172|
|F15|Generalised what relativiser|the tablet what doctor gave|eWAVE-adjacent|
|F16|Pleonastic itself (emphatic)|the pain itself coming again|Sailaja 2009|
|F17|Habitual will / Future will for present|she will come daily to clinic|eWAVE F127|
|F18|Perfect with definite past adverbial|I have taken medicine yesterday|eWAVE F100|
|F19|Subject pronoun drop (anaphoric)|took the medicine but Ø not working|eWAVE F42|
|F20|Dative subjects (calque)|to me it is paining|Sailaja 2009|
|F21|Light-verb constructions calqued|doing the operation tomorrow|Lange 2020|
|F22|Quantifier scope reordering (much vs many)|many fever I am having|Sailaja 2009|
|F23|Subordinator over-extension (only-conditional)|if I will take then only|Lange 2020|
|F24|Tag concord variation (no?)|you took the pill, no?|eWAVE-adjacent|
|F25|Discourse-marker calque (na)|you understand na|Sailaja 2009|

**Refinement procedure during 4.7:** compute observed frequency of each feature in (a) the seed corpus and (b) the basilectal seed set. Features observed in fewer than 50 items across the seed corpus are flagged for either rule-tightening (if detector is over-restrictive) or removal (if the feature is genuinely absent at this text register). Removed features are documented but do not appear in the final tagger.
# **References**
- Bhatt et al. (2022). Re-contextualizing Fairness in NLP: The Case of India. AACL.
- Das & Gambäck (2014). Identifying Languages at the Word Level in Code-Mixed Indian Social Media Text. ICON.
- Faisal et al. (2024). DialectBench: An NLP Benchmark for Dialects, Varieties, and Closely-Related Languages.
- Held et al. (2023). Material Lenses on Coded Language and Discursive Bias in Dialogue Datasets. ACL.
- Kachru, B. B. (1983). The Indianization of English.
- Khudabukhsh, Palakodety, Carbonell (2020). On NLP Methods Robust to Noisy Indian Social Media Data. AI for Social Good Workshop.
- Kortmann & Lunkenheimer (eds.) (2013). eWAVE: Electronic World Atlas of Varieties of English.
- Krippendorff, K. (2018). Content Analysis: An Introduction to Its Methodology. 4th edition.
- Lange, C. (2020). The Syntax of Spoken Indian English.
- Sahoo et al. (2024). IndRegBias: A Dataset for Studying Indian Regional Biases in English and Code-Mixed Social Media Comments.
- Sailaja, P. (2009). Indian English. Edinburgh University Press.
- Xiong et al. (2024). MedRAG: Benchmarking Retrieval-Augmented Generation for Medical Question Answering.
- Ziems et al. (2023). Multi-VALUE: A Framework for Cross-Dialectal English NLP. ACL.

