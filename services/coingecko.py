"""CoinGecko API Client"""

import asyncio
from typing import Dict, List, Optional

import httpx


class CoinGeckoService:
    """Async client for CoinGecko API."""

    BASE_URL = "https://api.coingecko.com/api/v3"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self.headers = {}
        if api_key:
            self.headers["x-cg-demo-api-key"] = api_key

    async def _get(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """Make async GET request."""
        async with httpx.AsyncClient() as client:
            url = f"{self.BASE_URL}/{endpoint}"
            response = await client.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            return response.json()

    async def get_price(self, coin_id: str) -> Optional[dict]:
        """Get current price and market data for a coin."""
        try:
            data = await self._get(
                "simple/price",
                params={
                    "ids": coin_id,
                    "vs_currencies": "usd",
                    "include_24hr_change": "true",
                    "include_market_cap": "true",
                    "include_24hr_vol": "true",
                },
            )
            return data.get(coin_id)
        except Exception:
            return None

    async def get_top_coins(self, limit: int = 10) -> List[dict]:
        """Get top coins by market cap."""
        try:
            return await self._get(
                "coins/markets",
                params={
                    "vs_currency": "usd",
                    "order": "market_cap_desc",
                    "per_page": limit,
                    "page": 1,
                },
            )
        except Exception:
            return []

    async def search_coin(self, query: str) -> List[dict]:
        """Search for a coin by name or symbol."""
        try:
            data = await self._get("search", params={"query": query})
            return data.get("coins", [])[:5]
        except Exception:
            return []

    async def get_trending(self) -> List[dict]:
        """Get trending coins."""
        try:
            data = await self._get("search/trending")
            return data.get("coins", [])
        except Exception:
            return []
