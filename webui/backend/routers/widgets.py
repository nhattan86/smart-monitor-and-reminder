import dataclasses
import logging
from typing import Any

from fastapi import APIRouter, HTTPException, Request

from exceptions import GithubFetchError, NewsFetchError, QuoteFetchError, WeatherFetchError
from services.widget_cache import WidgetCache

router = APIRouter(tags=["widgets"])
logger = logging.getLogger(__name__)


def _to_dict(obj: Any) -> Any:
    """Recursively convert dataclass instances to dicts for JSON serialisation."""
    if dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        return {k: _to_dict(v) for k, v in dataclasses.asdict(obj).items()}
    if isinstance(obj, list):
        return [_to_dict(i) for i in obj]
    return obj


@router.get("/widgets/weather")
async def get_weather(request: Request):
    cache: WidgetCache = request.app.state.cache
    try:
        data = await cache.get_weather()
        return _to_dict(data)
    except WeatherFetchError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/widgets/quote")
async def get_quote(request: Request):
    cache: WidgetCache = request.app.state.cache
    try:
        data = await cache.get_quote()
        return _to_dict(data)
    except QuoteFetchError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/widgets/news")
async def get_news(request: Request):
    cache: WidgetCache = request.app.state.cache
    try:
        data = await cache.get_news()
        return _to_dict(data)
    except NewsFetchError as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/widgets/github")
async def get_github(request: Request):
    cache: WidgetCache = request.app.state.cache
    try:
        data = await cache.get_github()
        return _to_dict(data)
    except GithubFetchError as exc:
        raise HTTPException(status_code=503, detail=str(exc))
