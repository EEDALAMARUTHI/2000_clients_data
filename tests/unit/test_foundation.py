import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

BASE = {
    "RAG_DATABASE_URL": "postgresql+asyncpg://x:x@localhost/x",
    "RAG_REDIS_URL": "redis://localhost:6379/0",
    "RAG_QDRANT_URL": "http://localhost:6333",
}


def _env(monkeypatch, **extra):
    for k, v in {**BASE, **extra}.items():
        monkeypatch.setenv(k, v)
    from app.core.config import get_settings
    get_settings.cache_clear()


def test_healthz_and_request_id(monkeypatch):
    _env(monkeypatch, RAG_JWT_SECRET="a" * 40)
    from app.main import create_app
    with TestClient(create_app()) as client:
        r = client.get("/healthz")
        assert r.status_code == 200 and r.json() == {"status": "ok"}
        assert "x-request-id" in r.headers


def test_short_jwt_secret_rejected(monkeypatch):
    _env(monkeypatch, RAG_JWT_SECRET="short")
    from app.core.config import Settings
    with pytest.raises(ValidationError):
        Settings()


def test_production_requires_qdrant_key(monkeypatch):
    _env(monkeypatch, RAG_JWT_SECRET="a" * 40, RAG_ENV="production")
    from app.core.config import Settings
    with pytest.raises(ValidationError):
        Settings()
