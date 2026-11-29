from __future__ import annotations

import pytest

from hippocampus.config import Settings
from hippocampus.health import check_neo4j, check_qdrant, run_all


def test_unreachable_services_report_failure_instead_of_raising() -> None:
    # Port 1 is reserved and closed, so both probes fail quickly.
    s = Settings.model_validate(
        {
            "qdrant": {"url": "http://127.0.0.1:1", "timeout_s": 1},
            "neo4j": {"uri": "bolt://127.0.0.1:1"},
        }
    )
    for result in (check_qdrant(s), check_neo4j(s)):
        assert result.ok is False
        assert result.detail  # carries the error for the operator
        assert result.latency_ms >= 0


@pytest.mark.integration
def test_all_services_healthy_against_compose_stack() -> None:
    results = run_all(Settings())
    assert all(r.ok for r in results), results
