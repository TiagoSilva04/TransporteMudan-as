"""Testes automáticos (unittest, sem dependências extra).

Executar na pasta do projeto:  python -m unittest -v
Cada teste usa uma base de dados temporária, por isso não mexe nos dados reais.
"""
import json
import os
import sqlite3
import sys
import tempfile
import unittest
from contextlib import contextmanager
from datetime import date, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app, formatar_data_pt, formatar_duracao, formatar_eur  # noqa: E402
from app.calculo import Parametros, calcular_estimativa  # noqa: E402
from config import Config  # noqa: E402

NBSP = " "
AMANHA = (date.today() + timedelta(days=1)).isoformat()

INVENTARIO_VERIFICACAO = [
    {"nome": "Sala", "objetos": [
        {"descricao": "Sofá", "quantidade": 2, "necessita_desmontagem": True, "fragil": False},
        {"descricao": "Televisão", "quantidade": 1, "necessita_desmontagem": False, "fragil": True},
        {"descricao": "Piano", "quantidade": 1, "necessita_desmontagem": False, "fragil": False},
    ]},
]


def dados_validos(**alteracoes):
    dados = {
        "nome": "Ana Silva",
        "email": "ana.silva@exemplo.pt",
        "telefone": "912 345 678",
        "morada_origem": "Rua das Flores 10, 4000-001 Porto",
        "morada_destino": "Avenida da Liberdade 200, 1250-001 Lisboa",
        "data_pretendida": AMANHA,
        "inventario_json": json.dumps(INVENTARIO_VERIFICACAO),
    }
    dados.update(alteracoes)
    return dados


class BaseTeste(unittest.TestCase):
    def setUp(self):
        self.fd, self.caminho_bd = tempfile.mkstemp(suffix=".db")
        self.app = create_app({"TESTING": True, "DATABASE": self.caminho_bd,
                               "SECRET_KEY": "teste"})
        self.cliente = self.app.test_client()

    def tearDown(self):
        os.close(self.fd)
        os.unlink(self.caminho_bd)

    @contextmanager
    def bd(self):
        """Ligação direta à BD de teste (faz commit e fecha no fim)."""
        ligacao = sqlite3.connect(self.caminho_bd)
        ligacao.row_factory = sqlite3.Row
        try:
            with ligacao:
                yield ligacao
        finally:
            ligacao.close()

    def contar(self, tabela):
        with self.bd() as ligacao:
            return ligacao.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0]

    def submeter(self, **alteracoes):
        return self.cliente.post("/orcamento", data=dados_validos(**alteracoes))


# ---------------------------------------------------------------------------
class TestePaginas(BaseTeste):
    def test_pagina_inicial(self):
        r = self.cliente.get("/")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertIn("Pedir orçamento", html)
        self.assertIn("Como funciona", html)
        self.assertIn("estimativa", html.lower())
        self.assertIn('viewport-fit=cover', html)

    def test_formulario(self):
        r = self.cliente.get("/orcamento")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for campo in ("nome", "email", "telefone", "morada_origem", "morada_destino",
                      "data_pretendida", "inventario_json"):
            self.assertIn(f'name="{campo}"', html)
        self.assertIn('id="lista-nomes-divisoes"', html)
        self.assertIn('id="lista-objetos"', html)
        self.assertIn("não uma certeza", html)

    def test_404_rota_inexistente(self):
        r = self.cliente.get("/nao-existe")
        self.assertEqual(r.status_code, 404)
        self.assertIn("Esta caixa ficou perdida", r.get_data(as_text=True))

    def test_404_orcamento_inexistente(self):
        self.assertEqual(self.cliente.get("/orcamento/9999").status_code, 404)


