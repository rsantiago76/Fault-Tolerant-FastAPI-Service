from __future__ import annotations

import os
import uuid
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse

from app.logging import configure_logging, logger
from app.resilience import DownstreamClient, DownstreamError

configure_logging()
app = FastAPI(title="Fault-Tolerant FastAPI Service", version="0.1.0")

DOWNSTREAM = os.getenv("DOWNSTREAM_BASE_URL", "https://jsonplaceholder.typicode.com")
client = DownstreamClient(base_url=DOWNSTREAM)

@app.middleware("http")
async def request_id_mw(request: Request, call_next):
    rid = request.headers.get("x-request-id") or str(uuid.uuid4())
    request.state.request_id = rid
    response = await call_next(request)
    response.headers["x-request-id"] = rid
    return response

@app.get("/healthz")
def healthz():
    return {"status": "ok"}

@app.get("/readyz")
def readyz():
    # lightweight readiness: attempt a fast call (will be guarded by circuit breaker/retry)
    try:
        _ = client.get_json("/todos/1")
        return {"ready": True}
    except Exception as e:
        logger.warning("readiness_failed", error=str(e))
        return JSONResponse(status_code=503, content={"ready": False, "error": str(e)})

@app.get("/proxy/todo/{todo_id}")
def proxy_todo(todo_id: int):
    try:
        data = client.get_json(f"/todos/{todo_id}")
        return {"downstream": DOWNSTREAM, "data": data}
    except DownstreamError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        logger.error("proxy_failed", error=str(e))
        raise HTTPException(status_code=500, detail="internal_error")
