# IRB Protocol Draft: Basilectal Indian English Health-Query Corpus

**Research Title:** Source-Stratified Basilectal Indian English Health-Query Corpus and Cline-Position Estimator

**Scope:** Minimal-risk research on (i) publicly posted online text and (ii) speaker-elicited rewrites to be collected with informed consent.

---

## 1. Research Objective

This study collects and analyzes online Indian English health text written by speakers across the English-proficiency and acrolectal-to-basilectal cline. The goal is to measure how small medical AI models perform on naturally-grounded basilectal (colloquial, lower-proficiency) Indian English versus rule-generated synthetic variants, and to release a reusable corpus and feature tagger for the research community.

---

## 2. Research Scope

### Phase 1: Public Data Collection (IRB-eligible without consent; IRB review recommended)

Publicly posted online text from 12 sources (freely available via public APIs or polite scraping, terms of service compliant):

- Play Store app reviews (health and social apps): ~20,000 items
- YouTube comments (health and home-remedy channels): ~15,000 items
- Reddit health subreddits (r/IndiaHealth, r/AskDocsIndia, r/india): ~5,000 items
- Consumer complaint platforms (consumercomplaints.in, voxya.com): ~8,000 items
- Amazon/Flipkart health product reviews (via public dataset): ~8,000 items

**Total**: ~56,000–80,000 items pre-filter; filtered down to ~7,000–10,000 health-relevant monolingual English items.

### Phase 2: Speaker-Elicited Rewrites (IRB-gated; requires informed consent)

~300 paired (baseline, rewrite) tuples from speakers recruited via Prolific and academic networks:

- Participants are recruited from India, self-report intermediate-or-below English fluency, and rewrite 5–10 standard health questions into their own variety.
- **Status**: Blocked on this IRB approval.

---

## 3. Risk Assessment

### Phase 1 (Public Data): Minimal Risk

- **Data source**: Publicly posted text, freely accessible via public APIs or robots.txt-compliant scraping.
- **No direct participant involvement**: No recruitment, no interaction, no survey or interview.
- **De-identification**: All URLs, mentions, phone numbers, emails, and Aadhaar-like sequences are stripped before storage and release (see §5 below).
- **Retention and release**: De-identified corpus will be released to the research community (validated evaluation subset public; training data via documented procedure).
- **Conclusion**: Risk equivalent to minimal risk; no prospect of direct benefit.

### Phase 2 (Elicited Rewrites): Low Risk

- **Data source**: Consented participant rewrites.
- **Informed consent**: Informed consent form (see Appendix A) explains study purpose, data use, retention, and release.
- **De-identification**: Same as Phase 1; typed placeholders replace PII.
- **Retention**: 2 years post-publication (or until 3-year embargo expires, whichever is later).
- **Release**: Selective release under DUA or public data statement, depending on participant preference (to be offered at consent).

---

## 4. De-Identification Procedure

### Automated De-Identification Pipeline (Phase 1 and 2)

All items undergo the following procedure before storage and before any release:

1. **Regex stripping**:
   - Phone numbers: `\b[\d\s\-()]{10,}\b` → `[PHONE]`
   - Email addresses: `[\w\.-]+@[\w\.-]+\.\w+` → `[EMAIL]`
   - Aadhaar-like 12-digit sequences: `\b\d{12}\b` → `[ID]`
   - URLs: `https?://\S+` → `[URL]`
   - Mentions (Reddit, Twitter, etc.): `@\w+` → `[USER]`
   - Hashtags: `#\w+` → `[HASHTAG]`

2. **Named Entity Recognition (spaCy en_core_web_lg + fine-tuned Indian-English adaptation if time permits)**:
   - Identify person names → `[PERSON]`
   - Identify locations → `[LOC]`
   - Identify organizations → `[ORG]`

3. **Typed placeholder substitution** (not single redaction):
   - Preserves noun-type information (e.g., article behavior around `[ORG]` differs from `[PERSON]`).
   - Enables downstream linguistic analysis.

### De-Identification Validation

- Hand-annotate a 200-item evaluation set independently by two students.
- Report de-identification recall (% of PII correctly identified and replaced).
- **Target**: Recall ≥ 95%.
- If target not met: document action plan to improve.

---

## 5. Consent and Data Use

### Phase 1 (Public Data)

- **Consent**: Not required. Public data, publicly available, no participant involvement.
- **Privacy protection**: De-identification (§4) ensures that any individual is not identified or traceable.