# ---------------------------------------------------------------------------
class TesteValidacao(BaseTeste):
    def test_campos_vazios(self):
        r = self.cliente.post("/orcamento", data={})
        self.assertEqual(r.status_code, 400)
        html = r.get_data(as_text=True)
        self.assertIn("campo obrigatório", html)
        self.assertIn('role="alert"', html)
        self.assertEqual(self.contar("orcamento"), 0)

    def test_nome_curto(self):
        r = self.submeter(nome="Al")
        self.assertEqual(r.status_code, 400)
        self.assertIn("pelo menos 3 caracteres", r.get_data(as_text=True))

    def test_email_invalido(self):
        r = self.submeter(email="ana-sem-arroba.pt")
        self.assertEqual(r.status_code, 400)
        self.assertIn("email válido", r.get_data(as_text=True))

    def test_telefone_invalido(self):
        for telefone in ("1234", "1" * 16, "91234567a"):
            r = self.submeter(telefone=telefone)
            self.assertEqual(r.status_code, 400, telefone)
            self.assertIn("entre 9 e 15 dígitos", r.get_data(as_text=True))

    def test_telefone_internacional_valido(self):
        self.assertEqual(self.submeter(telefone="+351 912 345 678").status_code, 302)

    def test_morada_curta(self):
        r = self.submeter(morada_destino="Rua")
        self.assertEqual(r.status_code, 400)
        self.assertIn("pelo menos 5 caracteres", r.get_data(as_text=True))

    def test_data_no_passado(self):
        ontem = (date.today() - timedelta(days=1)).isoformat()
        r = self.submeter(data_pretendida=ontem)
        self.assertEqual(r.status_code, 400)
        self.assertIn("não pode ser no passado", r.get_data(as_text=True))

    def test_data_invalida(self):
        r = self.submeter(data_pretendida="31-02-2027")
        self.assertEqual(r.status_code, 400)
        self.assertIn("data válida", r.get_data(as_text=True))

    def test_data_de_hoje_aceite(self):
        self.assertEqual(self.submeter(data_pretendida=date.today().isoformat()).status_code, 302)

    def test_inventario_vazio(self):
        r = self.submeter(inventario_json="[]")
        self.assertEqual(r.status_code, 400)
        self.assertIn("pelo menos uma divisão", r.get_data(as_text=True))

    def test_divisao_sem_nome(self):
        inv = [{"nome": "  ", "objetos": [{"descricao": "Sofá", "quantidade": 1}]}]
        r = self.submeter(inventario_json=json.dumps(inv))
        self.assertEqual(r.status_code, 400)
        self.assertIn("indique o nome da divisão", r.get_data(as_text=True))

    def test_divisao_sem_objetos(self):
        inv = [{"nome": "Sala", "objetos": []}]
        r = self.submeter(inventario_json=json.dumps(inv))
        self.assertEqual(r.status_code, 400)
        self.assertIn("adicione pelo menos um objeto", r.get_data(as_text=True))

    def test_objeto_sem_nome(self):
        inv = [{"nome": "Sala", "objetos": [{"descricao": "", "quantidade": 1}]}]
        r = self.submeter(inventario_json=json.dumps(inv))
        self.assertEqual(r.status_code, 400)
        self.assertIn("indique o nome do objeto", r.get_data(as_text=True))

    def test_quantidade_invalida(self):
        for qtd in (0, -1, 1000, "abc", 1.5, None, True):
            inv = [{"nome": "Sala", "objetos": [{"descricao": "Sofá", "quantidade": qtd}]}]
            r = self.submeter(inventario_json=json.dumps(inv))
            self.assertEqual(r.status_code, 400, qtd)
            self.assertIn("a quantidade deve ser um número inteiro", r.get_data(as_text=True))

    def test_json_invalido(self):
        r = self.submeter(inventario_json="{isto não é json")
        self.assertEqual(r.status_code, 400)
        self.assertIn("não é válido", r.get_data(as_text=True))

    def test_json_com_formato_errado(self):
        r = self.submeter(inventario_json=json.dumps({"nome": "Sala"}))
        self.assertEqual(r.status_code, 400)

    def test_dados_preservados_apos_erro(self):
        r = self.submeter(email="invalido")
        html = r.get_data(as_text=True)
        self.assertEqual(r.status_code, 400)
        self.assertIn('value="Ana Silva"', html)
        self.assertIn('value="912 345 678"', html)
        self.assertIn('value="invalido"', html)
        self.assertIn("Rua das Flores 10", html)
        self.assertIn(f'value="{AMANHA}"', html)
        # O inventário volta no campo oculto (escapado em HTML).
        self.assertIn("Televis", html)
        self.assertIn("Piano", html)
        self.assertEqual(self.contar("orcamento"), 0)

    def test_escapa_html(self):
        r = self.submeter(nome="<script>alert(1)</script>", email="x")
        html = r.get_data(as_text=True)
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)


