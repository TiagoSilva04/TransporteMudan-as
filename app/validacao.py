"""Validação e normalização dos dados do formulário."""
import json
import re
from datetime import date

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
TELEFONE_RE = re.compile(r"^\+?[0-9 ().-]+$")

MAX_DIVISOES, MAX_OBJETOS, MAX_QTD = 30, 100, 999


def _ler_inventario(texto):
    try:
        bruto = json.loads(texto or "[]")
    except (ValueError, TypeError):
        return None
    return bruto if isinstance(bruto, list) else None


def validar_pedido(form):
    """Devolve (dados, inventario, erros). `erros` é um dict campo -> mensagem."""
    erros = {}
    dados = {k: (form.get(k) or "").strip() for k in (
        "nome", "email", "telefone", "morada_origem", "morada_destino", "data_pretendida")}

    if len(dados["nome"]) < 3:
        erros["nome"] = "Indique o seu nome completo."
    if not EMAIL_RE.match(dados["email"]):
        erros["email"] = "Indique um email válido, por exemplo nome@exemplo.pt."
    digitos = re.sub(r"\D", "", dados["telefone"])
    if not TELEFONE_RE.match(dados["telefone"]) or not 9 <= len(digitos) <= 15:
        erros["telefone"] = "Indique um número de telefone com 9 a 15 dígitos."
    for campo, texto in (("morada_origem", "a morada de origem"),
                         ("morada_destino", "a morada de destino")):
        if len(dados[campo]) < 5:
            erros[campo] = f"Indique {texto}."
    try:
        if date.fromisoformat(dados["data_pretendida"]) < date.today():
            erros["data_pretendida"] = "A data pretendida não pode estar no passado."
    except ValueError:
        erros["data_pretendida"] = "Escolha uma data válida."

    inventario, erro_inv = _validar_inventario(_ler_inventario(form.get("inventario")))
    if erro_inv:
        erros["inventario"] = erro_inv
    return dados, inventario, erros


def _validar_inventario(bruto):
    if bruto is None:
        return [], "Não foi possível ler o inventário. Volte a adicionar as divisões."
    limpo = []
    for div in bruto[:MAX_DIVISOES]:
        if not isinstance(div, dict):
            continue
        nome = str(div.get("nome") or "").strip()[:60]
        objetos = []
        for obj in (div.get("objetos") or [])[:MAX_OBJETOS]:
            if not isinstance(obj, dict):
                continue
            descricao = str(obj.get("descricao") or "").strip()[:80]
            try:
                quantidade = int(obj.get("quantidade"))
            except (TypeError, ValueError):
                quantidade = 0
            objetos.append({
                "descricao": descricao,
                "quantidade": quantidade,
                "necessita_desmontagem": bool(obj.get("necessita_desmontagem")),
                "fragil": bool(obj.get("fragil")),
            })
        limpo.append({"nome": nome, "objetos": objetos})

    # Divisões totalmente vazias são ignoradas
    final = [d for d in limpo if d["nome"] or d["objetos"]]
    if not final:
        return final, "Adicione pelo menos uma divisão com um objeto."
    for d in final:
        if not d["nome"]:
            return final, "Dê um nome a todas as divisões."
        if not d["objetos"]:
            return final, f"A divisão «{d['nome']}» não tem objetos. Adicione um ou remova a divisão."
        for o in d["objetos"]:
            if not o["descricao"]:
                return final, f"Indique o nome de todos os objetos da divisão «{d['nome']}»."
            if not 1 <= o["quantidade"] <= MAX_QTD:
                return final, f"A quantidade de «{o['descricao']}» deve estar entre 1 e {MAX_QTD}."
    return final, None
