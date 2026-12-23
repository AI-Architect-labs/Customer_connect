import json
import logging
from contextlib import asynccontextmanager
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from scripts.migrate import prepare_local

from .api.deps import get_db
from .api.router import api_router
from .core.config import settings
from .core.traffic import TrafficLimits
from .db.session import engine
from .models import MediaFile
from .services.media import MANAGED

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.environment != "production":
        prepare_local(engine)
    Path(settings.media_root).mkdir(parents=True, exist_ok=True)
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version="0.3.0",
    description="Customer Connect multi-vendor marketplace API",
    lifespan=lifespan,
)
app.add_middleware(
    TrafficLimits,
    api_prefix=settings.api_prefix,
    client_ip_header=settings.client_ip_header,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Content-Type",
        "Authorization",
        "X-Requested-With",
        "Idempotency-Key",
        "X-Order-Token",
    ],
)


@app.middleware("http")
async def record_request(request: Request, call_next):
    request_id = uuid4().hex
    started = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Content-Type-Options"] = "nosniff"
        if not request.url.path.startswith("/media/"):
            response.headers["Cache-Control"] = "no-store"
        return response
    finally:
        logger.info(
            json.dumps(
                {
                    "event": "http",
                    "request_id": request_id,
                    "method": request.method,
                    "route": getattr(request.scope.get("route"), "path", "unmatched"),
                    "status": status,
                    "elapsed_ms": round((perf_counter() - started) * 1000, 1),
                }
            )
        )


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Validation libraries include input values by default, including passwords and phone numbers.
    return JSONResponse(
        status_code=422,
        content={
            "detail": [
                {"loc": e["loc"], "msg": e["msg"], "type": e["type"]}
                for e in exc.errors()
            ]
        },
    )


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    # The server log keeps the traceback. Clients get the same shape as other errors.
    return JSONResponse(
        status_code=500,
        content={"detail": "Something went wrong on our side. Please try again."},
        headers={"Cache-Control": "no-store"},
    )


app.include_router(api_router, prefix=settings.api_prefix)


@app.get("/media/products/{vendor_id}/{filename}", include_in_schema=False)
def media(vendor_id: int, filename: str, db: Session = Depends(get_db)):
    path = f"/media/products/{vendor_id}/{filename}"
    if not MANAGED.fullmatch(path):
        raise HTTPException(404)
    headers = {"Cache-Control": "public, max-age=31536000, immutable"}
    if settings.media_storage == "database":
        content = db.scalar(select(MediaFile.content).where(MediaFile.path == path))
        if content is None:
            raise HTTPException(404)
        return Response(content, media_type="image/webp", headers=headers)
    file = Path(settings.media_root) / "products" / str(vendor_id) / filename
    if not file.is_file():
        raise HTTPException(404)
    return FileResponse(file, headers=headers)


@app.get("/", tags=["meta"])
def root() -> dict[str, str]:
    return {
        "name": settings.app_name,
        "docs": "/docs",
        "health": f"{settings.api_prefix}/health",
    }
