# fault-tolerant-fastapi-service

A production-minded **FastAPI** service demonstrating **retries, circuit breakers, health checks, and CI**.

## What this signals
- Reliability patterns: **retry w/ backoff**, **circuit breaker**, **timeouts**, **bulkheads (limits)**
- Operability: **/healthz**, **/readyz**, structured logs, request IDs
- CI: Ruff + Pytest

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

uvicorn app.main:app --reload
```

## Endpoints
- `GET /healthz` liveness
- `GET /readyz` readiness (checks downstream)
- `GET /proxy/todo/{id}` calls a downstream API with retry + circuit breaker

## Local test
```bash
pytest -q
ruff check .
```

## Diagram
```mermaid
flowchart LR
  C[Client] --> API[FastAPI Service]
  API -->|Retry + Circuit Breaker| DS[Downstream API]
  API --> LOG[Logs]
```