# ---------------------------------------------------------------------------
class TesteCalculo(unittest.TestCase):
    def setUp(self):
        self.parametros = Parametros.de_config(vars(Config))

    def test_caso_de_verificacao(self):
        """2 Sofás c/ desmontagem + 1 TV frágil + 1 Piano = 105 min, 78,75 €, 18,11 €, 96,86 €."""
        e = calcular_estimativa(INVENTARIO_VERIFICACAO, self.parametros)
        self.assertEqual(e.tempo_estimado, 105)
        self.assertEqual(e.subtotal, Decimal("78.75"))
        self.assertEqual(e.valor_iva, Decimal("18.11"))
        self.assertEqual(e.total, Decimal("96.86"))

    def test_catalogo_ignora_maiusculas_e_espacos(self):
        inv = [{"nome": "Sala", "objetos": [
            {"descricao": "  sOFÁ   ", "quantidade": 1},
            {"descricao": "mesa   de  CENTRO", "quantidade": 1}]}]
        self.assertEqual(calcular_estimativa(inv, self.parametros).tempo_estimado, 35)

    def test_objeto_fora_do_catalogo(self):
        inv = [{"nome": "Sala", "objetos": [{"descricao": "Aquário", "quantidade": 3}]}]
        self.assertEqual(calcular_estimativa(inv, self.parametros).tempo_estimado, 30)

    def test_arredondamento_half_up(self):
        # 1 min → 0,75 € ; IVA = 0,1725 → 0,17 ; total 0,92
        parametros = Parametros.de_config({**vars(Config), "CATALOGO_OBJETOS": {"X": 1}})
        e = calcular_estimativa([{"nome": "A", "objetos": [{"descricao": "X", "quantidade": 1}]}],
                                parametros)
        self.assertEqual((e.subtotal, e.valor_iva, e.total),
                         (Decimal("0.75"), Decimal("0.17"), Decimal("0.92")))
        # 2 min → 1,50 € ; IVA = 0,345 → 0,35 (ROUND_HALF_UP)
        e = calcular_estimativa([{"nome": "A", "objetos": [{"descricao": "X", "quantidade": 2}]}],
                                parametros)
        self.assertEqual(e.valor_iva, Decimal("0.35"))

    def test_varias_divisoes(self):
        inv = [
            {"nome": "Quarto", "objetos": [{"descricao": "Cama de casal", "quantidade": 1,
                                            "necessita_desmontagem": True}]},
            {"nome": "Cozinha", "objetos": [{"descricao": "Frigorífico", "quantidade": 1,
                                             "fragil": True}]},
        ]
        self.assertEqual(calcular_estimativa(inv, self.parametros).tempo_estimado, 45 + 25)


class TesteFormatacao(unittest.TestCase):
    def test_eur(self):
        self.assertEqual(formatar_eur(Decimal("1234.56")), f"1{NBSP}234,56{NBSP}€")
        self.assertEqual(formatar_eur(Decimal("96.86")), f"96,86{NBSP}€")
        self.assertEqual(formatar_eur(Decimal("1234567")), f"1{NBSP}234{NBSP}567,00{NBSP}€")

    def test_duracao(self):
        self.assertEqual(formatar_duracao(105), f"1{NBSP}h 45{NBSP}min")
        self.assertEqual(formatar_duracao(45), f"45{NBSP}min")
        self.assertEqual(formatar_duracao(120), f"2{NBSP}h")

    def test_data(self):
        self.assertEqual(formatar_data_pt("2027-03-09"), "09/03/2027")


