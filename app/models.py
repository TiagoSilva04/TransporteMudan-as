"""Operações sobre a base de dados (inserir e consultar)."""
import uuid
from datetime import datetime


def criar_pedido(db, dados, inventario, calculo):
    """Grava cliente, mudança, inventário e orçamento numa única transação.

    Devolve o id_orcamento. O número do orçamento é único (restrição UNIQUE).
    """
    try:
        # Um cliente pode ter várias mudanças/orçamentos: reutiliza-se pelo email.
        existente = db.execute(
            "SELECT id_cliente FROM cliente WHERE lower(email) = lower(?)",
            (dados["email"],)).fetchone()
        if existente:
            id_cliente = existente["id_cliente"]
            db.execute("UPDATE cliente SET nome = ?, telefone = ? WHERE id_cliente = ?",
                       (dados["nome"], dados["telefone"], id_cliente))
        else:
            cur = db.execute(
                "INSERT INTO cliente (nome, email, telefone) VALUES (?, ?, ?)",
                (dados["nome"], dados["email"], dados["telefone"]))
            id_cliente = cur.lastrowid

        cur = db.execute(
            "INSERT INTO mudanca (id_cliente, morada_origem, morada_destino, data_pretendida)"
            " VALUES (?, ?, ?, ?)",
            (id_cliente, dados["morada_origem"], dados["morada_destino"], dados["data_pretendida"]))
        id_mudanca = cur.lastrowid

        for div in inventario:
            cur = db.execute("INSERT INTO divisao (id_mudanca, nome) VALUES (?, ?)",
                             (id_mudanca, div["nome"]))
            id_divisao = cur.lastrowid
            db.executemany(
                "INSERT INTO objeto (id_divisao, descricao, quantidade, necessita_desmontagem, fragil)"
                " VALUES (?, ?, ?, ?, ?)",
                [(id_divisao, o["descricao"], o["quantidade"],
                  int(o["necessita_desmontagem"]), int(o["fragil"])) for o in div["objetos"]])

        agora = datetime.now()
        cur = db.execute(
            "INSERT INTO orcamento (numero_orcamento, id_mudanca, tempo_estimado, preco_hora,"
            " subtotal, taxa_iva, valor_iva, total, estado, data_criacao)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pendente', ?)",
            (uuid.uuid4().hex, id_mudanca, calculo["tempo_estimado"], float(calculo["preco_hora"]),
             float(calculo["subtotal"]), float(calculo["taxa_iva"]), float(calculo["valor_iva"]),
             float(calculo["total"]), agora.isoformat(timespec="seconds")))
        id_orcamento = cur.lastrowid
        # Número legível e único, derivado da chave primária
        db.execute("UPDATE orcamento SET numero_orcamento = ? WHERE id_orcamento = ?",
                   (f"ORC-{agora:%Y}-{id_orcamento:05d}", id_orcamento))
        db.commit()
        return id_orcamento
    except Exception:
        db.rollback()
        raise


def obter_orcamento(db, id_orcamento):
    """Devolve o orçamento completo (com inventário por divisões) ou None."""
    linha = db.execute(
        "SELECT o.*, m.morada_origem, m.morada_destino, m.data_pretendida, m.id_mudanca AS mid,"
        " c.nome AS cliente_nome, c.email, c.telefone"
        " FROM orcamento o JOIN mudanca m ON m.id_mudanca = o.id_mudanca"
        " JOIN cliente c ON c.id_cliente = m.id_cliente WHERE o.id_orcamento = ?",
        (id_orcamento,)).fetchone()
    if linha is None:
        return None
    orc = dict(linha)
    orc["divisoes"] = []
    for d in db.execute("SELECT * FROM divisao WHERE id_mudanca = ? ORDER BY id_divisao", (orc["mid"],)):
        objetos = db.execute("SELECT * FROM objeto WHERE id_divisao = ? ORDER BY id_objeto",
                             (d["id_divisao"],)).fetchall()
        orc["divisoes"].append({"nome": d["nome"], "objetos": [dict(o) for o in objetos]})
    return orc
