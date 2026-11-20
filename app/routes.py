"""Rotas da aplicação."""
from datetime import date

from flask import (Blueprint, abort, current_app, flash, redirect,
                   render_template, request, url_for)

from . import models
from .calculo import calcular_orcamento
from .db import get_db
from .validacao import validar_pedido

bp = Blueprint("main", __name__)


@bp.get("/")
def index():
    return render_template("index.html")


@bp.route("/orcamento", methods=["GET", "POST"])
def novo_orcamento():
    dados, inventario, erros, estado = {}, [], {}, 200

    if request.method == "POST":
        dados, inventario, erros = validar_pedido(request.form)
        if not erros:
            calculo = calcular_orcamento(inventario, current_app.config)
            id_orcamento = models.criar_pedido(get_db(), dados, inventario, calculo)
            flash("O seu pedido foi registado com sucesso. Esta é uma estimativa: o preço final será confirmado pela empresa. Guarde o número de referência.")
            return redirect(url_for("main.ver_orcamento", id_orcamento=id_orcamento))
        estado = 400

    return render_template(
        "orcamento_form.html", dados=dados, erros=erros, hoje=date.today().isoformat(),
        inventario=inventario,
        divisoes_predefinidas=current_app.config["DIVISOES_PREDEFINIDAS"],
        catalogo=list(current_app.config["CATALOGO_OBJETOS"]),
    ), estado


@bp.get("/orcamento/<int:id_orcamento>")
def ver_orcamento(id_orcamento):
    orc = models.obter_orcamento(get_db(), id_orcamento)
    if orc is None:
        abort(404)
    return render_template("orcamento_resumo.html", orc=orc)
