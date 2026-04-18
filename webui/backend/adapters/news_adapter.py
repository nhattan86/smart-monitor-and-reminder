from dataclasses import dataclass

import httpx

from config import settings
from exceptions import NewsFetchError

_BASE = "https://gnews.io/api/v4/top-headlines"


@dataclass(frozen=True)
class Article:
    title: str
    source: str
    url: str


@dataclass(frozen=True)
class NewsData:
    vietnam: list[Article]
    global_: list[Article]


class NewsAdapter:
    """Fetches top headlines from GNews API (free tier, 100 req/day)."""

    async def fetch(self) -> NewsData:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                vn_task = client.get(
                    _BASE,
                    params={"country": "vn", "lang": "vi", "max": 5, "token": settings.gnews_api_key},
                )
                gl_task = client.get(
                    _BASE,
                    params={"lang": "en", "max": 5, "token": settings.gnews_api_key},
                )
                vn_resp, gl_resp = await _gather(vn_task, gl_task)
                return NewsData(
                    vietnam=_parse_articles(vn_resp),
                    global_=_parse_articles(gl_resp),
                )
        except Exception as exc:
            raise NewsFetchError(f"GNews request failed: {exc}") from exc


async def _gather(t1, t2):
    import asyncio
    return await asyncio.gather(t1, t2)


def _parse_articles(response: httpx.Response) -> list[Article]:
    response.raise_for_status()
    items = response.json().get("articles", [])[:5]
    return [
        Article(
            title=a.get("title", "")[:120],
            source=a.get("source", {}).get("name", ""),
            url=a.get("url", ""),
        )
        for a in items
    ]
