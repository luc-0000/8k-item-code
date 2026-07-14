from __future__ import annotations

import argparse
import os
import json
from pathlib import Path

from .agent import Form8KTextFactorAgent
from .models import ExtractionConfig
from .sec_client import DEFAULT_SEC_USER_AGENT, SecClient
from .taxonomy import load_taxonomy


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Extract grounded fine-grained text factors from a Form 8-K filing.")
    parser.add_argument("--ticker", required=True, help="Ticker to fetch the latest 8-K from SEC EDGAR, for example AAPL.")
    parser.add_argument("--taxonomy", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--grounding-threshold", type=float, default=0.40, help=argparse.SUPPRESS)
    parser.add_argument("--min-quality-score", type=int, default=1, help=argparse.SUPPRESS)
    parser.add_argument("--start-date", help="Minimum SEC filing date, YYYY-MM-DD.")
    parser.add_argument("--end-date", help="Maximum SEC filing date, YYYY-MM-DD.")
    parser.add_argument("--limit", type=int, default=100, help="Maximum number of 8-K filings to process when dates are provided.")
    parser.add_argument("--download-dir", type=Path, default=Path(".runtime/sec"), help=argparse.SUPPRESS)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = ExtractionConfig(
        grounding_threshold=args.grounding_threshold,
        min_quality_score=args.min_quality_score,
    )
    agent = Form8KTextFactorAgent(taxonomy=load_taxonomy(args.taxonomy), config=config)
    client = SecClient(user_agent=os.environ.get("SEC_USER_AGENT", DEFAULT_SEC_USER_AGENT))
    date_filtered = bool(args.start_date or args.end_date)
    filings = client.recent_8k_filings(
        ticker=args.ticker,
        start_date=args.start_date,
        end_date=args.end_date,
        limit=args.limit if date_filtered else 1,
    )
    if not filings:
        raise SystemExit("No matching SEC 8-K filing found.")

    filing_results = []
    all_factors = []
    for filing in filings:
        source_path = client.download_filing(filing, args.download_dir)
        factors = agent.run_file(source_path)
        summary = agent.summarize(source_path, factors)
        metadata = {
            "cik": filing.cik,
            "ticker": filing.ticker,
            "accession_number": filing.accession_number,
            "filing_date": filing.filing_date,
            "report_date": filing.report_date,
            "filing_url": filing.filing_url,
        }
        filing_result = {
            "source_file": str(source_path),
            "sec_filing": metadata,
            "factors": summary["factors"],
        }
        filing_results.append(filing_result)
        all_factors.extend(summary["factors"])

    result = {
        "query": {
            "ticker": args.ticker.upper(),
            "start_date": args.start_date,
            "end_date": args.end_date,
            "filing_count": len(filing_results),
            "factor_count": len(all_factors),
        },
        "method": agent.summarize(Path(""), [])["method"],
        "filings": filing_results,
    }
    suffix = "latest" if not date_filtered else f"{args.start_date or 'begin'}_to_{args.end_date or 'latest'}"
    output_path = Path("output") / f"{args.ticker.upper()}_{suffix}_8k_text_factors.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
