"""Lógica de cálculo do orçamento (sem dependências de Flask ou da BD).

Tempo estimado = soma de quantidade × (tempo base + desmontagem + fragilidade)
Preço base     = tempo (horas) × preço/hora
IVA            = preço base × taxa de IVA
Total          = preço base + IVA

O tempo é calculado em minutos inteiros; os valores monetários usam Decimal
e são arredondados ao cêntimo.
"""
from decimal import ROUND_HALF_UP, Decimal

CENTIMO = Decimal("0.01")


def _normalizar(texto):
    return " ".join(str(texto).casefold().split())


def tempo_base(descricao, config):
    catalogo = {_normalizar(k): v for k, v in config["CATALOGO_OBJETOS"].items()}
    return catalogo.get(_normalizar(descricao), config["TEMPO_BASE_PADRAO_MIN"])


def tempo_objeto(obj, config):
    """Minutos totais de um objeto (já multiplicado pela quantidade)."""
    por_unidade = tempo_base(obj["descricao"], config)
    if obj["necessita_desmontagem"]:
        por_unidade += config["TEMPO_DESMONTAGEM_MIN"]
    if obj["fragil"]:
        por_unidade += config["TEMPO_FRAGIL_MIN"]
    return por_unidade * obj["quantidade"]


def calcular_orcamento(inventario, config):
    minutos = sum(
        tempo_objeto(obj, config)
        for divisao in inventario
        for obj in divisao["objetos"]
    )
    preco_hora = Decimal(config["PRECO_HORA"])
    taxa_iva = Decimal(config["TAXA_IVA"])

    subtotal = (Decimal(minutos) / Decimal(60) * preco_hora).quantize(CENTIMO, ROUND_HALF_UP)
    valor_iva = (subtotal * taxa_iva).quantize(CENTIMO, ROUND_HALF_UP)
    return {
        "tempo_estimado": minutos,
        "preco_hora": preco_hora,
        "subtotal": subtotal,
        "taxa_iva": taxa_iva,
        "valor_iva": valor_iva,
        "total": subtotal + valor_iva,
    }
