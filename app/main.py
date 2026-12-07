import uuid
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request

from app.core.config import get_settings
from app.core.errors import register_error_handlers
from app.core.logging import configure_logging, request_id_var


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()  # fails fast on bad config
    configure_logging()
    # Later modules attach shared clients here (DB engine, Redis, Qdrant).
    app.state.settings = settings
    yield
    # Close clients here.


def create_app() -> FastAPI:
    app = FastAPI(title="Multi-Tenant RAG Backend", lifespan=lifespan)
    register_error_handlers(app)

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        rid = request.headers.get("x-request-id") or uuid.uuid4().hex
        token = request_id_var.set(rid)
        try:
            response = await call_next(request)
            response.headers["x-request-id"] = rid
            return response
        finally:
            request_id_var.reset(token)

    @app.get("/healthz")
    async def healthz():
        return {"status": "ok"}

    return app


app = create_app()
