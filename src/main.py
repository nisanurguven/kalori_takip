from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.errors import register_error_handlers
from src.config import get_settings
from src.logging_config import register_request_logging, setup_logging

STATIC_DIR = Path(__file__).parent / "static"

settings = get_settings()
setup_logging(settings.log_level)

app = FastAPI(title=settings.app_name)
register_request_logging(app)
register_error_handlers(app)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
