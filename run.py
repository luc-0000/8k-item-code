"""8-K Text Factor API Agent — business logic only.

FC plumbing (event parsing, JSON response) is handled by handler.py
injected by api_deploy CI. This file just defines run(payload) -> dict.
"""

from __future__ import annotations

import os
import traceback
from pathlib import Path

from us_item_code_agent.agent import Form8KTextFactorAgent
from us_item_code_agent.models import ExtractionConfig
from us_item_code_agent.sec_client import DEFAULT_SEC_USER_AGENT, SecClient
from us_item_code_agent.taxonomy import load_taxonomy


def run(payload: dict) -> dict:
    ticker = payload.get('ticker', '').strip().upper()
    if not ticker:
        return {'error': 'Missing required field: ticker'}

    try:
        config = ExtractionConfig()
        agent = Form8KTextFactorAgent(taxonomy=load_taxonomy(), config=config)
        client = SecClient(user_agent=os.environ.get('SEC_USER_AGENT', DEFAULT_SEC_USER_AGENT))
        filing = client.recent_8k_filings(ticker=ticker, limit=1)
        if not filing:
            return {'error': f'No 8-K filing found for {ticker}'}

        filing = filing[0]
        source_path = client.download_filing(filing, Path('/tmp/sec'))
        factors = agent.run_file(source_path)
        summary = agent.summarize(source_path, factors)

        return {
            'ticker': ticker,
            'filing': filing.to_dict() if hasattr(filing, 'to_dict') else str(filing),
            'factors': [f.to_dict() if hasattr(f, 'to_dict') else str(f) for f in factors],
            'summary': summary,
        }
    except Exception:
        return {'error': traceback.format_exc()}
