

# Form 8-K Text Factor Agent

Reusable agent for extracting grounded, fine-grained text factors from SEC Form 8-K filings.

The agent fetches Form 8-K filings from SEC EDGAR by ticker, classifies disclosure text into the formal 119-label Massive-style taxonomy, returns source quotes, and assigns grounded quality scores.

## What It Does

- Resolves a ticker such as `AAPL` to the SEC CIK.
- Downloads the latest Form 8-K, or all Form 8-K filings in a date range.
- Splits the filing by Form 8-K item section.
- Extracts fine-grained event factors using the bundled 119-label taxonomy.
- Grounds each factor to a source quote from the filing.
- Scores each extracted factor from 1 to 5.
- Writes JSON output under `output/`.

The implementation is based on the method summarized in `text-factor.md` and `2607.08346v1.pdf`: constrained labels, quote grounding, and independent quote-level grading.

For the official Form 8-K item-code list and the full 119-label taxonomy, see `docs/8k-item-codes-and-taxonomy-draft.md`.

## Quick Start

Run from this directory:

```bash
cd /Users/lu/development/fintools_all/workflows/8k-item-code
python3 -m us_item_code_agent --ticker AAPL
```

This fetches Apple's latest Form 8-K from SEC EDGAR and writes:

```text
output/AAPL_latest_8k_text_factors.json
```

The downloaded SEC filing is cached under:

```text
.runtime/sec/
```

## Common Commands

Fetch the latest Form 8-K for a ticker:

```bash
python3 -m us_item_code_agent --ticker AAPL
```

Process every matching Form 8-K in a filing-date window:

```bash
python3 -m us_item_code_agent \
  --ticker AAPL \
  --start-date 2026-01-01 \
  --end-date 2026-06-30
```

Limit date-window processing to the first 10 filings:

```bash
python3 -m us_item_code_agent \
  --ticker AAPL \
  --start-date 2026-01-01 \
  --end-date 2026-06-30 \
  --limit 10
```

## CLI Parameters

Required:

- `--ticker`: ticker symbol to resolve through SEC's company ticker mapping, for example `AAPL`.

Optional:

- `--start-date`: minimum SEC filing date, in `YYYY-MM-DD` format.
- `--end-date`: maximum SEC filing date, in `YYYY-MM-DD` format.
- `--limit`: maximum number of Form 8-K filings to process when a date range is provided. Default: `100`.

The public CLI intentionally does not require CIK or accession number. Users typically know the ticker and may optionally provide a date range. Internally, the agent resolves the ticker to CIK and uses SEC filing metadata to select filings.

## Output

The top-level output contains the query, method metadata, and one result block per filing:

```json
{
  "query": {
    "ticker": "AAPL",
    "start_date": null,
    "end_date": null,
    "filing_count": 1,
    "factor_count": 2
  },
  "method": {
    "taxonomy_size": 119,
    "grounding_threshold": 0.4,
    "min_quality_score": 1
  },
  "filings": []
}
```

Each extracted factor uses the formal three-level taxonomy:

```json
{
  "primary_category": "leadership_and_governance",
  "secondary_category": "board_of_directors",
  "tertiary_category": "director_departure",
  "item_code": "5.02",
  "quote": "On June 12, 2024, ... resigned from the Board of Directors ...",
  "grounding_score": 1.0,
  "quality_score": 4,
  "factor_value": 0.8
}
```

Field notes:

- `primary_category`, `secondary_category`, and `tertiary_category` come from the 119-label taxonomy.
- `item_code` is the official SEC Form 8-K item section where the quote was found.
- `quote` is the source text supporting the factor.
- `grounding_score` measures quote overlap with the original filing.
- `quality_score` is the independent rule-based grader score from 1 to 5.
- `factor_value` is `quality_score / 5`.

## Repository Layout

```text
us_item_code_agent/
  agent.py                 Core agent orchestration
  cli.py                   Command-line interface
  engines.py               Extractor and grader engines
  filing.py                Filing cleanup and section parsing
  sec_client.py            SEC EDGAR client
  taxonomy.default.json    Bundled 119-label taxonomy
  taxonomy.py              Taxonomy loader and item-code mapping

tests/
  test_agent.py            Regression tests
  fixtures/                Test-only SEC fixtures and expected sample output

docs/
  8k-item-codes-and-taxonomy-draft.md  Item-code reference and full taxonomy

output/
  Main CLI JSON outputs

.runtime/
  sec/                     Main CLI SEC filing cache
```

## Notes

- `output/` and `.runtime/` are generated artifacts and are ignored by git.
- Test-only filings and expected sample outputs live under `tests/fixtures/`.
- The bundled extractor is intentionally method-oriented. Rule changes should generalize across filing styles and event families, not fit individual companies or filings.


# FinMeta

[FinMeta](https://fin-meta.net/) is a platform for quantitative agents and workflows.

### Simulation Trading

FinMeta provides A-share and crypto simulation trading accounts designed for agents. Each agent can use an independent simulated account, making PnL easy to compare across strategy iterations.

### Workflow Marketplace

You will be able to publish quantitative workflows for paid usage by other users, turning reusable strategy capabilities into marketplace products.

### WeChat Group

Scan the QR code to join the FinMeta WeChat group:

![FinMeta WeChat](docs/finmeta-wechat-qr.png)

---
