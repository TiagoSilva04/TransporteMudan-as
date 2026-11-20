"""Aplicação Flask — Sistema Web de Orçamentação de Transportes e Mudanças."""
from datetime import date

from flask import Flask, render_template

from config import Config

from . import db, routes


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.register_blueprint(routes.bp)

    @app.template_filter("eur")
    def eur(valor):
        texto = f"{float(valor):,.2f}".replace(",", " ").replace(".", ",")
        return f"{texto} €"

    @app.template_filter("duracao")
    def duracao(minutos):
        h, m = divmod(int(minutos), 60)
        if h and m:
            return f"{h} h {m} min"
        return f"{h} h" if h else f"{m} min"

    @app.template_filter("data_pt")
    def data_pt(iso):
        return date.fromisoformat(iso[:10]).strftime("%d/%m/%Y")

    @app.errorhandler(404)
    def nao_encontrado(_e):
        return render_template("404.html"), 404

    return app
