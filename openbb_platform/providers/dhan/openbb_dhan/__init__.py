"""Dhan provider module."""

from openbb_core.provider.abstract.provider import Provider

from openbb_dhan.models.equity_search import DhanEquitySearchFetcher

dhan_provider = Provider(
    name="dhan",
    website="https://dhan.co",
    description="""Dhan is a technology-led platform built for Super Traders and Long-Term Investors in India.""",
    credentials=[],
    fetcher_dict={
        "EquitySearch": DhanEquitySearchFetcher,
    },
    repr_name="Dhan",
)
