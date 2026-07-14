from __future__ import annotations

import argparse
import json
import os
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from us_item_code_agent import Form8KTextFactorAgent
from us_item_code_agent.sec_client import DEFAULT_SEC_USER_AGENT, SecClient


MASSIVE_DISCLOSURES_URL = "https://api.massive.com/stocks/filings/8-K/vX/disclosures"


def load_dotenv(path: Path = Path(".env")) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def get_json(url: str) -> dict:
    request = Request(url, headers={"Accept": "application/json"})
    with urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def fetch_massive_disclosures(api_key: str, limit: int) -> list[dict]:
    query = urlencode(
        {
            "limit": limit,
            "sort": "filing_date.desc",
            "apiKey": api_key,
        }
    )
    payload = get_json(f"{MASSIVE_DISCLOSURES_URL}?{query}")
    if payload.get("status") != "OK":
        raise RuntimeError(f"Massive API returned status {payload.get('status')}: {payload}")
    return payload.get("results", [])


def choose_cases(disclosures: list[dict], sample_size: int) -> list[dict]:
    grouped: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for row in disclosures:
        tickers = row.get("tickers") or []
        if not tickers:
            continue
        grouped[(tickers[0], row["accession_number"])].append(row)

    cases = []
    seen_tickers = set()
    for (ticker, accession), rows in grouped.items():
        if ticker in seen_tickers:
            continue
        seen_tickers.add(ticker)
        cases.append(
            {
                "ticker": ticker,
                "cik": rows[0]["cik"],
                "accession_number": accession,
                "filing_date": rows[0]["filing_date"],
                "filing_url": rows[0]["filing_url"],
                "massive_disclosures": rows,
            }
        )
        if len(cases) >= sample_size:
            break
    return cases


def run_agent_for_case(agent: Form8KTextFactorAgent, sec: SecClient, case: dict, download_dir: Path) -> dict:
    filing = sec.filing_by_accession(
        ticker=case["ticker"],
        cik=case["cik"],
        accession_number=case["accession_number"],
    )
    source_path = sec.download_filing(filing, download_dir)
    factors = agent.run_file(source_path)
    summary = agent.summarize(source_path, factors)
    return {
        "source_file": str(source_path),
        "sec_filing_url": filing.filing_url,
        "factors": summary["factors"],
    }


def compare_case(case: dict, agent_result: dict) -> dict:
    massive_tags = {row["tertiary_category"] for row in case["massive_disclosures"]}
    agent_tags = {row["tertiary_category"] for row in agent_result["factors"]}
    return {
        "ticker": case["ticker"],
        "cik": case["cik"],
        "accession_number": case["accession_number"],
        "filing_date": case["filing_date"],
        "massive_filing_url": case["filing_url"],
        "agent_sec_filing_url": agent_result["sec_filing_url"],
        "massive_tags": sorted(massive_tags),
        "agent_tags": sorted(agent_tags),
        "matched_tags": sorted(massive_tags & agent_tags),
        "missing_from_agent": sorted(massive_tags - agent_tags),
        "extra_from_agent": sorted(agent_tags - massive_tags),
        "massive_disclosures": case["massive_disclosures"],
        "agent_factors": agent_result["factors"],
    }


def write_markdown_report(report: dict, path: Path) -> None:
    lines = [
        "# Massive vs Local Agent Comparison",
        "",
        f"- Cases: {report['case_count']}",
        f"- Exact matches: {report['exact_match_count']}",
        f"- Any-tag matches: {report['any_match_count']}",
        "",
        "## Cases",
        "",
    ]
    for case in report["cases"]:
        lines.extend(
            [
                f"### {case['ticker']} - {case['accession_number']}",
                "",
                f"- Filing date: {case['filing_date']}",
                f"- Massive tags: `{', '.join(case['massive_tags']) or 'none'}`",
                f"- Agent tags: `{', '.join(case['agent_tags']) or 'none'}`",
                f"- Matched: `{', '.join(case['matched_tags']) or 'none'}`",
                f"- Missing from agent: `{', '.join(case['missing_from_agent']) or 'none'}`",
                f"- Extra from agent: `{', '.join(case['extra_from_agent']) or 'none'}`",
                "",
            ]
        )
    lines.extend(
        [
            "## Likely Agent Gaps",
            "",
            "This script is diagnostic. Review repeated `missing_from_agent` tags to decide which rule prompts, role filters, or model-backed extractor should be added next.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compare Massive 8-K disclosures with the local Form 8-K text-factor agent.")
    parser.add_argument("--sample-size", type=int, default=10)
    parser.add_argument("--massive-limit", type=int, default=100)
    parser.add_argument("--download-dir", type=Path, default=Path("tests/fixtures/sec"))
    parser.add_argument("--json-output", type=Path, default=Path("tests/reports/massive_agent_comparison.json"))
    parser.add_argument("--md-output", type=Path, default=Path("tests/reports/massive_agent_comparison.md"))
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    load_dotenv()
    api_key = os.environ.get("MASSIVE_API_KEY")
    if not api_key:
        raise SystemExit("Set MASSIVE_API_KEY in the environment.")

    sec_user_agent = os.environ.get("SEC_USER_AGENT", DEFAULT_SEC_USER_AGENT)
    disclosures = fetch_massive_disclosures(api_key, args.massive_limit)
    cases = choose_cases(disclosures, args.sample_size)

    agent = Form8KTextFactorAgent()
    sec = SecClient(user_agent=sec_user_agent)
    compared = []
    failures = []
    for case in cases:
        try:
            agent_result = run_agent_for_case(agent, sec, case, args.download_dir)
            compared.append(compare_case(case, agent_result))
        except Exception as exc:
            failures.append(
                {
                    "ticker": case["ticker"],
                    "cik": case["cik"],
                    "accession_number": case["accession_number"],
                    "error": str(exc),
                }
            )

    report = {
        "case_count": len(compared),
        "failure_count": len(failures),
        "exact_match_count": sum(1 for case in compared if not case["missing_from_agent"] and not case["extra_from_agent"]),
        "any_match_count": sum(1 for case in compared if case["matched_tags"]),
        "cases": compared,
        "failures": failures,
    }

    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_markdown_report(report, args.md_output)
    print(json.dumps({k: report[k] for k in ("case_count", "failure_count", "exact_match_count", "any_match_count")}, indent=2))


if __name__ == "__main__":
    main()
