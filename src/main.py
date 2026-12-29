from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.api import summary, users
from src.api.errors import register_error_handlers
from src.api.foods import router as foods_router
from src.api.meals import router as meals_router
from src.config import get_settings
from src.database import SessionLocal, init_db
from src.logging_config import register_request_logging, setup_logging
from src.seed import seed_foods

STATIC_DIR = Path(__file__).parent / "static"

settings = get_settings()
setup_logging(settings.log_level)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # Render'da veritabanı her deploy'da sıfırlandığı için tablolar açılışta oluşturulur.
    init_db()
    with SessionLocal.begin() as db:
        seed_foods(db)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)
register_request_logging(app)
register_error_handlers(app)
app.include_router(users.router)
app.include_router(summary.router)
app.include_router(foods_router)
app.include_router(meals_router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
