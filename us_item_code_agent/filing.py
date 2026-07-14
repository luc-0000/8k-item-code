from __future__ import annotations

import html
import re
from pathlib import Path


def clean_filing(raw: str) -> str:
    raw = re.sub(r"[\r\n]+", " ", raw)
    without_hidden = re.sub(r'(?is)<div[^>]+style="[^"]*display:\s*none[^"]*"[^>]*>.*?</div>', " ", raw)
    without_scripts = re.sub(r"(?is)<(script|style).*?</\1>", " ", without_hidden)
    with_breaks = re.sub(r"(?i)<br\s*/?>", "\n", without_scripts)
    with_breaks = re.sub(r"(?i)</(p|div|tr|table|h[1-6])>", "\n", with_breaks)
    without_tags = re.sub(r"(?s)<[^>]+>", " ", with_breaks)
    decoded = html.unescape(without_tags).replace("\xa0", " ")
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in decoded.splitlines()]
    return "\n".join(line for line in lines if line)


def load_filing_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8", errors="replace")
    if re.search(r"<html|<body|<p|<ix:", raw, flags=re.IGNORECASE):
        return clean_filing(raw)
    return re.sub(r"\s+", " ", raw).strip()


def split_sentences(text: str) -> list[str]:
    sentences: list[str] = []
    boundaries = re.compile(r"(?<=[.!?])\s+(?=(?:On|The|Mr\.|Ms\.|There|Item|SECTION|[A-Z]))")
    for line in text.splitlines():
        protected = _protect_abbreviations(line)
        for sentence in boundaries.split(protected):
            restored = _restore_abbreviations(sentence.strip())
            if restored:
                sentences.append(restored)
    return sentences


def _protect_abbreviations(text: str) -> str:
    protected = text
    for abbreviation in ("Mr.", "Ms.", "Mrs.", "Dr.", "Prof.", "Inc.", "Corp.", "Ltd.", "LLC."):
        protected = protected.replace(abbreviation, abbreviation.replace(".", "<DOT>"))
    return protected


def _restore_abbreviations(text: str) -> str:
    return text.replace("<DOT>", ".")


def extract_item_code(context: str) -> str | None:
    matches = re.findall(r"\bItem\s+([0-9]\.[0-9]{2})\b", context, flags=re.IGNORECASE)
    return matches[-1] if matches else None


def split_item_sections(text: str) -> list[tuple[str | None, str]]:
    lines = text.splitlines()
    sections: list[tuple[str | None, list[str]]] = []
    current_code: str | None = None
    current_lines: list[str] = []

    for line in lines:
        code = extract_item_code(line)
        if code:
            if current_lines:
                sections.append((current_code, current_lines))
            current_code = code
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_code, current_lines))

    return [(code, "\n".join(section_lines).strip()) for code, section_lines in sections if "\n".join(section_lines).strip()]
