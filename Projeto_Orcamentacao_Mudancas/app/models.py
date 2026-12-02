"""Acesso aos dados: gravação e consulta de pedidos/orçamentos."""
from decimal import Decimal

from .db import get_db

ESTADOS = ("Pendente", "Aceite", "Recusado")


def numero_orcamento(id_orcamento, ano):
    """ORC-AAAA-NNNNN, derivado do id (único porque o id é único)."""
    return f"ORC-{ano}-{id_orcamento:05d}"


def obter_ou_criar_cliente(ligacao, nome, email, telefone):
    """Reutiliza o cliente pelo email (sem distinguir maiúsculas) e atualiza nome/telefone."""
    linha = ligacao.execute(
        "SELECT id_cliente FROM cliente WHERE email = ? COLLATE NOCASE", (email,)
    ).fetchone()
    if linha:
        ligacao.execute(
            "UPDATE cliente SET nome = ?, telefone = ? WHERE id_cliente = ?",
            (nome, telefone, linha["id_cliente"]),
        )
        return linha["id_cliente"]
    cursor = ligacao.execute(
        "INSERT INTO cliente (nome, email, telefone) VALUES (?, ?, ?)",
        (nome, email.lower(), telefone),
    )
    return cursor.lastrowid


def criar_pedido(dados, divisoes, estimativa):
    """Grava cliente, mudança, divisões, objetos e orçamento numa única transação.

    Devolve o id do orçamento criado. Em caso de erro faz rollback e volta a lançar a exceção.
    """
    ligacao = get_db()
    try:
        # Cliente, mudança, inventário e orçamento são uma unidade: nunca deixar
        # um pedido parcialmente gravado se uma inserção falhar a meio.
        with ligacao:  # BEGIN ... COMMIT (ou ROLLBACK automático em caso de exceção)
            id_cliente = obter_ou_criar_cliente(
                ligacao, dados["nome"], dados["email"], dados["telefone"]
            )
            id_mudanca = ligacao.execute(
                "INSERT INTO mudanca (id_cliente, morada_origem, morada_destino, data_pretendida)"
                " VALUES (?, ?, ?, ?)",
                (id_cliente, dados["morada_origem"], dados["morada_destino"],
                 dados["data_pretendida"]),
            ).lastrowid

            for divisao in divisoes:
                id_divisao = ligacao.execute(
                    "INSERT INTO divisao (id_mudanca, nome) VALUES (?, ?)",
                    (id_mudanca, divisao["nome"]),
                ).lastrowid
                ligacao.executemany(
                    "INSERT INTO objeto (id_divisao, descricao, quantidade,"
                    " necessita_desmontagem, fragil) VALUES (?, ?, ?, ?, ?)",
                    [
                        (id_divisao, o["descricao"], o["quantidade"],
                         1 if o["necessita_desmontagem"] else 0, 1 if o["fragil"] else 0)
                        for o in divisao["objetos"]
                    ],
                )

            cursor = ligacao.execute(
                "INSERT INTO orcamento (id_mudanca, tempo_estimado, preco_hora, subtotal,"
                " taxa_iva, valor_iva, total, estado)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, 'Pendente')",
                (id_mudanca, estimativa.tempo_estimado, str(estimativa.preco_hora),
                 str(estimativa.subtotal), str(estimativa.taxa_iva),
                 str(estimativa.valor_iva), str(estimativa.total)),
            )
            id_orcamento = cursor.lastrowid
            ano = ligacao.execute(
                "SELECT strftime('%Y', data_criacao) AS ano FROM orcamento WHERE id_orcamento = ?",
                (id_orcamento,),
            ).fetchone()["ano"]
            ligacao.execute(
                "UPDATE orcamento SET numero_orcamento = ? WHERE id_orcamento = ?",
                (numero_orcamento(id_orcamento, ano), id_orcamento),
            )
        return id_orcamento
    except Exception:
        ligacao.rollback()
        raise


def _decimais(orcamento):
    for campo in ("preco_hora", "subtotal", "taxa_iva", "valor_iva", "total"):
        orcamento[campo] = Decimal(orcamento[campo])
    return orcamento


def obter_orcamento(id_orcamento):
    """Devolve um dict com orçamento, cliente, mudança e inventário, ou None se não existir."""
    ligacao = get_db()
    linha = ligacao.execute(
        """
        SELECT o.*, m.morada_origem, m.morada_destino, m.data_pretendida, m.id_mudanca,
               c.id_cliente, c.nome, c.email, c.telefone
          FROM orcamento o
          JOIN mudanca m ON m.id_mudanca = o.id_mudanca
          JOIN cliente c ON c.id_cliente = m.id_cliente
         WHERE o.id_orcamento = ?
        """,
        (id_orcamento,),
    ).fetchone()
    if linha is None:
        return None

    orcamento = _decimais(dict(linha))
    divisoes = []
    for div in ligacao.execute(
        "SELECT id_divisao, nome FROM divisao WHERE id_mudanca = ? ORDER BY id_divisao",
        (orcamento["id_mudanca"],),
    ):
        objetos = [
            {
                "descricao": o["descricao"],
                "quantidade": o["quantidade"],
                "necessita_desmontagem": bool(o["necessita_desmontagem"]),
                "fragil": bool(o["fragil"]),
            }
            for o in ligacao.execute(
                "SELECT * FROM objeto WHERE id_divisao = ? ORDER BY id_objeto",
                (div["id_divisao"],),
            )
        ]
        divisoes.append({"nome": div["nome"], "objetos": objetos})
    orcamento["divisoes"] = divisoes
    orcamento["total_objetos"] = sum(o["quantidade"] for d in divisoes for o in d["objetos"])
    return orcamento


