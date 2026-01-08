from __future__ import annotations

import os
import time
from dataclasses import dataclass

import httpx
import pybreaker
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

DEFAULT_TIMEOUT = float(os.getenv("DOWNSTREAM_TIMEOUT", "3.0"))

class DownstreamError(RuntimeError): ...

breaker = pybreaker.CircuitBreaker(
    fail_max=int(os.getenv("CB_FAIL_MAX", "5")),
    reset_timeout=int(os.getenv("CB_RESET_TIMEOUT", "30")),
)

@dataclass
class DownstreamClient:
    base_url: str

    @retry(
        reraise=True,
        stop=stop_after_attempt(int(os.getenv("RETRY_ATTEMPTS", "3"))),
        wait=wait_exponential(multiplier=0.5, min=0.5, max=5),
        retry=retry_if_exception_type((httpx.RequestError, httpx.HTTPStatusError, DownstreamError)),
    )
    def get_json(self, path: str) -> dict:
        def _call():
            with httpx.Client(base_url=self.base_url, timeout=DEFAULT_TIMEOUT) as c:
                r = c.get(path)
                r.raise_for_status()
                return r.json()

        try:
            return breaker.call(_call)
        except pybreaker.CircuitBreakerError as e:
            raise DownstreamError("Circuit open: downstream unavailable") from e
