import logging
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

logger = logging.getLogger("kalori_takip")


def setup_logging(level: str) -> None:
    logging.basicConfig(format="%(asctime)s %(levelname)s %(name)s %(message)s")
    logger.setLevel(level.upper())
    # Requests are logged by the middleware below
    logging.getLogger("uvicorn.access").disabled = True


def _level_for(path: str, status_code: int) -> int:
    if status_code >= 500:
        return logging.ERROR
    if status_code >= 400:
        return logging.WARNING
    # Render polls /health constantly
    return logging.DEBUG if path == "/health" else logging.INFO


def register_request_logging(app: FastAPI) -> None:
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        start = time.perf_counter()
        path = request.url.path
        try:
            response = await call_next(request)
        except Exception:
            logger.exception("Unhandled error on %s %s", request.method, path)
            response = JSONResponse(
                status_code=500, content={"detail": "Beklenmeyen bir hata oluştu."}
            )
        duration_ms = (time.perf_counter() - start) * 1000
        logger.log(
            _level_for(path, response.status_code),
            "%s %s %d %.1fms",
            request.method,
            path,
            response.status_code,
            duration_ms,
        )
        return response
