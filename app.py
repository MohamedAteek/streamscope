from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager

from src.core.config import settings
from src.core.logging_config import setup_logging, get_logger
from src.routes import ingest, stream, dashboard

setup_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"StreamScope starting — env={settings.app_env}")
    yield
    logger.info("StreamScope shutting down")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="static"), name="static")

app.include_router(dashboard.router)
app.include_router(ingest.router)
app.include_router(stream.router)