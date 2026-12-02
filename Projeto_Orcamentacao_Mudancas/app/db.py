"""Ligação à base de dados SQLite e criação das tabelas."""
import sqlite3

import click
from flask import current_app, g


def get_db():
    """Devolve a ligação SQLite do pedido atual (uma por pedido HTTP)."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_erro=None):
    ligacao = g.pop("db", None)
    if ligacao is not None:
        ligacao.close()


def init_db():
    """Cria as tabelas se ainda não existirem. Nunca apaga dados."""
    ligacao = get_db()
    with current_app.open_resource("schema.sql") as ficheiro:
        ligacao.executescript(ficheiro.read().decode("utf-8"))
    ligacao.commit()


@click.command("init-db")
def init_db_command():
    """flask --app run init-db"""
    init_db()
    click.echo("Base de dados pronta (tabelas criadas ou já existentes).")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    # Criação automática no primeiro arranque (idempotente).
    with app.app_context():
        init_db()
