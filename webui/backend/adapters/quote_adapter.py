from dataclasses import dataclass

import httpx

from exceptions import QuoteFetchError

_URL = "https://zenquotes.io/api/random"


@dataclass(frozen=True)
class QuoteData:
    text: str
    author: str


_FALLBACK = QuoteData(
    text="The journey of a thousand miles begins with a single step.",
    author="Lao Tzu",
)


class QuoteAdapter:
    """Fetches a random motivational quote from ZenQuotes (free, no key)."""

    async def fetch(self) -> QuoteData:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(_URL)
                response.raise_for_status()
                item = response.json()[0]
                text = item.get("q", "")
                author = item.get("a", "Unknown")
                if not text:
                    return _FALLBACK
                return QuoteData(text=text, author=author)
        except Exception as exc:
            raise QuoteFetchError(f"ZenQuotes request failed: {exc}") from exc
