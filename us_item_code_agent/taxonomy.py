from __future__ import annotations

import json
from pathlib import Path

from .models import EventType


DEFAULT_TAXONOMY_PATH = Path(__file__).with_name("taxonomy.default.json")


def load_taxonomy(path: Path | None = None) -> tuple[EventType, ...]:
    source = path or DEFAULT_TAXONOMY_PATH
    payload = json.loads(source.read_text(encoding="utf-8"))
    events = payload["events"] if isinstance(payload, dict) else payload
    return tuple(
        EventType(
            event_type=item["event_type"],
            category=item["category"],
            item_codes=tuple(item["item_codes"] or _infer_item_codes(item)),
            definition=item["definition"],
            positive_terms=tuple(item["positive_terms"]),
            required_terms=tuple(item["required_terms"]),
            primary_category=item.get("primary_category"),
            secondary_category=item.get("secondary_category"),
            taxonomy=item.get("taxonomy"),
        )
        for item in events
    )


def _infer_item_codes(item: dict) -> tuple[str, ...]:
    primary = item.get("primary_category", "")
    secondary = item.get("secondary_category", "")
    tertiary = item.get("tertiary_category") or item.get("event_type", "")

    if secondary == "executive_leadership":
        return ("1.01", "2.01", "5.02")
    if secondary == "board_of_directors":
        return ("5.02",)
    if secondary == "corporate_control":
        return ("5.01",)
    if secondary == "governance_documents":
        return ("5.03", "5.05", "5.06", "5.07", "8.01")
    if secondary == "guidance_and_outlook":
        return ("2.02", "7.01", "8.01")
    if primary == "financial_results":
        return ("2.02", "2.05", "2.06", "4.02")
    if tertiary == "asset_purchase_or_sale":
        return ("2.01", "8.01")
    if primary == "strategic_transactions":
        return ("1.01", "1.02", "2.01")
    if tertiary == "stock_split":
        return ("3.03", "5.03", "5.07", "8.01")
    if tertiary == "equity_compensation_grant":
        return ("3.02", "5.02", "5.07", "8.01")
    if secondary == "shareholder_returns":
        return ("7.01", "8.01")
    if secondary == "debt_activity":
        return ("1.01", "2.03", "2.04", "8.01")
    if primary == "capital_and_financing":
        return ("1.01", "2.03", "2.04", "3.02", "3.03", "8.01")
    if primary == "operations_and_strategy":
        return ("1.01", "1.02", "2.05", "8.01")
    if primary == "risk_events":
        return ("1.03", "1.04", "1.05", "8.01")
    if secondary == "auditor_matters":
        return ("4.01",)
    if secondary == "exchange_listing":
        return ("3.01",)
    if secondary == "asset_backed_securities":
        return ("6.01", "6.02", "6.03", "6.04", "6.05")
    if secondary == "shareholder_meetings":
        return ("5.07",)
    if tertiary == "director_nomination":
        return ("5.08",)
    if primary == "shareholder_activity":
        return ("7.01", "8.01")
    return ()
