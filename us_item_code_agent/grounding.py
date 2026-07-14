from __future__ import annotations

import re


def normalize_words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def ngrams(words: list[str], size: int) -> set[tuple[str, ...]]:
    if len(words) < size:
        return set()
    return {tuple(words[i : i + size]) for i in range(len(words) - size + 1)}


def quote_grounding_score(document_text: str, quote: str, ngram_size: int) -> float:
    quote_ngrams = ngrams(normalize_words(quote), ngram_size)
    if not quote_ngrams:
        return 0.0
    document_ngrams = ngrams(normalize_words(document_text), ngram_size)
    matches = sum(1 for item in quote_ngrams if item in document_ngrams)
    return matches / len(quote_ngrams)
