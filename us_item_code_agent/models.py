from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EventType:
    event_type: str
    category: str
    item_codes: tuple[str, ...]
    definition: str
    positive_terms: tuple[str, ...]
    required_terms: tuple[str, ...]
    primary_category: str | None = None
    secondary_category: str | None = None
    taxonomy: str | None = None


@dataclass(frozen=True)
class ExtractionConfig:
    grounding_ngram_size: int = 4
    grounding_threshold: float = 0.40
    max_extraction_attempts: int = 3
    min_quality_score: int = 1


@dataclass
class EventCandidate:
    primary_category: str
    secondary_category: str
    tertiary_category: str
    item_code: str | None
    quote: str
    grounding_score: float
    quality_score: int
    factor_value: float
    definition: str
    source_hash: str

    @property
    def event_type(self) -> str:
        return self.tertiary_category
