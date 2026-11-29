from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from pydantic import ValidationError

from hippocampus.config import Settings, get_settings


@pytest.fixture(autouse=True)
def _isolate_env(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Iterator[None]:
    """Run each test in an empty dir so a developer's real .env can't leak into tests."""
    monkeypatch.chdir(tmp_path)
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_defaults_point_at_local_compose_stack() -> None:
    s = Settings()
    assert str(s.qdrant.url) == "http://localhost:6333/"
    assert s.neo4j.uri == "bolt://localhost:7687"
    assert s.env == "dev"


def test_nested_env_vars_override_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HIPPO_QDRANT__URL", "http://qdrant:6333")
    monkeypatch.setenv("HIPPO_NEO4J__PASSWORD", "s3cret")
    s = Settings()
    assert str(s.qdrant.url) == "http://qdrant:6333/"
    assert s.neo4j.password.get_secret_value() == "s3cret"


def test_secrets_are_masked_when_serialised(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HIPPO_NEO4J__PASSWORD", "s3cret")
    dumped = Settings().model_dump_json()
    assert "s3cret" not in dumped


def test_invalid_values_fail_fast(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HIPPO_ENV", "staging")  # not an allowed literal
    with pytest.raises(ValidationError):
        Settings()


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()
