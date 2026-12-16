# free signals: https://194-242-56-10.sslip.io/m/gh
import logging
from uuid import uuid4
from http import HTTPStatus
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from dishka.integrations.fastapi import setup_dishka

from src.modules.market.entrypoints.api import router as market_router
from src.modules.market.infrastructure.tables import map_market_tables
from src.modules.storage.entrypoints.api import router as storage_router
from src.modules.storage.infrastructure.tables import map_storage_tables

from src.bootstrap import container
from src.core.logging_config import setup_logging
from src.shared.settings import settings
from src.shared.exceptions import InfrastructureError, DomainError


logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(_: FastAPI):
    setup_logging()
    map_storage_tables()
    map_market_tables()
    yield


app = FastAPI(
    title="Python Modular Monolith",
    debug=settings.debug,
    docs_url="/docs",
    lifespan=lifespan
)

setup_dishka(container, app)

app.include_router(market_router)
app.include_router(storage_router)


@app.get("/health")
async def healthcheck():
    return {"status": "OK"}


@app.exception_handler(RequestValidationError)
async def request_validation_error_handler(request: Request, exc: RequestValidationError):
    errors = [
        {"field": ".".join(map(str, error["loc"])), "message": error["msg"]}
        for error in exc.errors()
    ]
    return JSONResponse(
        status_code=422,
        content={
            "code": "validation_error",
            "message": "Request validation failed",
            "detail": {"errors": errors}
        }
    )

@app.exception_handler(DomainError)
async def domain_error_handler(request: Request, exc: DomainError):
    return JSONResponse(
        status_code=exc.status,
        content={"code": exc.code, "message": exc.message}
    )

@app.exception_handler(InfrastructureError)
async def infrastructure_error_handler(request: Request, exc: InfrastructureError):
    logger.warning(
        msg="Infrastructure error during request processing",
        exc_info=True,
        extra={"request_id": request.state.request_id}
    )
    return JSONResponse(
        status_code=exc.status,
        content={"code": exc.code, "message": exc.message}
    )

@app.middleware("http")
async def generic_exception_handler(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        logger.error(
            msg="Unexpected error during request processing",
            exc_info=True,
            extra={"request_id": request.state.request_id}
        )
        return JSONResponse(
            status_code=500,
            content={"code": "internal_server_error", "message": "Internal server error"}
        )

@app.middleware("http")
async def request_processing(request: Request, call_next):
    if request.url.path == "/health":
        return await call_next(request)

    request_id = uuid4()
    request.state.request_id = request_id

    response = await call_next(request)
    logger.info(
        msg=f"{request.method} {request.url.path} {response.status_code} {HTTPStatus(response.status_code).phrase}",
        extra={"request_id": request_id}
    )
    response.headers["X-Request-ID"] = str(request_id)
    return response