# ---------------------------------------------------------------------------
class TestePersistencia(BaseTeste):
    def test_grava_em_todas_as_tabelas(self):
        r = self.submeter()
        self.assertEqual(r.status_code, 302)
        self.assertIn("/orcamento/1", r.headers["Location"])
        for tabela, esperado in (("cliente", 1), ("mudanca", 1), ("divisao", 1),
                                 ("objeto", 3), ("orcamento", 1)):
            self.assertEqual(self.contar(tabela), esperado, tabela)

    def test_flags_desmontagem_e_fragil(self):
        self.submeter()
        with self.bd() as ligacao:
            linhas = {l["descricao"]: l for l in ligacao.execute("SELECT * FROM objeto")}
        self.assertEqual((linhas["Sofá"]["necessita_desmontagem"], linhas["Sofá"]["fragil"]), (1, 0))
        self.assertEqual((linhas["Televisão"]["necessita_desmontagem"],
                          linhas["Televisão"]["fragil"]), (0, 1))
        self.assertEqual((linhas["Piano"]["necessita_desmontagem"], linhas["Piano"]["fragil"]), (0, 0))
        self.assertEqual(linhas["Sofá"]["quantidade"], 2)

    def test_valores_gravados(self):
        self.submeter()
        with self.bd() as ligacao:
            o = ligacao.execute("SELECT * FROM orcamento").fetchone()
        self.assertEqual(o["tempo_estimado"], 105)
        self.assertEqual(Decimal(o["preco_hora"]), Decimal("45.00"))
        self.assertEqual(Decimal(o["subtotal"]), Decimal("78.75"))
        self.assertEqual(Decimal(o["taxa_iva"]), Decimal("0.23"))
        self.assertEqual(Decimal(o["valor_iva"]), Decimal("18.11"))
        self.assertEqual(Decimal(o["total"]), Decimal("96.86"))
        self.assertEqual(o["estado"], "Pendente")
        self.assertRegex(o["numero_orcamento"], r"^ORC-\d{4}-00001$")

    def test_resumo_com_todos_os_dados(self):
        r = self.submeter()
        html = self.cliente.get(r.headers["Location"]).get_data(as_text=True)
        for texto in ("Ana Silva", "ana.silva@exemplo.pt", "912 345 678",
                      "Rua das Flores 10", "Avenida da Liberdade 200",
                      formatar_data_pt(AMANHA), "Sala", "Sofá", "Televisão", "Piano",
                      "desmontagem", "frágil", f"1{NBSP}h 45{NBSP}min",
                      f"45,00{NBSP}€", f"78,75{NBSP}€", f"18,11{NBSP}€", f"96,86{NBSP}€",
                      "Pendente", "ORC-"):
            self.assertIn(texto, html, texto)

    def test_mensagem_de_confirmacao(self):
        r = self.cliente.post("/orcamento", data=dados_validos(), follow_redirects=True)
        html = r.get_data(as_text=True)
        self.assertIn("Pedido registado com sucesso", html)
        self.assertIn("o preço final será confirmado pela empresa", html)

    def test_numeros_de_orcamento_unicos(self):
        for _ in range(3):
            self.submeter()
        with self.bd() as ligacao:
            numeros = [l[0] for l in ligacao.execute("SELECT numero_orcamento FROM orcamento")]
        self.assertEqual(len(numeros), 3)
        self.assertEqual(len(set(numeros)), 3)

    def test_dados_mantidos_ao_reiniciar(self):
        self.submeter()
        # Nova instância da aplicação com a mesma base de dados (= reiniciar).
        nova = create_app({"TESTING": True, "DATABASE": self.caminho_bd})
        self.assertEqual(self.contar("orcamento"), 1)
        r = nova.test_client().get("/orcamento/1")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Ana Silva", r.get_data(as_text=True))

    def test_erro_nao_grava_nada(self):
        self.submeter(email="mau")
        for tabela in ("cliente", "mudanca", "divisao", "objeto", "orcamento"):
            self.assertEqual(self.contar(tabela), 0, tabela)

    def test_rollback_em_caso_de_erro(self):
        """Se algo falhar a meio da gravação, nada fica gravado (transação única)."""
        from app import models
        from app.calculo import Estimativa
        estimativa_invalida = Estimativa(-1, Decimal("45"), Decimal("0"), Decimal("0.23"),
                                         Decimal("0"), Decimal("0"))  # viola CHECK
        dados = {k: v for k, v in dados_validos().items() if k != "inventario_json"}
        with self.app.app_context():
            with self.assertRaises(sqlite3.IntegrityError):
                models.criar_pedido(dados, INVENTARIO_VERIFICACAO, estimativa_invalida)
        for tabela in ("cliente", "mudanca", "divisao", "objeto", "orcamento"):
            self.assertEqual(self.contar(tabela), 0, tabela)

    def test_cascade_e_foreign_keys(self):
        self.submeter()
        with self.bd() as ligacao:
            ligacao.execute("PRAGMA foreign_keys = ON")
            ligacao.execute("DELETE FROM cliente")
        for tabela in ("mudanca", "divisao", "objeto", "orcamento"):
            self.assertEqual(self.contar(tabela), 0, tabela)


# ---------------------------------------------------------------------------
class TesteVariosOrcamentosPorCliente(BaseTeste):
    def test_clientes_reutilizados_pelo_email(self):
        self.submeter(email="ana.silva@exemplo.pt")
        self.submeter(email="ANA.Silva@Exemplo.PT", nome="Ana Maria Silva", telefone="933333333")
        self.submeter(email="outro@exemplo.pt", nome="Rui Costa")
        self.assertEqual(self.contar("cliente"), 2)
        self.assertEqual(self.contar("mudanca"), 3)
        self.assertEqual(self.contar("orcamento"), 3)
        with self.bd() as ligacao:
            ana = ligacao.execute(
                "SELECT * FROM cliente WHERE email = 'ana.silva@exemplo.pt'").fetchone()
        # Nome e telefone ficam com os dados mais recentes.
        self.assertEqual(ana["nome"], "Ana Maria Silva")
        self.assertEqual(ana["telefone"], "933333333")


# ---------------------------------------------------------------------------
class TesteEstimativa(BaseTeste):
    def test_resumo_tem_aviso_e_rotulos_estimado(self):
        r = self.submeter()
        html = self.cliente.get(r.headers["Location"]).get_data(as_text=True)
        self.assertIn("Isto é uma estimativa, não um preço fechado.", html)
        self.assertIn("só é válido depois de a empresa o confirmar", html)
        for rotulo in ("Tempo estimado", "Preço base estimado", "IVA estimado", "Total estimado"):
            self.assertIn(rotulo, html)
        self.assertIn("o tempo real e o preço podem ser diferentes".lower(), html.lower())


if __name__ == "__main__":
    unittest.main()
