"""Test Zerodha Fetchers."""

import pytest
from openbb_core.app.service.user_service import UserService
from openbb_zerodha.models.equity_search import ZerodhaEquitySearchFetcher

test_credentials = UserService().default_user_settings.credentials.model_dump(mode="json")


@pytest.fixture(scope="module")
def vcr_config():
    """Return VCR Config."""
    return {
        "filter_headers": [("User-Agent", None)],
        "filter_query_parameters": [None],
    }


@pytest.mark.record_curl
def test_zerodha_equity_search_fetcher(credentials=test_credentials):
    """Test Zerodha Equity Search Fetcher."""
    params = {"query": "BANKEX", "is_symbol": False}

    fetcher = ZerodhaEquitySearchFetcher()
    result = fetcher.test(params, credentials)
    assert result is None
