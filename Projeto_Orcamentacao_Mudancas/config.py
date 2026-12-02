"""Configuração central da aplicação.

>>> TODOS os valores marcados como PROVISÓRIOS servem apenas para a primeira
>>> versão do sistema. Não são preços comerciais definitivos. Nos próximos
>>> sprints poderão passar para a base de dados / área administrativa.
"""
import os
from decimal import Decimal

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-alterar-em-producao")
    DATABASE = os.environ.get(
        "DATABASE", os.path.join(BASE_DIR, "instance", "mudancas.db")
    )

    # ---------------- PARÂMETROS PROVISÓRIOS DE CÁLCULO ----------------
    PRECO_HORA = Decimal("45.00")        # € por hora (PROVISÓRIO)
    TAXA_IVA = Decimal("0.23")           # 23 % (taxa normal em Portugal continental)
    TEMPO_DESMONTAGEM_MIN = 15           # minutos extra por unidade a desmontar (PROVISÓRIO)
    TEMPO_FRAGIL_MIN = 5                 # minutos extra por unidade frágil (PROVISÓRIO)
    TEMPO_BASE_PADRAO_MIN = 10           # tempo base de objetos fora do catálogo (PROVISÓRIO)

    # Tempo base de transporte por unidade, em minutos (PROVISÓRIO)
    CATALOGO_OBJETOS = {
        "Sofá": 25, "Televisão": 10, "Mesa de centro": 10, "Estante": 20,
        "Mesa de jantar": 25, "Cadeira": 5, "Candeeiro": 5, "Espelho": 8,
        "Frigorífico": 20, "Fogão": 20, "Máquina de lavar roupa": 20,
        "Micro-ondas": 5, "Caixa de cartão": 3, "Cama de casal": 30,
        "Cama de solteiro": 20, "Colchão": 10, "Guarda-fatos": 35,
        "Cómoda": 25, "Mesa de cabeceira": 8, "Secretária": 20,
        "Bicicleta": 10,
    }

    # Sugestões de objetos por divisão (o cliente pode escrever outros)
    DIVISOES_PREDEFINIDAS = {
        "Sala": ["Sofá", "Televisão", "Mesa de centro", "Estante", "Mesa de jantar",
                 "Cadeira", "Candeeiro", "Espelho"],
        "Cozinha": ["Frigorífico", "Fogão", "Máquina de lavar roupa", "Micro-ondas",
                    "Mesa de jantar", "Cadeira", "Caixa de cartão"],
        "Quarto": ["Cama de casal", "Cama de solteiro", "Colchão", "Guarda-fatos",
                   "Cómoda", "Mesa de cabeceira", "Espelho"],
        "Escritório": ["Secretária", "Cadeira", "Estante", "Caixa de cartão"],
        "Casa de banho": ["Máquina de lavar roupa", "Espelho", "Caixa de cartão"],
        "Garagem": ["Bicicleta", "Caixa de cartão"],
    }
