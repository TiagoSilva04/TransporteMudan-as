"""Lógica de cálculo da estimativa.

Módulo independente do Flask e da base de dados: recebe o inventário e os
parâmetros e devolve os valores. Assim pode ser testado isoladamente e
reutilizado nos próximos sprints.

Fórmulas:
    tempo (min)  = Σ quantidade × (tempo base + desmontagem + fragilidade)
    preço base   = tempo / 60 × preço por hora
    IVA          = preço base × taxa de IVA
    total        = preço base + IVA
"""
from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CENTIMO = Decimal("0.01")


def normalizar_nome(texto):
    """Ignora maiúsculas/minúsculas e espaços a mais: '  sofá ' -> 'sofá'."""
    return " ".join(str(texto).split()).casefold()


def arredondar(valor):
    # HALF_UP segue o arredondamento comercial em euros; evita o empate bancário
    # (ROUND_HALF_EVEN) que pode dar resultados inesperados em valores terminados em 0,005.
    return Decimal(valor).quantize(CENTIMO, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class Parametros:
    preco_hora: Decimal
    taxa_iva: Decimal
    tempo_desmontagem_min: int
    tempo_fragil_min: int
    tempo_base_padrao_min: int
    catalogo: dict

    @classmethod
    def de_config(cls, config):
        """Constrói os parâmetros a partir do config do Flask (ou de um dict)."""
        return cls(
            preco_hora=Decimal(str(config["PRECO_HORA"])),
            taxa_iva=Decimal(str(config["TAXA_IVA"])),
            tempo_desmontagem_min=int(config["TEMPO_DESMONTAGEM_MIN"]),
            tempo_fragil_min=int(config["TEMPO_FRAGIL_MIN"]),
            tempo_base_padrao_min=int(config["TEMPO_BASE_PADRAO_MIN"]),
            catalogo=dict(config["CATALOGO_OBJETOS"]),
        )


@dataclass(frozen=True)
class Estimativa:
    tempo_estimado: int      # minutos
    preco_hora: Decimal
    subtotal: Decimal        # preço base estimado
    taxa_iva: Decimal
    valor_iva: Decimal
    total: Decimal


def tempo_base_objeto(descricao, parametros):
    """Tempo base de uma unidade; usa o valor por defeito se não estiver no catálogo."""
    catalogo = {normalizar_nome(nome): minutos for nome, minutos in parametros.catalogo.items()}
    return catalogo.get(normalizar_nome(descricao), parametros.tempo_base_padrao_min)


def tempo_objeto(objeto, parametros):
    """Minutos de uma linha do inventário (já multiplicado pela quantidade)."""
    unitario = tempo_base_objeto(objeto["descricao"], parametros)
    if objeto.get("necessita_desmontagem"):
        unitario += parametros.tempo_desmontagem_min
    if objeto.get("fragil"):
        unitario += parametros.tempo_fragil_min
    return int(objeto["quantidade"]) * unitario


def calcular_estimativa(divisoes, parametros):
    """Recebe a lista de divisões (cada uma com 'objetos') e devolve a Estimativa."""
    minutos = sum(
        tempo_objeto(objeto, parametros)
        for divisao in divisoes
        for objeto in divisao["objetos"]
    )
    subtotal = arredondar(Decimal(minutos) / Decimal(60) * parametros.preco_hora)
    valor_iva = arredondar(subtotal * parametros.taxa_iva)
    total = arredondar(subtotal + valor_iva)
    return Estimativa(
        tempo_estimado=minutos,
        preco_hora=arredondar(parametros.preco_hora),
        subtotal=subtotal,
        taxa_iva=parametros.taxa_iva,
        valor_iva=valor_iva,
        total=total,
    )
