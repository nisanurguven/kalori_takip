from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.errors import register_error_handlers
from src.api.foods import router as foods_router
from src.api.meals import router as meals_router
from src.config import get_settings
from src.database import init_db
from src.logging_config import register_request_logging, setup_logging

STATIC_DIR = Path(__file__).parent / "static"

settings = get_settings()
setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # Render'da veritabanı her deploy'da sıfırlandığı için tablolar açılışta oluşturulur.
    init_db()
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
register_request_logging(app)
register_error_handlers(app)
app.include_router(foods_router)
app.include_router(meals_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
