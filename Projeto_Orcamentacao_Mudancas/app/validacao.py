"""Validação e normalização dos dados do formulário (feita no servidor).

A validação no browser é apenas uma ajuda; a validação que conta é esta.
"""
import json
import re
from datetime import date

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")

LIMITES = {
    "nome": 100,
    "email": 254,
    "morada": 200,
    "divisao": 60,
    "objeto": 80,
    "max_divisoes": 30,
    "max_objetos_por_divisao": 100,
    "max_quantidade": 999,
}

CAMPOS = ("nome", "email", "telefone", "morada_origem", "morada_destino", "data_pretendida")

ROTULOS = {
    "nome": "Nome completo",
    "email": "Email",
    "telefone": "Telefone",
    "morada_origem": "Morada de origem",
    "morada_destino": "Morada de destino",
    "data_pretendida": "Data pretendida",
    "inventario": "Inventário",
}


def limpar(texto):
    """Remove espaços nas pontas e espaços repetidos."""
    return " ".join(str(texto or "").split())


def para_booleano(valor):
    return valor in (True, 1, "1", "true", "on", "sim")


def validar_cliente_e_mudanca(form, hoje=None):
    """Devolve (dados, erros). 'erros' é um dict campo -> mensagem."""
    hoje = hoje or date.today()
    dados = {campo: limpar(form.get(campo, "")) for campo in CAMPOS}
    dados["email"] = dados["email"].lower()
    erros = {}

    for campo in CAMPOS:
        if not dados[campo]:
            erros[campo] = f"{ROTULOS[campo]}: campo obrigatório."

    if "nome" not in erros:
        if len(dados["nome"]) < 3:
            erros["nome"] = "O nome deve ter pelo menos 3 caracteres."
        elif len(dados["nome"]) > LIMITES["nome"]:
            erros["nome"] = f"O nome não pode ter mais de {LIMITES['nome']} caracteres."

    if "email" not in erros:
        if len(dados["email"]) > LIMITES["email"] or not EMAIL_RE.match(dados["email"]):
            erros["email"] = "Indique um email válido (ex.: nome@exemplo.pt)."

    if "telefone" not in erros:
        telefone = dados["telefone"]
        digitos = re.sub(r"\D", "", telefone)
        if not re.fullmatch(r"\+?[\d\s().-]+", telefone) or not 9 <= len(digitos) <= 15:
            erros["telefone"] = "O telefone deve ter entre 9 e 15 dígitos."

    for campo in ("morada_origem", "morada_destino"):
        if campo not in erros:
            if len(dados[campo]) < 5:
                erros[campo] = "A morada deve ter pelo menos 5 caracteres."
            elif len(dados[campo]) > LIMITES["morada"]:
                erros[campo] = f"A morada não pode ter mais de {LIMITES['morada']} caracteres."

    if "data_pretendida" not in erros:
        try:
            data = date.fromisoformat(dados["data_pretendida"])
        except ValueError:
            erros["data_pretendida"] = "Indique uma data válida."
        else:
            if data < hoje:
                erros["data_pretendida"] = "A data não pode ser no passado."
            else:
                dados["data_pretendida"] = data.isoformat()

    # Devolve os erros pela ordem em que os campos aparecem no formulário.
    erros = {campo: erros[campo] for campo in CAMPOS if campo in erros}
    return dados, erros


def validar_inventario(texto_json):
    """Valida o inventário enviado como JSON.

    Formato esperado:
        [{"nome": "Sala", "objetos": [
            {"descricao": "Sofá", "quantidade": 2,
             "necessita_desmontagem": true, "fragil": false}]}]

    Devolve (divisoes_normalizadas, lista_de_erros).
    """
    erros = []
    if not texto_json or not str(texto_json).strip():
        return [], ["Adicione pelo menos uma divisão com objetos."]

    try:
        bruto = json.loads(texto_json)
    except (ValueError, TypeError):
        return [], ["O inventário recebido não é válido. Volte a preenchê-lo."]

    if not isinstance(bruto, list):
        return [], ["O inventário recebido não é válido. Volte a preenchê-lo."]
    if not bruto:
        return [], ["Adicione pelo menos uma divisão com objetos."]
    if len(bruto) > LIMITES["max_divisoes"]:
        return [], [f"No máximo {LIMITES['max_divisoes']} divisões por pedido."]

    divisoes = []
    for i, div in enumerate(bruto, start=1):
        if not isinstance(div, dict):
            erros.append(f"Divisão {i}: formato inválido.")
            continue
        nome = limpar(div.get("nome", ""))
        etiqueta = f"Divisão {i}" + (f" ({nome})" if nome else "")
        if not nome:
            erros.append(f"Divisão {i}: indique o nome da divisão.")
        elif len(nome) > LIMITES["divisao"]:
            erros.append(f"{etiqueta}: nome demasiado longo (máx. {LIMITES['divisao']}).")

        objetos_brutos = div.get("objetos")
        if not isinstance(objetos_brutos, list) or not objetos_brutos:
            erros.append(f"{etiqueta}: adicione pelo menos um objeto.")
            objetos_brutos = []
        elif len(objetos_brutos) > LIMITES["max_objetos_por_divisao"]:
            erros.append(f"{etiqueta}: demasiados objetos.")
            objetos_brutos = []

        objetos = []
        for j, obj in enumerate(objetos_brutos, start=1):
            if not isinstance(obj, dict):
                erros.append(f"{etiqueta}, objeto {j}: formato inválido.")
                continue
            descricao = limpar(obj.get("descricao", ""))
            if not descricao:
                erros.append(f"{etiqueta}, objeto {j}: indique o nome do objeto.")
            elif len(descricao) > LIMITES["objeto"]:
                erros.append(f"{etiqueta}, objeto {j}: nome demasiado longo.")

            quantidade = obj.get("quantidade")
            if isinstance(quantidade, bool):
                quantidade = None
            try:
                if isinstance(quantidade, float) and not quantidade.is_integer():
                    raise ValueError
                quantidade = int(str(quantidade).strip())
            except (TypeError, ValueError):
                quantidade = None
            if quantidade is None or not 1 <= quantidade <= LIMITES["max_quantidade"]:
                nome_obj = descricao or f"objeto {j}"
                erros.append(
                    f"{etiqueta}, {nome_obj}: a quantidade deve ser um número inteiro "
                    f"entre 1 e {LIMITES['max_quantidade']}."
                )

            objetos.append({
                "descricao": descricao,
                "quantidade": quantidade,
                "necessita_desmontagem": para_booleano(obj.get("necessita_desmontagem")),
                "fragil": para_booleano(obj.get("fragil")),
            })

        divisoes.append({"nome": nome, "objetos": objetos})

    return divisoes, erros


def validar_pedido(form, hoje=None):
    """Valida o formulário completo. Devolve (dados, divisoes, erros_campos, erros_inventario)."""
    dados, erros = validar_cliente_e_mudanca(form, hoje=hoje)
    divisoes, erros_inventario = validar_inventario(form.get("inventario_json", ""))
    return dados, divisoes, erros, erros_inventario