### Phase 2 (Elicited Rewrites): [TODO: human]

- **Informed consent form** (see Appendix A below): Explains study purpose, data use, retention, and optional public release.
- **Participant autonomy**: Participants may opt to have their rewrites excluded from public release (data retained only for internal analysis).
- **Incentive**: [TODO: human — specify incentive amount and method (e.g., Prolific payment, gift card)].

---

## 6. Data Retention and Release Policy

### Phase 1 (Public Data)

- **Retention**: Indefinite (public domain derivative).
- **Release**: De-identified corpus released to the research community:
  - **Validated evaluation subset (100 items)**: Public release, CC-BY 4.0.
  - **Training data (~7,000–10,000 items)**: Via documented procedure (DUA or selective release based on use case; e.g., non-commercial research, publication under embargo, etc.).

### Phase 2 (Elicited Rewrites): [TODO: human]

- **Retention**: 2 years post-publication or until embargo expires (whichever is later).
- **Release**: Participant consent form will offer two options:
  - (a) **Public release** (CC-BY 4.0 or similar): Text and de-identified metadata public.
  - (b) **Restricted release** (DUA): Text and metadata available only to bona-fide researchers under data-use agreement.
  - (c) **Internal only**: Data retained only for internal analysis; not released.
- **Default**: [TODO: human — specify default option].

---

## 7. IRB Questions and Clarifications

This IRB protocol covers only the minimal-risk Phase 1 and the low-risk Phase 2 (conditional on this approval). 

**Questions for IRB:**

1. [TODO: human] Does de-identified public data require an IRB determination of "human subjects research"?
2. [TODO: human] Are publicly available datasets subject to IRB oversight?
3. [TODO: human] May we proceed with Phase 1 scraping pending Phase 2 (elicited rewrites) approval, or must the two be approved together?

---

## 8. Study Personnel and Contacts

- **Principal Investigator**: [TODO: human — PI name, email, title]
- **Faculty Supervisor**: Dr. Neeraj Singh, [TODO: email, institution]
- **Study Coordinator**: Jayanth, [TODO: email]
- **Data Manager**: [TODO: human — name, email]

**For questions or concerns about this research**, contact the PI or the faculty supervisor.

**For questions about your rights as a research participant** (Phase 2 only), contact the Institutional Review Board at [TODO: IRB office, phone, email].

---

## Appendix A: Informed Consent Form (Phase 2 — Elicited Rewrites) [TODO: human]

> [Draft a simplified consent form for Phase 2 participants. Should cover:]
> 
> - **Study purpose**: We are collecting rewrites of health questions in your own variety of English to understand how AI medical assistants handle different ways of speaking English.
> - **What you will do**: Rewrite 5–10 standard health questions in your own words and variety.
> - **Time**: ~15 minutes.
> - **Risks**: Minimal. Your data will be de-identified (phone numbers, names, locations removed).
> - **Benefits**: You will receive [incentive]. The research may help improve medical AI for speakers of varieties like yours.
> - **Privacy**: Your rewritten text will be de-identified and may be released publicly or under data-use agreements. You can opt to exclude your data from public release if you prefer.
> - **Voluntary**: Participation is voluntary; you may withdraw at any time without penalty.
> - **Questions?**: Contact [TODO: PI email].

---

## Appendix B: Release Plan (Data Statement) [TODO: human]

[Draft a data statement for public release. Should cover:]

- **Dataset name**: Basilectal Indian English Health-Query Corpus, Phase 1.
- **Source**: 12 online sources (Play Store, YouTube, Reddit, consumer complaints, Amazon).
- **Size**: ~7,000–10,000 items after filtering.
- **De-identification**: PII redacted via regex and NER (see §4).
- **License**: CC-BY 4.0 (or choose another license).
- **Citation**: [TODO: cite the eventual paper].
- **Use limitations**: Non-commercial research; acknowledge data contributors; report any issues.
- **Availability**: [TODO: data repository, e.g., Zenodo, HuggingFace, OSF].

---

## Signoff

**Researcher (printed name and signature)**:

___________________________________     Date: ___________


**Faculty Supervisor (printed name and signature)**:

___________________________________     Date: ___________


**IRB Approval**: [TODO: IRB decision and approval number]

---

**Notes**:

- All fields marked `[TODO: human]` must be filled by Jayanth or faculty before submission.
- The IRB office will provide the institutional IRB contact and procedures.
- Once approved, retain a fully signed copy for the research record.
