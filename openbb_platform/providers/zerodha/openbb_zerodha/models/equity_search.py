"""Zerodha Equity Search Model."""

# pylint: disable=unused-argument

from typing import Any

from openbb_core.provider.abstract.fetcher import Fetcher
from openbb_core.provider.standard_models.equity_search import (
    EquitySearchData,
    EquitySearchQueryParams,
)
from pydantic import Field


class ZerodhaEquitySearchQueryParams(EquitySearchQueryParams):
    """Zerodha Equity Search Query."""


class ZerodhaEquitySearchData(EquitySearchData):
    """Zerodha Equity Search Data."""

    __alias_dict__ = {
        "symbol": "tradingsymbol",
        "name": "name",
        "instrument_token": "instrument_token",
        "exchange_token": "exchange_token",
        "last_price": "last_price",
        "expiry": "expiry",
        "strike": "strike",
        "tick_size": "tick_size",
        "lot_size": "lot_size",
        "instrument_type": "instrument_type",
        "segment": "segment",
        "exchange": "exchange",
    }

    instrument_token: str | None = Field(default=None, description="Instrument Token")
    exchange_token: str | None = Field(default=None, description="Exchange Token")
    last_price: float | None = Field(default=None, description="Last Price")
    expiry: str | None = Field(default=None, description="Expiry Date")
    strike: float | None = Field(default=None, description="Strike Price")
    tick_size: float | None = Field(default=None, description="Tick Size")
    lot_size: float | None = Field(default=None, description="Lot Size")
    instrument_type: str | None = Field(default=None, description="Instrument Type")
    segment: str | None = Field(default=None, description="Segment")
    exchange: str | None = Field(default=None, description="Exchange")


class ZerodhaEquitySearchFetcher(Fetcher[ZerodhaEquitySearchQueryParams, list[ZerodhaEquitySearchData]]):
    """Zerodha Equity Search Fetcher."""

    @staticmethod
    def transform_query(params: dict[str, Any]) -> ZerodhaEquitySearchQueryParams:
        """Transform the query."""
        return ZerodhaEquitySearchQueryParams(**params)

    @staticmethod
    async def aextract_data(
        query: ZerodhaEquitySearchQueryParams,
        credentials: dict[str, str] | None,
        **kwargs: Any,
    ) -> list[dict]:
        """Return the raw data from Zerodha API."""
        import csv
        import io

        from openbb_core.provider.utils.helpers import amake_request

        url = "https://api.kite.trade/instruments"
        headers = {"X-Kite-Version": "3"}
        response_bytes = await amake_request(url, headers=headers, response_callback=lambda response, _: response.read())

        # Parse CSV
        reader = csv.DictReader(io.StringIO(response_bytes.decode("utf-8")))
        data = list(reader)

        # Apply query filtering
        if query.query:
            query_str = query.query.lower()
            filtered_data = []
            for row in data:
                symbol = str(row.get("tradingsymbol", "")).lower()
                name = str(row.get("name", "")).lower()

                if query.is_symbol:
                    if query_str in symbol:
                        filtered_data.append(row)
                elif query_str in symbol or query_str in name:
                    filtered_data.append(row)
            data = filtered_data

        return data

    @staticmethod
    def transform_data(
        query: ZerodhaEquitySearchQueryParams,
        data: list[dict],
        **kwargs: Any,
    ) -> list[ZerodhaEquitySearchData]:
        """Transform the data."""
        results = []
        for d in data:
            # Handle empty values
            row = {k: (None if v == "" else v) for k, v in d.items()}
            # Convert float strings if possible
            for field in ["last_price", "strike", "tick_size", "lot_size"]:
                if row.get(field) is not None:
                    try:
                        row[field] = float(row[field])
                    except ValueError:
                        row[field] = None

            results.append(ZerodhaEquitySearchData.model_validate(row))
        return results
