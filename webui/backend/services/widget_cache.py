import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any

from adapters.github_adapter import GithubAdapter
from adapters.news_adapter import NewsAdapter
from adapters.quote_adapter import QuoteAdapter
from adapters.weather_adapter import WeatherAdapter
from exceptions import GithubFetchError, NewsFetchError, QuoteFetchError, WeatherFetchError

logger = logging.getLogger(__name__)


@dataclass
class _CacheEntry:
    data: Any
    fetched_at: float
    ttl_seconds: int

    def is_stale(self) -> bool:
        return time.monotonic() - self.fetched_at > self.ttl_seconds


class WidgetCache:
    """
    TTL-based async cache for all widget data.
    Each widget has its own TTL; stale data triggers a background refresh.
    """

    _TTL = {
        "weather": 600,   # 10 min
        "quote": 3600,    # 1 hour
        "news": 1800,     # 30 min
        "github": 3600,   # 1 hour
    }

    def __init__(self) -> None:
        self._cache: dict[str, _CacheEntry] = {}
        self._weather = WeatherAdapter()
        self._quote = QuoteAdapter()
        self._news = NewsAdapter()
        self._github = GithubAdapter()

    async def get_weather(self) -> Any:
        return await self._get("weather", self._weather.fetch)

    async def get_quote(self) -> Any:
        return await self._get("quote", self._quote.fetch)

    async def get_news(self) -> Any:
        return await self._get("news", self._news.fetch)

    async def get_github(self) -> Any:
        return await self._get("github", self._github.fetch)

    async def start_refresh_loop(self) -> None:
        """Periodically refreshes all caches in the background."""
        while True:
            await asyncio.sleep(60)
            for key in self._TTL:
                entry = self._cache.get(key)
                if entry and entry.is_stale():
                    logger.info("Background refresh: %s", key)
                    await self._refresh(key)

    async def _get(self, key: str, fetcher) -> Any:
        entry = self._cache.get(key)
        if entry and not entry.is_stale():
            return entry.data
        return await self._refresh(key, fetcher)

    async def _refresh(self, key: str, fetcher=None) -> Any:
        fetchers = {
            "weather": self._weather.fetch,
            "quote": self._quote.fetch,
            "news": self._news.fetch,
            "github": self._github.fetch,
        }
        fn = fetcher or fetchers[key]
        try:
            data = await fn()
            self._cache[key] = _CacheEntry(data=data, fetched_at=time.monotonic(), ttl_seconds=self._TTL[key])
            return data
        except (WeatherFetchError, QuoteFetchError, NewsFetchError, GithubFetchError) as exc:
            logger.warning("Refresh failed for %s: %s", key, exc)
            if key in self._cache:
                return self._cache[key].data
            raise
