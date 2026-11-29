"""Health checks for every backing service.

The same checks back the `hippo health` CLI today and the API's /readyz endpoint in
Step 10. Liveness ("is the process up?") and readiness ("can it serve traffic, i.e. are its
dependencies reachable?") are different questions; this module answers the second.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass

from neo4j import GraphDatabase
from qdrant_client import QdrantClient

from hippocampus.config import Settings


@dataclass(frozen=True)
class CheckResult:
    service: str
    ok: bool
    latency_ms: float
    detail: str


def _timed(service: str, fn: Callable[[], str]) -> CheckResult:
    start = time.perf_counter()
    try:
        detail = fn()
        ok = True
    except Exception as exc:  # a health check must report failures, never raise them
        detail = f"{type(exc).__name__}: {exc}"
        ok = False
    return CheckResult(service, ok, (time.perf_counter() - start) * 1000, detail)


def check_qdrant(settings: Settings) -> CheckResult:
    def probe() -> str:
        client = QdrantClient(
            url=str(settings.qdrant.url),
            api_key=(
                settings.qdrant.api_key.get_secret_value() if settings.qdrant.api_key else None
            ),
            timeout=int(settings.qdrant.timeout_s),
        )
        try:
            n = len(client.get_collections().collections)
            return f"{n} collection(s)"
        finally:
            client.close()

    return _timed("qdrant", probe)


def check_neo4j(settings: Settings) -> CheckResult:
    def probe() -> str:
        auth = (settings.neo4j.user, settings.neo4j.password.get_secret_value())
        with GraphDatabase.driver(settings.neo4j.uri, auth=auth) as driver:
            driver.verify_connectivity()
            info = driver.get_server_info()
            return f"{info.agent}"

    return _timed("neo4j", probe)


def run_all(settings: Settings) -> list[CheckResult]:
    return [check_qdrant(settings), check_neo4j(settings)]
