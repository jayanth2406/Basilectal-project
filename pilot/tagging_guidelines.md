"""Tagging guidelines for the three Boolean tags in the Week 1 pilot."""

# TAGGING GUIDELINES
# ==================
# 
# Three Boolean tags, applied independently to each item.
# Each tag is judged by visual inspection; no need for formal linguistic analysis.
# 
# **Tag 1: `is_monolingual_english`**
# ---
# Judge whether the item is monolingual English (as opposed to code-mixed).
# 
# YES if:
#   - Text is entirely in English, with no substantial other-language tokens
#   - Minor: names, transliterated words (e.g., "paracetamol", "Ayurveda") are acceptable
# 
# NO if:
#   - Text contains Romanized Hindi/Urdu/other language with substantial presence
#   - Examples of NO cases:
#     - "Bahot acha medicine hai" (Hindi-English mix)
#     - "Mujhe fever ho gaya" (Hindi-English mix)
#     - "Thoda sa headache" (Hindi + English)
# 
# **Tag 2: `is_health_relevant`**
# ---
# Judge whether the item expresses a health information need or describes a health experience.
# 
# YES if:
#   - Expresses a health question: "What is the best medicine for BP?"
#   - Describes a symptom: "I have severe back pain since 3 days"
#   - Reports a health experience: "This medicine helped me a lot"
#   - Expresses health concern: "The side effects are very bad"
# 
# NO if:
#   - Complains about app bugs: "The app crashes when I open it"
#   - Complains about delivery/pricing: "Shipping took too long", "Price is too high"
#   - Unrelated to health: "The app is very fast"
#   - Only mentions a product without health context: "I use this app"
# 
# **Tag 3: `has_2plus_basilectal_features`**
# ---
# Judge whether the item exhibits **at least 2** of the 25 basilectal features listed below.
# Only mark YES if you see 2 or more distinct features.
# 
# The 25 Basilectal Indian English Features:
# 
# 1. **ART_DROP** (Article omission)
#    - "I have fever" (omitted 'a')
#    - "She is having headache" (omitted 'the')
# 
# 2. **VERB_AGREE** (Non-standard verb agreement)
#    - "He go to hospital" (instead of 'goes')
#    - "They is sick" (instead of 'are')
# 
# 3. **PROG_STATE** (Progressive with stative verbs)
#    - "I am having stomach pain" (should be 'I have')
#    - "She is knowing the doctor" (should be 'knows')
# 
# 4. **NULL_SUBJECT** (Null subject in tensed clause)
#    - "Is medicine available?" (omitted 'it')
#    - "Taking medicine daily" (omitted pronoun before tensed verb)
# 
# 5. **INVERSION** (Unusual subject-verb inversion)
#    - "Very painful is the medicine" (inverted for emphasis)
# 
# 6. **PREPOSITION** (Non-standard prepositions)
#    - "pain in stomach" (instead of 'stomach pain')
#    - "from yesterday" (temporal preposition)
# 
# 7. **DEMONSTRATIVE** (Demonstrative usage)
#    - "This side effect is serious" (using 'this' for 'such')
# 
# 8. **RELATIVE_CLAUSE** (Non-standard relative clause)
#    - "The medicine which I took it" (resumptive pronoun)
# 
# 9. **PAST_TENSE** (Non-standard past tense)
#    - "I goed to doctor" (overgeneralization)
#    - "I go yesterday" (bare past)
# 
# 10. **PERFECT** (Non-standard perfect)
#     - "I am taking this medicine since 5 days" (should be 'have been')
#     - "I have took medicine" (non-standard form)
# 
# 11. **COPULA_DROP** (Copula omission)
#     - "He sick" (omitted 'is')
#     - "The doctor good" (omitted 'is')
# 
# 12. **AUXILIARY_DROP** (Auxiliary omission)
#     - "Medicine helping me?" (omitted 'is')
#     - "You taking it?" (omitted 'are')
# 
# 13. **DOUBLE_OBJECT** (Double object marking)
#     - "I gave him the medicine to him" (redundant)
# 
# 14. **AGENT_PASSIVE** (Non-standard passive agent)
#     - "The medicine is curing by doctor"
# 
# 15. **CLITIC_PRONOUN** (Clitic pronouns or pragmatic particles)
#     - "She, she is sick" (resumptive pronoun)
#     - "I told na" (pragmatic particle)
# 
# 16. **NOUN_PLURAL** (Non-standard plurality)
#     - "much medicines" (plural after 'much')
#     - "five medicine" (omitted plural)
# 
# 17. **ADJECTIVE_FORM** (Non-standard comparatives/superlatives)
#     - "more better" (double comparative)
#     - "very unique" (intensifier on inherent superlative)
# 
# 18. **WORD_ORDER** (Non-standard word order)
#     - "Fever I have" (SOV instead of SVO)
#     - "Medicine take you?" (unusual order)
# 
# 19. **COORDINATION** (Non-standard coordination)
#     - "I took medicine and got better but side effect came" (chaining)
# 
# 20. **NEGATION** (Non-standard negation)
#     - "Not I am liking this" (fronted negation)
#     - "I no like it" (bare negation)
# 
# 21. **QUESTION_FORM** (Non-standard questions)
#     - "You are taking medicine?" (yes-no without inversion)
#     - "What you did?" (wh- without inversion)
# 
# 22. **MODAL_DROP** (Non-standard modality)
#     - "I can taking medicine" (modal + gerund)
# 
# 23. **CODE_MIXING** (Hindi/other language mixing; note separately)
#     - "mere ko bahut dard hai" (mixing)
# 
# 24. **INTONATION_PARTICLE** (Pragmatic discourse particles)
#     - "I took medicine na" (pragmatic 'na')
#     - "Fever is coming no" (sentence-final 'no')
# 
# 25. **CONSONANT_CLUSTER** (Cluster reduction, orthographic evidence)
#     - "stomer" for "customer" (reduced cluster)
# 
# 
# WORKED EXAMPLES
# ===============
# 
# **Example 1:**
# Text: "My mother she having high BP since two years, plz suggest good medicine."
# 
# - is_monolingual_english: **YES** (entirely English, only "plz" slang)
# - is_health_relevant: **YES** (describes symptom: high BP)
# - has_2plus_basilectal_features: **YES**
#   - Feature #1: PROG_STATE ("she having" instead of "she has")
#   - Feature #2: NULL_SUBJECT ("since two years" without full predicate)
#   - (Also ART_DROP: "high BP" without article, but 2+ is enough)
# 
# **Example 2:**
# Text: "The app crashed when I updated it yesterday. Please fix the bug."
# 
# - is_monolingual_english: **YES** (monolingual English)
# - is_health_relevant: **NO** (app bug complaint, not health related)
# - has_2plus_basilectal_features: **NO** (not relevant since is_health_relevant=NO)
# 
# **Example 3:**
# Text: "Bahot achha hain yeh medicine, mere ko fever se araam mil gaya."
# 
# - is_monolingual_english: **NO** (code-mixed with substantial Hindi/Urdu)
# - is_health_relevant: **YES** (reports health experience: fever relief)
# - has_2plus_basilectal_features: **NO** (code-mixing project, not basilectal-English corpus)
# 
# **Example 4:**
# Text: "I am taking this medicine from three days and headache is gone completely!"
# 
# - is_monolingual_english: **YES** (monolingual English)
# - is_health_relevant: **YES** (reports health experience: headache relief)
# - has_2plus_basilectal_features: **YES**
#   - Feature #1: PROG_STATE ("I am taking" instead of "I've been taking" or "I have taken")
#   - Feature #2: PREPOSITION ("from three days" instead of "for three days")
# 
# 
# TAGGING WORKFLOW
# ================
# 
# 1. Read each row's raw_text carefully
# 2. Apply each tag independently (tags are not conditional on each other)
# 3. For is_monolingual_english: visually inspect for other-language tokens
# 4. For is_health_relevant: ask "does this express a health need or health experience?"
# 5. For has_2plus_basilectal_features: count distinct basilectal features (at least 2 required)
# 6. When in doubt, mark 'no' (conservative bias)
# 7. Use the 'notes' column to flag edge cases or uncertain calls
# 
# Questions? Ask Jayanth (the project lead).
