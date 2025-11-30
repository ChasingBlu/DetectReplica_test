import sys
from pathlib import Path

import typer

from detectreplica.db import init_db, session_scope
from detectreplica.service import claim_benefit, generate_duplicate_report, load_citizens

app = typer.Typer(help="DetectReplica CLI")


@app.callback()
def bootstrap():
    """Ensure database exists before any command."""
    init_db()


@app.command()
def load(csv_path: Path):
    """Bulk-load serial/name CSV into the citizen table."""
    try:
        with session_scope() as session:
            count = load_citizens(csv_path, session)
        typer.echo(f"Loaded {count} citizens from {csv_path}")
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command()
def claim(serial: str, clerk_id: str = typer.Option(None, "--clerk-id")):
    """Insert a benefit claim and test for duplicates."""
    try:
        with session_scope() as session:
            result = claim_benefit(serial, session, clerk_id=clerk_id)
        typer.echo(result)
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc


@app.command()
def report(date: str, output: Path = typer.Option(None, "--output", "-o")):
    """Emit CSV of duplicate claims for a given date (YYYY-MM-DD)."""
    try:
        with session_scope() as session:
            out_path = generate_duplicate_report(date, session, output_dir=output)
        typer.echo(f"Report written to {out_path}")
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()
