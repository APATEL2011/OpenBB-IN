"""Zerodha provider module."""

from openbb_core.provider.abstract.provider import Provider

from openbb_zerodha.models.equity_search import ZerodhaEquitySearchFetcher

zerodha_provider = Provider(
    name="zerodha",
    website="https://zerodha.com",
    description="""Zerodha is an Indian financial services company offering retail
and institutional broking, currencies and commodities trading, mutual funds, and bonds.""",
    credentials=[],
    fetcher_dict={
        "EquitySearch": ZerodhaEquitySearchFetcher,
    },
    repr_name="Zerodha",
)
