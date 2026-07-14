from __future__ import annotations

import hashlib
import re
from typing import Protocol

from .filing import split_item_sections, split_sentences
from .grounding import quote_grounding_score
from .models import EventCandidate, EventType, ExtractionConfig


class ExtractorEngine(Protocol):
    def extract(self, document_text: str, taxonomy: tuple[EventType, ...], config: ExtractionConfig) -> list[EventCandidate]:
        ...


class GraderEngine(Protocol):
    def score(self, event: EventType, quote: str) -> int:
        ...


class RuleBasedQuoteGrader:
    def score(self, event: EventType, quote: str) -> int:
        quote_lower = quote.lower()
        required_hits = sum(1 for term in event.required_terms if term in quote_lower)
        positive_hits = sum(1 for term in event.positive_terms if term in quote_lower)
        if required_hits == len(event.required_terms) and positive_hits:
            return 5
        if required_hits == len(event.required_terms):
            return 4
        if required_hits or positive_hits:
            return 3
        return 1


class RuleBasedExtractor:
    def __init__(self, grader: GraderEngine | None = None) -> None:
        self.grader = grader or RuleBasedQuoteGrader()

    def extract(self, document_text: str, taxonomy: tuple[EventType, ...], config: ExtractionConfig) -> list[EventCandidate]:
        candidates: list[EventCandidate] = []
        seen: set[tuple[str, str]] = set()

        for item_code, section_text in split_item_sections(document_text):
            if item_code == "9.01":
                continue
            sentences = [sentence for sentence in split_sentences(section_text) if not self._is_noise_sentence(sentence)]
            for sentence in sentences:
                self._extract_sentence_candidates(document_text, sentence, item_code, taxonomy, config, candidates, seen)
            for sentence in self._adjacent_sentence_windows(sentences):
                if self._is_noise_sentence(sentence):
                    continue
                self._extract_sentence_candidates(document_text, sentence, item_code, taxonomy, config, candidates, seen)
        return candidates

    def _extract_sentence_candidates(
        self,
        document_text: str,
        sentence: str,
        item_code: str | None,
        taxonomy: tuple[EventType, ...],
        config: ExtractionConfig,
        candidates: list[EventCandidate],
        seen: set[tuple[str, str]],
    ) -> None:
        for event in taxonomy:
            if event.item_codes and item_code not in event.item_codes:
                continue
            if not self._event_matches(event, sentence):
                continue
            candidate = self._build_candidate(document_text, event, item_code, sentence, config)
            key = (candidate.event_type, candidate.source_hash)
            if key not in seen:
                candidates.append(candidate)
                seen.add(key)

    def _event_matches(self, event: EventType, sentence: str) -> bool:
        sentence_lower = sentence.lower()
        if sentence_lower.startswith(("item ", "section ")):
            return False
        if self._is_standard_item_title(sentence_lower):
            return False
        if self._has_negative_context(event.event_type, sentence_lower):
            return False
        if not self._role_filter_passes(event.event_type, sentence_lower):
            return False
        terms = self._candidate_terms(event)
        return any(self._term_matches(sentence_lower, term) for term in terms if term)

    def _adjacent_sentence_windows(self, sentences: list[str]) -> list[str]:
        windows: list[str] = []
        for first, second in zip(sentences, sentences[1:]):
            combined = f"{first} {second}".strip()
            if len(combined.split()) <= 160:
                windows.append(combined)
        return windows

    def _build_candidate(
        self,
        document_text: str,
        event: EventType,
        item_code: str | None,
        quote: str,
        config: ExtractionConfig,
    ) -> EventCandidate:
        grounding = quote_grounding_score(document_text, quote, config.grounding_ngram_size)
        quality = self.grader.score(event, quote)
        source_hash = hashlib.sha256(quote.encode("utf-8")).hexdigest()[:16]
        return EventCandidate(
            primary_category=event.primary_category or event.category,
            secondary_category=event.secondary_category or "",
            tertiary_category=event.event_type,
            item_code=item_code,
            quote=quote,
            grounding_score=round(grounding, 4),
            quality_score=quality,
            factor_value=round(quality / 5.0, 4),
            definition=event.definition,
            source_hash=source_hash,
        )

    def _terms_from_event_type(self, event_type: str) -> set[str]:
        words = event_type.replace("_", " ")
        terms = {words}
        if "departure" in words:
            terms.update({"resign", "resigned", "resignation", "retire", "retired", "departure"})
        if "appointment" in words:
            terms.update({"appoint", "appointed", "appointment", "elected", "election"})
        if event_type in {"quarterly_earnings", "annual_earnings", "preliminary_results"}:
            terms.update({"financial results", "results of operations", "earnings", "revenue", "net income"})
        terms.update(self._event_specific_terms(event_type))
        return terms

    def _terms_from_definition(self, definition: str) -> set[str]:
        lower = definition.lower()
        terms: set[str] = set()
        for token in ("resignation", "appointment", "appointed", "election", "elected", "departure"):
            if token in lower:
                terms.add(token)
        return terms

    def _role_filter_passes(self, event_type: str, sentence_lower: str) -> bool:
        if event_type.startswith("ceo_"):
            return self._specific_officer_event_passes(event_type, sentence_lower, ("ceo", "chief executive officer"))
        if event_type.startswith("cfo_"):
            return self._specific_officer_event_passes(event_type, sentence_lower, ("cfo", "chief financial officer"))
        if event_type == "director_departure":
            if self._is_officer_role_context(sentence_lower) and "board" in sentence_lower and "resign from the board" not in sentence_lower:
                return False
            return (
                ("resigned from the board" in sentence_lower)
                or ("resignation from the board" in sentence_lower)
                or ("director" in sentence_lower and any(term in sentence_lower for term in ("resign", "retire", "removed")))
            )
        if event_type == "director_appointment":
            return (
                ("appointed" in sentence_lower and "board" in sentence_lower and self._has_board_member_context(sentence_lower))
                or ("elected" in sentence_lower and "director" in sentence_lower)
            )
        if event_type.startswith("executive_officer_"):
            if "officers entered into" in sentence_lower or "officers entered the" in sentence_lower:
                return False
            if "chief financial officer" in sentence_lower or "chief executive officer" in sentence_lower or re.search(r"\b(cfo|ceo)\b", sentence_lower):
                return False
            if event_type == "executive_officer_appointment":
                return any(term in sentence_lower for term in ("appointed", "hire", "hired", "selected")) and (
                    "officer" in sentence_lower or "chief " in sentence_lower or "vp " in sentence_lower or "vice president" in sentence_lower
                )
            return "officer" in sentence_lower or "chief " in sentence_lower or "vp " in sentence_lower or "vice president" in sentence_lower
        if event_type == "receivership_appointment":
            return (
                "receiver" in sentence_lower
                or "conservator" in sentence_lower
                or any(term in sentence_lower for term in ("bankruptcy trustee", "appointed as trustee", "chapter 11 trustee"))
            )
        if event_type.startswith("auditor_") or event_type == "new_auditor_engagement":
            if event_type == "auditor_resignation":
                return self._has_any(sentence_lower, ("resigned", "resignation", "declined to stand for reappointment")) and self._has_auditor_context(sentence_lower)
            if event_type == "new_auditor_engagement":
                return self._has_any(sentence_lower, ("appointed", "appointment", "engaged", "retained", "approved the engagement", "approved the appointment")) and self._has_auditor_context(sentence_lower)
            return self._has_auditor_context(sentence_lower)
        if event_type == "quarterly_earnings":
            if "preliminary" in sentence_lower:
                return False
            return "quarter" in sentence_lower
        if event_type == "annual_earnings":
            return "annual" in sentence_lower or "fiscal year" in sentence_lower or "year ended" in sentence_lower
        if event_type == "preliminary_results":
            return "preliminary" in sentence_lower or "unaudited" in sentence_lower
        if event_type == "guidance_issuance_or_update":
            return self._has_any(sentence_lower, ("guidance", "outlook", "forecast", "projection")) and self._has_any(
                sentence_lower, ("issued", "updated", "reaffirmed", "raised", "lowered", "provided", "expects", "projected")
            )
        if event_type.startswith("guidance_"):
            return "guidance" in sentence_lower or "outlook" in sentence_lower
        if event_type == "preferred_stock_modification":
            return self._has_any(sentence_lower, ("preferred stock", "preferred shares", "preferred securities", "certificate of designation")) and self._has_any(
                sentence_lower, ("amended", "amendment", "modified", "converted", "conversion", "exchanged", "exchange")
            )
        if event_type == "charter_amendment":
            return self._has_any(sentence_lower, ("certificate of incorporation", "articles of incorporation", "charter", "bylaws")) and self._has_any(
                sentence_lower, ("amended", "amendment", "approved", "filed")
            )
        if event_type == "annual_meeting_results":
            return self._has_any(sentence_lower, ("annual meeting", "special meeting", "shareholders approved", "stockholders approved")) and self._has_any(
                sentence_lower, ("approved", "elected", "ratified", "votes", "voted", "proposal")
            )
        if event_type == "listing_deficiency_notice":
            return self._has_any(sentence_lower, ("notice", "letter", "notification")) and self._has_any(
                sentence_lower, ("nasdaq", "nyse", "exchange", "continued listing")
            ) and self._has_any(sentence_lower, ("deficiency", "non-compliance", "noncompliance", "not in compliance", "failed to satisfy", "minimum bid"))
        if event_type == "delisting_determination":
            if self._has_any(sentence_lower, ("would be required to issue", "could issue", "may issue", "if the")):
                return False
            return self._has_any(sentence_lower, ("delisting determination", "determined to delist", "delist")) and self._has_any(
                sentence_lower, ("nasdaq", "nyse", "exchange", "staff")
            )
        if event_type == "investor_presentation":
            return self._has_any(sentence_lower, ("investor presentation", "presentation materials", "conference presentation", "earnings presentation"))
        if event_type == "dividend_declaration":
            return "dividend" in sentence_lower and self._has_any(sentence_lower, ("declared", "announced", "approved", "record date", "payment date"))
        if event_type == "share_repurchase_program":
            return self._has_any(sentence_lower, ("repurchase program", "share repurchase", "stock repurchase", "buyback")) and self._has_any(
                sentence_lower, ("authorized", "approved", "announced", "expanded", "increased", "repurchase plan")
            )
        if event_type == "stock_split":
            return self._has_any(sentence_lower, ("stock split", "reverse split", "reverse stock split", "split ratio")) and self._has_any(
                sentence_lower, ("approved", "effect", "effective", "filed", "automatically be converted")
            )
        if event_type == "equity_compensation_grant":
            return self._has_any(sentence_lower, ("equity incentive plan", "stock incentive plan", "equity compensation plan", "restricted stock units", "stock options")) and self._has_any(
                sentence_lower, ("granted", "issued", "approved", "adopted", "reserved", "award")
            )
        if event_type == "acquisition_consideration_shares":
            return self._has_any(sentence_lower, ("shares", "common stock", "equity consideration")) and self._has_any(
                sentence_lower, ("consideration", "purchase price", "merger consideration", "acquisition consideration")
            )
        if event_type == "merger_agreement":
            return self._has_any(sentence_lower, ("merger agreement", "agreement and plan of merger", "business combination agreement")) or (
                "entered into" in sentence_lower and self._has_any(sentence_lower, ("merger", "business combination"))
            )
        if event_type == "acquisition_agreement":
            return self._has_any(sentence_lower, ("purchase agreement", "acquisition agreement", "asset purchase agreement", "stock purchase agreement")) and self._has_any(
                sentence_lower, ("acquire", "acquisition", "purchase", "sell")
            )
        if event_type == "divestiture_completion":
            return self._has_any(sentence_lower, ("completed", "closed", "consummated")) and self._has_any(
                sentence_lower, ("divestiture", "disposition", "sale of", "sold its", "disposed of")
            )
        if event_type == "asset_purchase_or_sale":
            return self._has_any(sentence_lower, ("completed", "closed", "consummated", "sold", "purchased", "acquired")) and self._has_any(
                sentence_lower, ("asset sale", "asset purchase", "assets", "real estate", "property", "intellectual property", "btc")
            )
        if event_type == "deal_termination":
            return self._has_any(sentence_lower, ("terminated", "termination", "expired", "non-renewal", "mutual agreement")) and self._has_any(
                sentence_lower, ("agreement", "merger", "collaboration", "partnership", "contract")
            )
        if event_type == "partnership_or_collaboration":
            return self._has_any(sentence_lower, ("partnership", "collaboration", "strategic alliance", "commercial agreement")) and self._has_any(
                sentence_lower, ("entered into", "agreement", "terminated", "amended", "announced")
            )
        if event_type == "restructuring_plan":
            return self._has_any(sentence_lower, ("restructuring", "cost reduction plan", "strategic realignment", "reorganization plan")) and self._has_any(
                sentence_lower, ("approved", "announced", "implemented", "plan", "initiative")
            )
        if event_type == "executive_compensation_change":
            if self._has_any(sentence_lower, ("not to renew", "will not renew", "non-renewal", "compensation committee")):
                return False
            return self._has_any(
                sentence_lower,
                ("salary", "base salary", "bonus", "cash bonus", "equity award", "stock option", "restricted stock unit", "severance", "compensation"),
            ) or ("employment agreement" in sentence_lower and self._has_any(sentence_lower, ("entered into", "amended", "approved")))
        if event_type == "debt_issuance":
            if self._is_equity_security_context(sentence_lower) or self._is_reference_only_context(sentence_lower):
                return False
            return (
                any(term in sentence_lower for term in ("notes were issued", "senior notes", "indenture", "bear interest"))
                and any(term in sentence_lower for term in ("issued", "issuance", "principal amount"))
            )
        if event_type == "warrant_or_conversion":
            if self._is_capital_structure_reference(sentence_lower):
                return False
            return ("right" in sentence_lower and "convert" in sentence_lower) or any(
                term in sentence_lower for term in ("conversion closing", "converted into", "exercise of warrants")
            )
        if event_type == "public_offering":
            return any(
                term in sentence_lower
                for term in (
                    "initial public offering",
                    "public offering",
                    "registered direct offering",
                    "at the market offering",
                    "shelf registration statement",
                    "prospectus supplement",
                    "ipo",
                )
            )
        if event_type == "private_placement":
            if self._is_debt_note_context(sentence_lower) and not self._is_equity_security_context(sentence_lower):
                return False
            return any(
                term in sentence_lower
                for term in ("private placement", "private sale", "securities purchase agreement", "accredited investors", "rule 506")
            ) or (
                "section 4(a)(2)" in sentence_lower
                and any(term in sentence_lower for term in ("shares", "common stock", "warrants", "units"))
            )
        if event_type == "credit_facility":
            if self._has_repayment_only_context(sentence_lower):
                return False
            return any(term in sentence_lower for term in ("entered into", "amended", "amendment", "announcing its entry into")) and any(
                term in sentence_lower for term in ("credit agreement", "credit facility", "revolving credit", "loan facility", "loan and security agreement", "abl facility")
            )
        return True

    def _candidate_terms(self, event: EventType) -> set[str]:
        terms = set(event.positive_terms)
        terms.update(self._terms_from_event_type(event.event_type))
        terms.update(self._terms_from_definition(event.definition))
        return terms

    def _event_specific_terms(self, event_type: str) -> set[str]:
        return {
            "executive_compensation_change": {
                "salary",
                "base salary",
                "bonus",
                "cash bonus",
                "equity compensation",
                "employment agreement",
                "rsu",
                "restricted stock unit",
                "stock option",
                "severance",
                "compensation",
            },
            "executive_officer_appointment": {
                "hire",
                "shall hire",
                "hired",
                "appointed",
                "selected",
                "vp of",
                "vice president",
            },
            "preferred_stock_modification": {
                "preferred shares",
                "preferred stock",
                "certificate of designation",
                "conversion price",
                "converted into shares",
                "exchange preferred shares",
            },
            "private_placement": {
                "private placement",
                "private sale",
                "securities purchase agreement",
                "accredited investors",
                "section 4(a)(2)",
                "rule 506",
                "unregistered",
            },
            "public_offering": {
                "initial public offering",
                "public offering",
                "registered direct offering",
                "at the market offering",
                "shelf registration statement",
                "prospectus supplement",
                "ipo",
                "underwritten offering",
            },
            "underwriting_agreement": {
                "underwriting agreement",
                "underwriter",
                "placement agent agreement",
                "placement agent",
                "sales agreement",
                "sales agent",
            },
            "auditor_resignation": {
                "resigned",
                "resignation",
                "declined to stand for reappointment",
                "independent registered public accounting firm",
            },
            "new_auditor_engagement": {
                "appointed",
                "engaged",
                "retained",
                "approved the appointment",
                "independent registered public accounting firm",
            },
            "debt_issuance": {
                "issued",
                "notes were issued",
                "senior notes",
                "aggregate principal amount",
                "bear interest",
                "indenture",
            },
            "warrant_or_conversion": {
                "convert",
                "conversion",
                "warrant",
                "pre-funded warrant",
                "convertible",
            },
            "debt_retirement": {
                "tender offer",
                "cash tender offers",
                "redeem",
                "redemption",
                "repurchase",
                "repay",
                "repaid",
                "repayment",
                "retirement",
                "accept for purchase",
            },
            "credit_facility": {
                "credit agreement",
                "credit facility",
                "revolving credit",
                "loan facility",
            },
            "guidance_issuance_or_update": {
                "guidance",
                "outlook",
                "forecast",
                "reaffirmed",
                "updated guidance",
            },
            "charter_amendment": {
                "certificate of incorporation",
                "articles of incorporation",
                "charter amendment",
                "amended charter",
            },
            "annual_meeting_results": {
                "annual meeting",
                "shareholders approved",
                "stockholders approved",
                "proposal",
                "ratified",
            },
            "listing_deficiency_notice": {
                "deficiency notice",
                "minimum bid",
                "continued listing",
                "non-compliance",
                "noncompliance",
            },
            "delisting_determination": {
                "delisting determination",
                "determined to delist",
            },
            "investor_presentation": {
                "investor presentation",
                "presentation materials",
                "conference presentation",
            },
            "dividend_declaration": {
                "declared a dividend",
                "cash dividend",
                "record date",
                "payment date",
            },
            "share_repurchase_program": {
                "share repurchase",
                "stock repurchase",
                "repurchase program",
                "buyback",
            },
            "stock_split": {
                "stock split",
                "reverse stock split",
                "reverse split",
            },
            "equity_compensation_grant": {
                "equity incentive plan",
                "equity compensation plan",
                "restricted stock units",
                "stock options",
            },
            "acquisition_consideration_shares": {
                "merger consideration",
                "acquisition consideration",
                "equity consideration",
            },
            "merger_agreement": {
                "merger agreement",
                "agreement and plan of merger",
                "business combination agreement",
            },
            "acquisition_agreement": {
                "acquisition agreement",
                "asset purchase agreement",
                "stock purchase agreement",
            },
            "divestiture_completion": {
                "completed the sale",
                "closed the sale",
                "completed the disposition",
                "disposition",
                "divestiture",
            },
            "asset_purchase_or_sale": {
                "asset purchase",
                "asset sale",
                "sold assets",
                "purchased assets",
                "sold btc",
                "btc",
            },
            "deal_termination": {
                "terminated the agreement",
                "termination agreement",
                "non-renewal",
            },
            "partnership_or_collaboration": {
                "partnership",
                "collaboration",
                "strategic alliance",
            },
            "restructuring_plan": {
                "restructuring",
                "cost reduction plan",
                "strategic realignment",
                "reorganization plan",
            },
        }.get(event_type, set())

    def _is_standard_item_title(self, sentence_lower: str) -> bool:
        return any(
            title in sentence_lower
            for title in (
                "departure of directors or certain officers; election of directors; appointment of certain officers",
                "departure of certain officers; election of directors; appointment of certain officers",
                "financial statements and exhibits",
                "results of operations and financial condition",
            )
        )

    def _term_matches(self, sentence_lower: str, term: str) -> bool:
        escaped = re.escape(term.lower())
        return re.search(rf"(?<![a-z0-9]){escaped}(?![a-z0-9])", sentence_lower) is not None

    def _is_noise_sentence(self, sentence: str) -> bool:
        lower = sentence.lower()
        if len(lower.split()) < 5:
            return True
        return any(
            phrase in lower
            for phrase in (
                "does not purport to be complete",
                "qualified in its entirety",
                "incorporated by reference",
                "not be deemed filed",
                "filed as an exhibit",
                "attached hereto as exhibit",
                "cover page of this current report",
            )
        )

    def _has_negative_context(self, event_type: str, sentence_lower: str) -> bool:
        common_negative_phrases = (
            "no material arrangement",
            "no arrangements or understandings",
            "no arrangements or material understandings",
            "does not constitute an offer",
            "shall not be deemed filed",
        )
        if any(phrase in sentence_lower for phrase in common_negative_phrases):
            return True
        if event_type == "public_offering" and "not involving any public offering" in sentence_lower:
            return True
        if event_type == "warrant_or_conversion" and "not involving" in sentence_lower:
            return True
        if event_type == "guidance_issuance_or_update" and "previously communicated outlook" in sentence_lower:
            return True
        if event_type == "debt_retirement" and self._has_any(sentence_lower, ("public shares", "trust account", "business combination")):
            return True
        return False

    def _is_officer_role_context(self, sentence_lower: str) -> bool:
        return any(
            term in sentence_lower
            for term in ("chief executive officer", "chief financial officer", "chief medical officer", "chief ", "officer", "vice president", "vp ")
        )

    def _is_equity_security_context(self, sentence_lower: str) -> bool:
        return any(
            term in sentence_lower
            for term in ("common stock", "preferred stock", "preferred shares", "warrants", "units", "shares")
        )

    def _is_debt_note_context(self, sentence_lower: str) -> bool:
        return "note" in sentence_lower or "promissory note" in sentence_lower

    def _is_reference_only_context(self, sentence_lower: str) -> bool:
        return any(
            term in sentence_lower
            for term in ("press release", "balance sheet", "exhibit", "included as exhibit")
        )

    def _is_capital_structure_reference(self, sentence_lower: str) -> bool:
        return any(
            phrase in sentence_lower
            for phrase in (
                "pre-funded warrant",
                "private placement warrant",
                "securities convertible into or exercisable or exchangeable",
                "offering of any shares",
            )
        )

    def _has_repayment_only_context(self, sentence_lower: str) -> bool:
        return "repay" in sentence_lower or "repayment" in sentence_lower

    def _has_any(self, sentence_lower: str, terms: tuple[str, ...]) -> bool:
        return any(term in sentence_lower for term in terms)

    def _has_auditor_context(self, sentence_lower: str) -> bool:
        return self._has_any(sentence_lower, ("auditor", "independent registered public accounting firm", "accounting firm"))

    def _has_board_member_context(self, sentence_lower: str) -> bool:
        return self._has_any(sentence_lower, ("director", "board member", "member of the board", "serve on the board"))

    def _specific_officer_event_passes(self, event_type: str, sentence_lower: str, role_terms: tuple[str, str]) -> bool:
        short_role, long_role = role_terms
        role_pattern = rf"(?:\b{re.escape(short_role)}\b|{re.escape(long_role)})"
        if event_type.endswith("_appointment"):
            return (
                re.search(rf"(?:appointed|appointment|named|selected|hired).{{0,120}}{role_pattern}", sentence_lower) is not None
                or re.search(rf"{role_pattern}.{{0,120}}(?:appointed|appointment|named|selected|hired)", sentence_lower) is not None
            )
        if event_type.endswith("_departure"):
            return (
                re.search(rf"(?:departure|resigned|resignation|retired|terminated).{{0,120}}{role_pattern}", sentence_lower) is not None
                or re.search(rf"{role_pattern}.{{0,120}}(?:departure|resigned|resignation|retired|terminated)", sentence_lower) is not None
            )
        return re.search(role_pattern, sentence_lower) is not None
