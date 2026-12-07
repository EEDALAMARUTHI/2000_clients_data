from functools import lru_cache
from typing import Literal

from pydantic import SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="RAG_", extra="ignore")

    env: Literal["local", "test", "staging", "production"] = "local"

    # Infrastructure
    database_url: str
    redis_url: str
    qdrant_url: str
    qdrant_api_key: SecretStr | None = None
    s3_endpoint: str | None = None
    s3_bucket: str = "rag-documents"

    # Auth: no default, so the app refuses to start without a secret
    jwt_secret: SecretStr
    jwt_algorithm: Literal["HS256"] = "HS256"
    jwt_access_ttl_seconds: int = 900  # 15 minutes
    jwt_issuer: str = "rag-backend"

    # Vector / embeddings
    shared_collection: str = "chunks_shared"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    embedding_dim: int = 384

    # Retrieval and cache
    retrieval_top_k: int = 30
    rerank_top_k: int = 8
    cache_ttl_seconds: int = 300

    @field_validator("qdrant_api_key", mode="before")
    @classmethod
    def _empty_key_is_none(cls, v):
        # .env.example ships `RAG_QDRANT_API_KEY=` (empty) for local use
        return None if v in ("", None) else v

    @model_validator(mode="after")
    def _validate_security(self) -> "Settings":
        secret = self.jwt_secret.get_secret_value()
        if len(secret) < 32:
            raise ValueError("RAG_JWT_SECRET must be at least 32 characters")
        if self.env in ("staging", "production") and self.qdrant_api_key is None:
            raise ValueError("RAG_QDRANT_API_KEY is required outside local/test")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]  # values come from env
