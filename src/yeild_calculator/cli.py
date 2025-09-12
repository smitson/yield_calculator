"""CLI interface for the yield calculator."""

import click
from flask.cli import with_appcontext

from .app import create_app


@click.command()
@click.option("--host", default="127.0.0.1", help="Host to bind to")
@click.option("--port", default=5000, help="Port to bind to")
@click.option("--debug", is_flag=True, help="Enable debug mode")
def main(host: str, port: int, debug: bool) -> None:
    """Run the yield calculator web application."""
    app = create_app()
    app.run(host=host, port=port, debug=debug)


@click.command()
@with_appcontext
def init_db() -> None:
    """Initialize the database."""
    click.echo("Database initialization not yet implemented.")


if __name__ == "__main__":
    main()