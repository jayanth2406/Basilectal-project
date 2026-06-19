"""
Unified schema for Basilectal Indian English Health-Query Corpus.
Implements Appendix A: the complete validated data model for all 13 sources.
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field, validator


class SourceMetadata(BaseModel):
    """Per-source metadata stored in metadata_json."""
    source_code: str = Field(..., description="Source identifier (1-13)")
    retrieval_method: Optional[str] = Field(None, description="API or scraping method used")
    retrieval_timestamp: Optional[str] = Field(None, description="ISO8601 timestamp of retrieval")


class BasilectalItem(BaseModel):
    """
    The unified schema for all items in the corpus.
    Week 1 pilot fills: item_id, source, retrieved_at, posted_at, raw_text, metadata_json.
    Other fields remain null until later phases.
    """

    # Core identifying fields
    item_id: str = Field(
        ...,
        description="Deterministic ID: source_code:sha256(raw_content)[:16]",
        min_length=1,
    )
    source: int = Field(..., ge=1, le=13, description="Source identifier (1-13)")

    # Temporal fields
    retrieved_at: datetime = Field(..., description="UTC timestamp when item was retrieved")
    posted_at: Optional[datetime] = Field(
        None, description="Original posting timestamp (if available)"
    )

    # Content fields
    raw_text: str = Field(..., description="Raw text content", min_length=1)
    clean_text: Optional[str] = Field(
        None, description="After de-identification and normalisation; consumed downstream"
    )
    metadata_json: Dict[str, Any] = Field(
        default_factory=dict,
        description="Per-source metadata (app version, channel, subreddit, etc.)",
    )

    # Week 1 filtering fields (populated during pilot or later phases)
    is_monolingual_english: Optional[bool] = Field(
        None, description="Hand-tagged: is monolingual English"
    )
    is_health_relevant: Optional[bool] = Field(
        None, description="Hand-tagged: expresses health information need or symptom report"
    )
    has_2plus_basilectal_features: Optional[bool] = Field(
        None, description="Hand-tagged: exhibits at least 2 basilectal features"
    )

    # Appendix A / Phase 2+ fields (de-identified, tagged, scored)
    language_id_primary: Optional[str] = Field(
        None, description="Primary language code, e.g. en, hi, mr"
    )
    lang_confidence: Optional[float] = Field(
        None, ge=0, le=1, description="Language-ID confidence in [0, 1]"
    )
    cmi: Optional[float] = Field(
        None, ge=0, le=100, description="Code-Mixing Index; 0 for monolingual"
    )
    cmi_bucket: Optional[str] = Field(
        None, description="One of: monolingual_en, low_cm, heavy_cm"
    )
    health_relevance_score: Optional[float] = Field(
        None, ge=0, le=1, description="Health relevance classifier score in [0, 1]"
    )
    health_relevant_flag: Optional[bool] = Field(
        None, description="True if health_relevance_score crosses the precision threshold"
    )
    feature_tags: List[Dict[str, Any]] = Field(
        default_factory=list,
        description="List of (feature_id, token_span) tuples emitted by the tagger",
    )
    feature_count: Optional[int] = Field(
        None, ge=0, description="Total feature occurrences"
    )
    deidentified_flag: Optional[bool] = Field(
        None, description="True after the de-identification pipeline has been applied"
    )
    quarantine_reason: Optional[str] = Field(
        None, description="If non-null, this record failed validation"
    )

    # Backward-compatible aliases used by early Week 1 scaffolding.
    de_identified_text: Optional[str] = Field(
        None, description="De-identified version of raw_text (Phase 2)"
    )
    cmc_index: Optional[float] = Field(
        None, description="Code-Mixing Index (0-100); 0=monolingual English, 100=pure other"
    )
    basilectal_features: Optional[List[Dict[str, Any]]] = Field(
        None, description="List of detected basilectal features with spans and scores"
    )
    cline_score: Optional[float] = Field(
        None, description="Continuous cline position (0=acrolect, 100=deep basilect)"
    )
    cline_bin: Optional[str] = Field(
        None, description="Categorical cline bin: acrolect / mesolect / basilect_leaning"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "item_id": "1:a3f7b2c1e9d5f4a6",
                "source": 1,
                "retrieved_at": "2026-01-15T10:30:00Z",
                "posted_at": "2025-12-20T14:15:00Z",
                "raw_text": "I am having fever since two days, please suggest remedy",
                "metadata_json": {"app_version": "3.2.1", "reviewer_count": 42},
                "is_monolingual_english": True,
                "is_health_relevant": True,
                "has_2plus_basilectal_features": True,
            }
        }

    @validator("item_id")
    def validate_item_id_format(cls, v):
        """Ensure item_id matches source:hash format."""
        parts = v.split(":")
        if len(parts) != 2:
            raise ValueError("item_id must be 'source:hash', e.g., '1:a3f7b2c1e9d5f4a6'")
        source_code, item_hash = parts
        try:
            int(source_code)
        except ValueError:
            raise ValueError(f"item_id source part must be numeric, got {source_code}")
        if len(item_hash) != 16 or not all(c in "0123456789abcdef" for c in item_hash):
            raise ValueError(
                f"item_id hash part must be 16 hex chars, got {item_hash}"
            )
        return v

    @validator("raw_text")
    def validate_raw_text(cls, v):
        """Ensure raw_text is non-empty and reasonable length."""
        if not v or not v.strip():
            raise ValueError("raw_text cannot be empty")
        if len(v) > 100000:
            raise ValueError("raw_text exceeds 100k characters")
        return v.strip()

    @validator("cline_score")
    def validate_cline_score(cls, v):
        """Ensure cline_score is 0-100 if present."""
        if v is not None and not (0 <= v <= 100):
            raise ValueError("cline_score must be between 0 and 100")
        return v

    @validator("cmc_index")
    def validate_cmc_index(cls, v):
        """Ensure legacy CMC index is 0-100 if present."""
        if v is not None and not (0 <= v <= 100):
            raise ValueError("cmc_index must be between 0 and 100")
        return v

    @validator("cmi_bucket")
    def validate_cmi_bucket(cls, v):
        """Ensure CMI bucket matches Appendix A labels if present."""
        allowed = {"monolingual_en", "low_cm", "heavy_cm"}
        if v is not None and v not in allowed:
            raise ValueError(f"cmi_bucket must be one of {sorted(allowed)}")
        return v


class QuarantineRecord(BaseModel):
    """Record of items that failed validation, with reason."""
    source: int
    raw_input: Dict[str, Any] = Field(description="Raw input that failed validation")
    quarantine_reason: str = Field(description="Why this item failed validation")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
