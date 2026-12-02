"""Rotas da aplicação (blueprint principal)."""
import json
from datetime import date

from flask import (Blueprint, abort, current_app, flash, redirect, render_template,
                   request, url_for)

from . import models
from .calculo import Parametros, calcular_estimativa
from .validacao import LIMITES, ROTULOS, validar_pedido

bp = Blueprint("main", __name__)


def _contexto_formulario(dados=None, erros=None, erros_inventario=None, inventario_json="[]"):
    config = current_app.config
    return {
        "dados": dados or {},
        "erros": erros or {},
        "erros_inventario": erros_inventario or [],
        "rotulos": ROTULOS,
        "inventario_json": inventario_json,
        "hoje": date.today().isoformat(),
        "divisoes_predefinidas": config["DIVISOES_PREDEFINIDAS"],
        "catalogo": sorted(config["CATALOGO_OBJETOS"]),
        "limites": LIMITES,
        "config_js": json.dumps({
            "divisoes": config["DIVISOES_PREDEFINIDAS"],
            "catalogo": sorted(config["CATALOGO_OBJETOS"]),
            "maxQuantidade": LIMITES["max_quantidade"],
            "maxDivisoes": LIMITES["max_divisoes"],
        }, ensure_ascii=False),
    }


@bp.get("/")
def index():
    return render_template("index.html")


@bp.get("/orcamento")
def orcamento_form():
    return render_template("orcamento_form.html", **_contexto_formulario())


@bp.post("/orcamento")
def orcamento_submeter():
    inventario_json = request.form.get("inventario_json", "")
    dados, divisoes, erros, erros_inventario = validar_pedido(request.form)

    if erros or erros_inventario:
        # Mantém tudo o que o utilizador preencheu, incluindo o inventário.
        dados_form = {campo: request.form.get(campo, "") for campo in dados}
        contexto = _contexto_formulario(
            dados=dados_form, erros=erros, erros_inventario=erros_inventario,
            inventario_json=_json_seguro(inventario_json),
        )
        return render_template("orcamento_form.html", **contexto), 400

    estimativa = calcular_estimativa(divisoes, Parametros.de_config(current_app.config))
    id_orcamento = models.criar_pedido(dados, divisoes, estimativa)
    flash(
        "Pedido registado com sucesso. Recebeu uma estimativa, não um preço fechado: "
        "o preço final será confirmado pela empresa.",
        "sucesso",
    )
    return redirect(url_for("main.orcamento_resumo", id_orcamento=id_orcamento))


@bp.get("/orcamento/<int:id_orcamento>")
def orcamento_resumo(id_orcamento):
    orcamento = models.obter_orcamento(id_orcamento)
    if orcamento is None:
        abort(404)
    return render_template("orcamento_resumo.html", o=orcamento)


def _json_seguro(texto):
    """Devolve o inventário como JSON válido para voltar a preencher o formulário."""
    try:
        valor = json.loads(texto)
        if isinstance(valor, list):
            return json.dumps(valor, ensure_ascii=False)
    except (ValueError, TypeError):
        pass
    return "[]"
