from dataclasses import dataclass

import httpx

from exceptions import GithubFetchError

_URL = "https://github-trending-api.vercel.app/repositories"


@dataclass(frozen=True)
class Repository:
    name: str
    author: str
    description: str
    language: str
    stars: int
    forks: int
    url: str


class GithubAdapter:
    """
    Fetches daily trending repositories from the community-maintained
    GitHub Trending API proxy (no key required).
    """

    async def fetch(self, limit: int = 8) -> list[Repository]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(_URL, params={"since": "daily"})
                response.raise_for_status()
                return self._parse(response.json(), limit)
        except Exception as exc:
            raise GithubFetchError(f"GitHub Trending request failed: {exc}") from exc

    @staticmethod
    def _parse(raw: list, limit: int) -> list[Repository]:
        return [
            Repository(
                name=r.get("name", ""),
                author=r.get("author", ""),
                description=(r.get("description") or "")[:120],
                language=r.get("language") or "Unknown",
                stars=r.get("stars", 0),
                forks=r.get("forks", 0),
                url=r.get("url", ""),
            )
            for r in raw[:limit]
        ]
