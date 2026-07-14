from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from .engines import ExtractorEngine, RuleBasedExtractor
from .filing import load_filing_text
from .models import EventCandidate, EventType, ExtractionConfig
from .taxonomy import load_taxonomy


class Form8KTextFactorAgent:
    def __init__(
        self,
        taxonomy: tuple[EventType, ...] | None = None,
        config: ExtractionConfig | None = None,
        extractor: ExtractorEngine | None = None,
    ) -> None:
        self.taxonomy = taxonomy or load_taxonomy()
        self.config = config or ExtractionConfig()
        self.extractor = extractor or RuleBasedExtractor()

    def run_text(self, document_text: str) -> list[EventCandidate]:
        last_candidates: list[EventCandidate] = []
        for _ in range(self.config.max_extraction_attempts):
            candidates = self.extractor.extract(document_text, self.taxonomy, self.config)
            accepted = [
                candidate
                for candidate in candidates
                if self._schema_is_valid(candidate)
                and candidate.grounding_score >= self.config.grounding_threshold
                and candidate.quality_score >= self.config.min_quality_score
            ]
            if accepted:
                return self._best_by_event_type(accepted)
            last_candidates = candidates
        return self._best_by_event_type(last_candidates)

    def run_file(self, path: Path) -> list[EventCandidate]:
        return self.run_text(load_filing_text(path))

    def summarize(self, source_path: Path, factors: Iterable[EventCandidate]) -> dict:
        rows = list(factors)
        return {
            "source_file": str(source_path),
            "method": {
                "schema_constraint": [
                    {
                        "primary_category": event.primary_category or event.category,
                        "secondary_category": event.secondary_category,
                        "tertiary_category": event.event_type,
                    }
                    for event in self.taxonomy
                ],
                "quote_grounding": {
                    "ngram_size": self.config.grounding_ngram_size,
                    "minimum_match_ratio": self.config.grounding_threshold,
                },
                "max_extraction_attempts": self.config.max_extraction_attempts,
                "grader": "independent quote-only grader, 1-5",
            },
            "factors": [asdict(row) for row in rows],
        }

    def _schema_is_valid(self, candidate: EventCandidate) -> bool:
        for event in self.taxonomy:
            if event.event_type == candidate.tertiary_category:
                return not event.item_codes or candidate.item_code in event.item_codes
        return False

    def _best_by_event_type(self, candidates: list[EventCandidate]) -> list[EventCandidate]:
        best: dict[tuple[str, str | None], EventCandidate] = {}
        for candidate in candidates:
            key = (candidate.tertiary_category, candidate.item_code)
            current = best.get(key)
            candidate_rank = (candidate.quality_score, candidate.grounding_score, len(candidate.quote))
            current_rank = (
                (current.quality_score, current.grounding_score, len(current.quote)) if current else (-1, -1.0, -1)
            )
            if candidate_rank > current_rank:
                best[key] = candidate
        return list(best.values())
