"""Test Dhan Fetchers."""

import pytest
from openbb_core.app.service.user_service import UserService
from openbb_dhan.models.equity_search import DhanEquitySearchFetcher

test_credentials = UserService().default_user_settings.credentials.model_dump(mode="json")


@pytest.fixture(scope="module")
def vcr_config():
    """Return VCR Config."""
    return {
        "filter_headers": [("User-Agent", None)],
        "filter_query_parameters": [None],
    }


@pytest.mark.record_curl
def test_dhan_equity_search_fetcher(credentials=test_credentials):
    """Test Dhan Equity Search Fetcher."""
    params = {"query": "USDINR", "is_symbol": False}

    fetcher = DhanEquitySearchFetcher()
    result = fetcher.test(params, credentials)
    assert result is None
