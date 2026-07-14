from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from urllib.request import Request, urlopen


DEFAULT_SEC_USER_AGENT = "us-item-code-agent/0.1 contact@example.com"
COMPANY_TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
SUBMISSIONS_URL = "https://data.sec.gov/submissions/CIK{cik}.json"
ARCHIVES_URL = "https://www.sec.gov/Archives/edgar/data/{cik_no_zero}/{accession_no_dashes}/{primary_document}"


@dataclass(frozen=True)
class SecFiling:
    cik: str
    ticker: str | None
    accession_number: str
    filing_date: str
    report_date: str | None
    primary_document: str
    filing_url: str


class SecClient:
    def __init__(self, user_agent: str = DEFAULT_SEC_USER_AGENT) -> None:
        self.user_agent = user_agent

    def cik_for_ticker(self, ticker: str) -> str:
        payload = self._get_json(COMPANY_TICKERS_URL)
        target = ticker.upper()
        for company in payload.values():
            if company.get("ticker", "").upper() == target:
                return str(company["cik_str"]).zfill(10)
        raise ValueError(f"No SEC CIK found for ticker {ticker!r}")

    def recent_8k_filings(
        self,
        *,
        ticker: str | None = None,
        cik: str | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        limit: int = 1,
    ) -> list[SecFiling]:
        if not cik:
            if not ticker:
                raise ValueError("Either ticker or cik is required.")
            cik = self.cik_for_ticker(ticker)
        cik = str(cik).zfill(10)
        payload = self._get_json(SUBMISSIONS_URL.format(cik=cik))
        recent = payload["filings"]["recent"]
        filings: list[SecFiling] = []

        for idx, form in enumerate(recent["form"]):
            if form != "8-K":
                continue
            filing_date = recent["filingDate"][idx]
            if start_date and filing_date < start_date:
                continue
            if end_date and filing_date > end_date:
                continue
            accession = recent["accessionNumber"][idx]
            primary_document = recent["primaryDocument"][idx]
            cik_no_zero = str(int(cik))
            filing_url = ARCHIVES_URL.format(
                cik_no_zero=cik_no_zero,
                accession_no_dashes=accession.replace("-", ""),
                primary_document=primary_document,
            )
            filings.append(
                SecFiling(
                    cik=cik,
                    ticker=ticker.upper() if ticker else None,
                    accession_number=accession,
                    filing_date=filing_date,
                    report_date=recent.get("reportDate", [None])[idx],
                    primary_document=primary_document,
                    filing_url=filing_url,
                )
            )
            if len(filings) >= limit:
                break
        return filings

    def filing_by_accession(
        self,
        *,
        accession_number: str,
        ticker: str | None = None,
        cik: str | None = None,
    ) -> SecFiling:
        if not cik:
            if not ticker:
                raise ValueError("Either ticker or cik is required with accession_number.")
            cik = self.cik_for_ticker(ticker)
        cik = str(cik).zfill(10)
        target_accession = accession_number.strip()
        payload = self._get_json(SUBMISSIONS_URL.format(cik=cik))
        recent = payload["filings"]["recent"]

        for idx, accession in enumerate(recent["accessionNumber"]):
            if accession != target_accession:
                continue
            if recent["form"][idx] != "8-K":
                raise ValueError(f"Accession {target_accession} is {recent['form'][idx]}, not 8-K.")
            primary_document = recent["primaryDocument"][idx]
            filing_url = ARCHIVES_URL.format(
                cik_no_zero=str(int(cik)),
                accession_no_dashes=accession.replace("-", ""),
                primary_document=primary_document,
            )
            return SecFiling(
                cik=cik,
                ticker=ticker.upper() if ticker else None,
                accession_number=accession,
                filing_date=recent["filingDate"][idx],
                report_date=recent.get("reportDate", [None])[idx],
                primary_document=primary_document,
                filing_url=filing_url,
            )
        raise ValueError(f"Accession {target_accession} was not found in recent submissions for CIK {cik}.")

    def download_filing(self, filing: SecFiling, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        suffix = Path(filing.primary_document).suffix or ".txt"
        ticker_or_cik = filing.ticker.lower() if filing.ticker else filing.cik
        output_path = output_dir / f"{ticker_or_cik}_{filing.filing_date}_{filing.accession_number}{suffix}"
        content = self._get_bytes(filing.filing_url)
        output_path.write_bytes(content)
        return output_path

    def _get_json(self, url: str) -> dict:
        return json.loads(self._get_bytes(url).decode("utf-8"))

    def _get_bytes(self, url: str) -> bytes:
        request = Request(
            url,
            headers={
                "User-Agent": self.user_agent,
                "Accept-Encoding": "identity",
            },
        )
        with urlopen(request, timeout=30) as response:
            return response.read()
