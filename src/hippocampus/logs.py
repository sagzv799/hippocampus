"""Structured logging.

Logs are events with key/value fields, not formatted strings:

    log.info("chunk.embedded", doc_id=doc.id, n_chunks=42, latency_ms=18.3)

In dev these render as coloured, readable lines. In prod they render as one JSON object
per line, which log tools (Datadog, Loki, CloudWatch) can index and query, e.g.
"p95 latency_ms for event=retrieval.done grouped by retriever".
"""

from __future__ import annotations

import logging
import sys

import structlog

from hippocampus.config import Settings


def configure_logging(settings: Settings) -> None:
    shared_processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,  # e.g. request_id bound once per request
        structlog.processors.add_log_level,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
    ]
    renderer: structlog.types.Processor = (
        structlog.processors.JSONRenderer()
        if settings.env == "prod"
        else structlog.dev.ConsoleRenderer()
    )
    structlog.configure(
        processors=[*shared_processors, structlog.processors.format_exc_info, renderer],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[settings.log_level]
        ),
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None) -> structlog.stdlib.BoundLogger:
    return structlog.get_logger(name)  # type: ignore[no-any-return]
