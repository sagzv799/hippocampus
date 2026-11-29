"""`hippo` CLI entry point. Subcommands (ingest, query, eval, bench) arrive step by step."""

from __future__ import annotations

import typer

from hippocampus.config import get_settings
from hippocampus.health import run_all
from hippocampus.logs import configure_logging

app = typer.Typer(help="hippocampus: vector + graph RAG", no_args_is_help=True)


@app.callback()
def _main() -> None:
    configure_logging(get_settings())


@app.command()
def health() -> None:
    """Check connectivity to every backing service. Exits non-zero if any is down."""
    results = run_all(get_settings())
    for r in results:
        mark = typer.style("OK  ", fg="green") if r.ok else typer.style("FAIL", fg="red")
        typer.echo(f"{mark} {r.service:<8} {r.latency_ms:7.1f} ms  {r.detail}")
    if not all(r.ok for r in results):
        raise typer.Exit(code=1)


@app.command()
def config() -> None:
    """Print the resolved configuration (secrets are masked)."""
    typer.echo(get_settings().model_dump_json(indent=2))


if __name__ == "__main__":
    app()
