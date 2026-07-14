# FinMeta

[FinMeta](https://fin-meta.net/) 是一个专为量化 Agent / Workflow 打造的平台。

### 模拟交易

提供 A 股和加密货币的模拟盘，专为 Agent 设计。每个 Agent 绑定一个独立模拟账户，盈亏清晰可对比，方便策略迭代和横向评估。

### Workflow 市场

上传你自己的量化 Workflow，其他人可以付费调用。把策略打包成可复用的能力，在市场中变现。

### 交流群

扫码加微信进群：

![FinMeta WeChat](docs/finmeta-wechat-qr.png)

---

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
cd /Users/lu/development/fintools_all/workflows/us-item-code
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

## Configuration

SEC automated access requires a User-Agent. The agent has a default value for local use, but production usage should set `SEC_USER_AGENT`.

Create or edit `.env` for local diagnostics, or export it in the shell:

```bash
export SEC_USER_AGENT="your-app-name/0.1 your-email@example.com"
```

The Massive API key is only needed for the comparison script, not for the normal SEC-based agent run:

```bash
export MASSIVE_API_KEY="..."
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

Use a stricter minimum quality score:

```bash
python3 -m us_item_code_agent --ticker AAPL --min-quality-score 4
```

Use a custom taxonomy file with the same shape as the bundled taxonomy:

```bash
python3 -m us_item_code_agent --ticker AAPL --taxonomy path/to/taxonomy.json
```

## CLI Parameters

Required:

- `--ticker`: ticker symbol to resolve through SEC's company ticker mapping, for example `AAPL`.

Optional:

- `--start-date`: minimum SEC filing date, in `YYYY-MM-DD` format.
- `--end-date`: maximum SEC filing date, in `YYYY-MM-DD` format.
- `--limit`: maximum number of Form 8-K filings to process when a date range is provided. Default: `100`.
- `--taxonomy`: optional taxonomy JSON path. Defaults to `us_item_code_agent/taxonomy.default.json`.
- `--grounding-threshold`: quote grounding threshold. Default: `0.40`.
- `--min-quality-score`: minimum score to keep. Default: `1`.
- `--download-dir`: directory for downloaded SEC filings. Default: `.runtime/sec`.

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

## Validate The Agent

Run the unit tests:

```bash
python3 -m unittest tests/test_agent.py -q
```

Run a Massive-vs-local comparison sample, if `MASSIVE_API_KEY` is configured:

```bash
python3 tests/compare_massive_agent.py \
  --sample-size 30 \
  --massive-limit 300 \
  --json-output tests/reports/massive_agent_comparison_30.json \
  --md-output tests/reports/massive_agent_comparison_30.md
```

The comparison script is diagnostic. It helps identify method-level gaps by comparing Massive disclosure labels with the local agent's labels for the same SEC filings. Do not use it to tune rules to specific tickers or accession numbers.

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
  compare_massive_agent.py Massive comparison diagnostics
  test_agent.py            Regression tests
  fixtures/                Test-only SEC fixtures and expected sample output
  reports/                 Diagnostic comparison reports

docs/
  8k-item-codes-and-taxonomy-draft.md  Item-code reference and full taxonomy

output/
  Main CLI JSON outputs

.runtime/
  sec/                     Main CLI SEC filing cache
```

## Notes

- Normal agent operation only uses SEC EDGAR and does not require Massive.
- SEC EDGAR is free to access, but automated requests should include a meaningful User-Agent.
- `output/`, `.runtime/`, and `tests/reports/` are generated artifacts and are ignored by git.
- Test-only filings and expected sample outputs live under `tests/fixtures/`.
- The bundled extractor is intentionally method-oriented. Rule changes should generalize across filing styles and event families, not fit individual companies or filings.




