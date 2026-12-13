"""Command line helpers:  flask --app run init-db   /   flask --app run seed"""

import click
from flask.cli import with_appcontext

from .extensions import db
from .seed import seed_demo_data, seed_reference_data


@click.command("init-db")
@with_appcontext
def init_db():
    """Create all tables from the models (use schema.sql for MySQL instead)."""
    db.create_all()
    seed_reference_data()
    click.echo("Tables created and reference data added.")


@click.command("seed")
@with_appcontext
def seed():
    """Add demo programs and the demo admin / student accounts."""
    seed_demo_data()
    click.echo("Demo data added.  admin / Admin2026!   student / Student2026!")


def register_commands(app):
    app.cli.add_command(init_db)
    app.cli.add_command(seed)
