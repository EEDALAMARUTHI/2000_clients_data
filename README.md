# Multi-Tenant RAG Backend (FastAPI)

Status: **Module 0 only** (architecture, config, app factory, logging, error handling).
Not production-ready. Isolation tests arrive in a later module.

## Run
    docker compose -f deploy/docker-compose.yml up -d
    cp .env.example .env     # set RAG_JWT_SECRET
    pip install -e ".[dev]"
    uvicorn app.main:app --reload
    pytest
