from __future__ import annotations

import json
import os
import sys
import traceback
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from us_item_code_agent.agent import Form8KTextFactorAgent
from us_item_code_agent.models import ExtractionConfig
from us_item_code_agent.sec_client import DEFAULT_SEC_USER_AGENT, SecClient
from us_item_code_agent.taxonomy import load_taxonomy


def handler(event, context):
    """FC managed runtime HTTP trigger handler.

    event is FC HTTP trigger v1 format: JSON-encoded string or bytes
    containing {version, rawPath, headers, queryParameters, body}.
    The actual request payload is nested inside the 'body' field.
    """
    try:
        if isinstance(event, bytes):
            event = event.decode('utf-8')
        if isinstance(event, str):
            event = json.loads(event)
        body = json.loads(event.get('body', '{}'))
    except (json.JSONDecodeError, TypeError, AttributeError) as e:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': f'Invalid request body: {e}'}),
        }

    ticker = body.get('ticker', '').strip().upper()
    if not ticker:
        return {
            'statusCode': 400,
            'body': json.dumps({'error': 'Missing required field: ticker'}),
        }

    try:
        config = ExtractionConfig()
        agent = Form8KTextFactorAgent(taxonomy=load_taxonomy(), config=config)
        client = SecClient(user_agent=os.environ.get('SEC_USER_AGENT', DEFAULT_SEC_USER_AGENT))
        filing = client.recent_8k_filings(ticker=ticker, limit=1)
        if not filing:
            return {
                'statusCode': 404,
                'body': json.dumps({'error': f'No 8-K filing found for {ticker}'}),
            }

        filing = filing[0]
        source_path = client.download_filing(filing, Path('/tmp/sec'))
        factors = agent.run_file(source_path)
        summary = agent.summarize(source_path, factors)

        return {
            'statusCode': 200,
            'body': json.dumps({
                'ticker': ticker,
                'filing': filing.to_dict() if hasattr(filing, 'to_dict') else str(filing),
                'factors': [f.to_dict() if hasattr(f, 'to_dict') else str(f) for f in factors],
                'summary': summary,
            }),
        }
    except Exception:
        return {
            'statusCode': 500,
            'body': json.dumps({'error': traceback.format_exc()}),
        }


def main():
    from us_item_code_agent.cli import main as cli_main
    cli_main()

if __name__ == '__main__':
    main()
