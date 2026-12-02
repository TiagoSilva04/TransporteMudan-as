"""Fábrica da aplicação Flask, filtros Jinja e páginas de erro."""
import os
from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from flask import Flask, render_template

from config import Config

NBSP = "\u00a0"  # espaço inseparável (evita quebrar "1 234,56 €" em duas linhas)


# ---------------------------------------------------------------------------
# Filtros de formatação em português de Portugal
# ---------------------------------------------------------------------------
def formatar_eur(valor):
    """1234.5 -> '1 234,50 €' (separador de milhares: espaço inseparável)."""
    if valor is None:
        return ""
    valor = Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    sinal = "-" if valor < 0 else ""
    inteiro, decimal = f"{abs(valor):.2f}".split(".")
    grupos = []
    while len(inteiro) > 3:
        grupos.insert(0, inteiro[-3:])
        inteiro = inteiro[:-3]
    grupos.insert(0, inteiro)
    return f"{sinal}{NBSP.join(grupos)},{decimal}{NBSP}€"


def formatar_duracao(minutos):
    """105 -> '1 h 45 min'; 45 -> '45 min'; 120 -> '2 h'."""
    if minutos is None:
        return ""
    minutos = int(minutos)
    horas, resto = divmod(minutos, 60)
    if horas and resto:
        return f"{horas}{NBSP}h {resto}{NBSP}min"
    if horas:
        return f"{horas}{NBSP}h"
    return f"{resto}{NBSP}min"


def formatar_data_pt(valor):
    """'2026-12-01' ou date -> '01/12/2026'."""
    if not valor:
        return ""
    if isinstance(valor, str):
        try:
            valor = datetime.fromisoformat(valor)
        except ValueError:
            return valor
    if isinstance(valor, datetime):
        return valor.strftime("%d/%m/%Y")
    if isinstance(valor, date):
        return valor.strftime("%d/%m/%Y")
    return str(valor)


def formatar_percentagem(fracao):
    """0.23 -> '23 %'."""
    valor = (Decimal(str(fracao)) * 100).normalize()
    texto = f"{valor:f}".replace(".", ",")
    return f"{texto}{NBSP}%"


def create_app(test_config=None):
    """Cria e configura a aplicação (padrão 'application factory')."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    # Garante que a pasta da base de dados existe.
    pasta_bd = os.path.dirname(app.config["DATABASE"])
    if pasta_bd:
        os.makedirs(pasta_bd, exist_ok=True)

    app.jinja_env.filters["eur"] = formatar_eur
    app.jinja_env.filters["duracao"] = formatar_duracao
    app.jinja_env.filters["data_pt"] = formatar_data_pt
    app.jinja_env.filters["percentagem"] = formatar_percentagem

    from . import db
    db.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    @app.errorhandler(404)
    def pagina_nao_encontrada(_erro):
        return render_template("404.html"), 404

    @app.context_processor
    def injetar_globais():
        return {"ano_atual": date.today().year}

    return app
