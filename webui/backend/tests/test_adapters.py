import pytest
from unittest.mock import AsyncMock, patch

from adapters.weather_adapter import WeatherAdapter, WeatherData
from adapters.quote_adapter import QuoteAdapter, QuoteData
from adapters.github_adapter import GithubAdapter, Repository
from exceptions import WeatherFetchError, QuoteFetchError, GithubFetchError


# ── Weather Adapter ────────────────────────────────────────────────────────────
class TestWeatherAdapter:
    # BUILD
    @pytest.fixture
    def adapter(self):
        return WeatherAdapter()

    # OPERATE + CHECK
    @pytest.mark.asyncio
    async def test_fetch_returns_weather_data_on_success(self, adapter):
        mock_json = {
            "current": {
                "temperature_2m": 32.5,
                "relative_humidity_2m": 80,
                "weather_code": 0,
                "wind_speed_10m": 12.0,
            }
        }
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_json
            mock_response.raise_for_status = AsyncMock()
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
            result = await adapter.fetch()
        assert result.temperature == pytest.approx(32.5)
        assert result.humidity == 80

    @pytest.mark.asyncio
    async def test_fetch_raises_weather_fetch_error_on_exception(self, adapter):
        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=Exception("network error")
            )
            with pytest.raises(WeatherFetchError):
                await adapter.fetch()


# ── Quote Adapter ──────────────────────────────────────────────────────────────
class TestQuoteAdapter:
    @pytest.fixture
    def adapter(self):
        return QuoteAdapter()

    @pytest.mark.asyncio
    async def test_fetch_returns_quote_data(self, adapter):
        mock_json = [{"q": "Test quote", "a": "Author"}]
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_json
            mock_response.raise_for_status = AsyncMock()
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
            result = await adapter.fetch()
        assert result.text == "Test quote"
        assert result.author == "Author"

    @pytest.mark.asyncio
    async def test_fetch_raises_on_failure(self, adapter):
        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=Exception("timeout")
            )
            with pytest.raises(QuoteFetchError):
                await adapter.fetch()


# ── GitHub Adapter ─────────────────────────────────────────────────────────────
class TestGithubAdapter:
    @pytest.fixture
    def adapter(self):
        return GithubAdapter()

    @pytest.mark.asyncio
    async def test_fetch_returns_repositories(self, adapter):
        mock_json = [
            {"name": "repo1", "author": "user1", "description": "desc", "language": "Python",
             "stars": 100, "forks": 10, "url": "https://github.com/user1/repo1"},
        ]
        with patch("httpx.AsyncClient") as mock_client:
            mock_response = AsyncMock()
            mock_response.json.return_value = mock_json
            mock_response.raise_for_status = AsyncMock()
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(return_value=mock_response)
            result = await adapter.fetch(limit=1)
        assert len(result) == 1
        assert result[0].name == "repo1"
        assert result[0].stars == 100

    @pytest.mark.asyncio
    async def test_fetch_raises_on_failure(self, adapter):
        with patch("httpx.AsyncClient") as mock_client:
            mock_client.return_value.__aenter__.return_value.get = AsyncMock(
                side_effect=Exception("503")
            )
            with pytest.raises(GithubFetchError):
                await adapter.fetch()
