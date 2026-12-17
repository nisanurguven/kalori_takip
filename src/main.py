from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from src.config import get_settings
from src.logging_config import register_request_logging, setup_logging

STATIC_DIR = Path(__file__).parent / "static"

settings = get_settings()
setup_logging(settings.log_level)

app = FastAPI(title=settings.app_name)
register_request_logging(app)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
