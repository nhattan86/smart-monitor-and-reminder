import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import widgets, ws
from services.mqtt_subscriber import MqttSubscriber
from services.widget_cache import WidgetCache
from services.ws_manager import WsManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(application: FastAPI):
    cache = WidgetCache()
    ws_manager = WsManager()
    mqtt_sub = MqttSubscriber(ws_manager)

    application.state.cache = cache
    application.state.ws_manager = ws_manager

    mqtt_sub.start()
    asyncio.create_task(cache.start_refresh_loop())

    logger.info("Web UI backend ready")
    yield

    mqtt_sub.stop()
    logger.info("Web UI backend shutting down")


def create_app() -> FastAPI:
    application = FastAPI(
        title="Smart Monitor — Web UI API",
        version="3.0.0",
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        lifespan=lifespan,
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET"],
        allow_headers=["*"],
    )
    application.include_router(ws.router)
    application.include_router(widgets.router, prefix="/api")

    @application.get("/health")
    async def health():
        return {"status": "ok", "version": "3.0.0"}

    return application


app = create_app()
