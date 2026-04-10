"""Dhan Equity Search Model."""

# pylint: disable=unused-argument

from typing import Any

from openbb_core.provider.abstract.fetcher import Fetcher
from openbb_core.provider.standard_models.equity_search import (
    EquitySearchData,
    EquitySearchQueryParams,
)
from pydantic import Field


class DhanEquitySearchQueryParams(EquitySearchQueryParams):
    """Dhan Equity Search Query."""


class DhanEquitySearchData(EquitySearchData):
    """Dhan Equity Search Data."""

    __alias_dict__ = {
        "symbol": "SM_SYMBOL_NAME",
        "name": "SEM_CUSTOM_SYMBOL",
        "exchange_id": "SEM_EXM_EXCH_ID",
        "segment": "SEM_SEGMENT",
        "security_id": "SEM_SMST_SECURITY_ID",
        "instrument_type": "SEM_EXCH_INSTRUMENT_TYPE",
        "trading_symbol": "SEM_TRADING_SYMBOL",
        "lot_units": "SEM_LOT_UNITS",
        "expiry_date": "SEM_EXPIRY_DATE",
        "strike_price": "SEM_STRIKE_PRICE",
        "option_type": "SEM_OPTION_TYPE",
        "tick_size": "SEM_TICK_SIZE",
        "expiry_flag": "SEM_EXPIRY_FLAG",
        "series": "SEM_SERIES",
    }

    exchange_id: str | None = Field(default=None, description="Exchange ID")
    segment: str | None = Field(default=None, description="Segment")
    security_id: str | None = Field(default=None, description="Security ID")
    instrument_type: str | None = Field(default=None, description="Instrument Type")
    trading_symbol: str | None = Field(default=None, description="Trading Symbol")
    lot_units: float | None = Field(default=None, description="Lot Units")
    expiry_date: str | None = Field(default=None, description="Expiry Date")
    strike_price: float | None = Field(default=None, description="Strike Price")
    option_type: str | None = Field(default=None, description="Option Type")
    tick_size: float | None = Field(default=None, description="Tick Size")
    expiry_flag: str | None = Field(default=None, description="Expiry Flag")
    series: str | None = Field(default=None, description="Series")


class DhanEquitySearchFetcher(Fetcher[DhanEquitySearchQueryParams, list[DhanEquitySearchData]]):
    """Dhan Equity Search Fetcher."""

    @staticmethod
    def transform_query(params: dict[str, Any]) -> DhanEquitySearchQueryParams:
        """Transform the query."""
        return DhanEquitySearchQueryParams(**params)

    @staticmethod
    async def aextract_data(
        query: DhanEquitySearchQueryParams,
        credentials: dict[str, str] | None,
        **kwargs: Any,
    ) -> list[dict]:
        """Return the raw data from Dhan API."""
        import csv
        import io

        from openbb_core.provider.utils.helpers import amake_request

        url = "https://images.dhan.co/api-data/api-scrip-master.csv"
        response_bytes = await amake_request(url, response_callback=lambda response, _: response.read())

        # Parse CSV
        reader = csv.DictReader(io.StringIO(response_bytes.decode("utf-8")))
        data = list(reader)

        # Apply query filtering
        if query.query:
            query_str = query.query.lower()
            filtered_data = []
            for row in data:
                symbol = str(row.get("SM_SYMBOL_NAME", "")).lower()
                custom_symbol = str(row.get("SEM_CUSTOM_SYMBOL", "")).lower()
                trading_symbol = str(row.get("SEM_TRADING_SYMBOL", "")).lower()

                if query.is_symbol:
                    if query_str in symbol or query_str in trading_symbol:
                        filtered_data.append(row)
                elif query_str in symbol or query_str in custom_symbol or query_str in trading_symbol:
                    filtered_data.append(row)
            data = filtered_data

        return data

    @staticmethod
    def transform_data(
        query: DhanEquitySearchQueryParams,
        data: list[dict],
        **kwargs: Any,
    ) -> list[DhanEquitySearchData]:
        """Transform the data."""
        results = []
        for d in data:
            # Handle empty values
            row = {k: (None if v == "" else v) for k, v in d.items()}
            # Convert float strings if possible
            for field in ["SEM_LOT_UNITS", "SEM_STRIKE_PRICE", "SEM_TICK_SIZE"]:
                if row.get(field) is not None:
                    try:
                        row[field] = float(row[field])
                    except ValueError:
                        row[field] = None

            results.append(DhanEquitySearchData.model_validate(row))
        return results
