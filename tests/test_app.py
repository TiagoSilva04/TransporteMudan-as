"""Testes da Fase 1. Executar com:  python -m unittest -v"""
import json
import os
import sqlite3
import tempfile
import unittest
from datetime import date, timedelta
from decimal import Decimal

from app import create_app
from app.calculo import calcular_orcamento

INVENTARIO = [
    {"nome": "Sala", "objetos": [
        {"descricao": "Sofá", "quantidade": 2, "necessita_desmontagem": True, "fragil": False},
        {"descricao": "Televisão", "quantidade": 1, "necessita_desmontagem": False, "fragil": True},
    ]},
    {"nome": "Escritório", "objetos": [
        {"descricao": "Piano", "quantidade": 1, "necessita_desmontagem": False, "fragil": False},
    ]},
]


def pedido(**extra):
    dados = {
        "nome": "Ana Silva", "email": "ana@exemplo.pt", "telefone": "912 345 678",
        "morada_origem": "Rua A 10, Porto", "morada_destino": "Rua B 20, Braga",
        "data_pretendida": (date.today() + timedelta(days=10)).isoformat(),
        "inventario": json.dumps(INVENTARIO),
    }
    dados.update(extra)
    return dados


class TesteBase(unittest.TestCase):
    def setUp(self):
        fd, self.caminho = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        self.app = create_app({"DATABASE": self.caminho, "TESTING": True})
        self.client = self.app.test_client()

    def tearDown(self):
        os.remove(self.caminho)

    def consulta(self, sql, args=()):
        con = sqlite3.connect(self.caminho)
        try:
            return con.execute(sql, args).fetchall()
        finally:
            con.close()


class TestPaginas(TesteBase):
    def test_pagina_inicial(self):
        r = self.client.get("/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Pedir orçamento", r.get_data(as_text=True))

    def test_formulario(self):
        self.assertEqual(self.client.get("/orcamento").status_code, 200)

    def test_orcamento_inexistente(self):
        self.assertEqual(self.client.get("/orcamento/999").status_code, 404)


class TestValidacao(TesteBase):
    def test_campos_vazios(self):
        r = self.client.post("/orcamento", data={})
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self.consulta("SELECT COUNT(*) FROM orcamento")[0][0], 0)

    def test_email_invalido(self):
        r = self.client.post("/orcamento", data=pedido(email="sem-arroba"))
        self.assertEqual(r.status_code, 400)
        self.assertIn("email válido", r.get_data(as_text=True))

    def test_data_no_passado(self):
        r = self.client.post("/orcamento", data=pedido(
            data_pretendida=(date.today() - timedelta(days=1)).isoformat()))
        self.assertEqual(r.status_code, 400)

    def test_inventario_vazio(self):
        r = self.client.post("/orcamento", data=pedido(inventario="[]"))
        self.assertEqual(r.status_code, 400)

    def test_divisao_sem_objetos(self):
        inv = json.dumps([{"nome": "Sala", "objetos": []}])
        self.assertEqual(self.client.post("/orcamento", data=pedido(inventario=inv)).status_code, 400)

    def test_quantidade_invalida(self):
        inv = json.dumps([{"nome": "Sala", "objetos": [{"descricao": "Sofá", "quantidade": 0}]}])
        self.assertEqual(self.client.post("/orcamento", data=pedido(inventario=inv)).status_code, 400)

    def test_json_invalido(self):
        self.assertEqual(self.client.post("/orcamento", data=pedido(inventario="{lixo")).status_code, 400)

    def test_dados_preservados_apos_erro(self):
        r = self.client.post("/orcamento", data=pedido(email="x"))
        html = r.get_data(as_text=True)
        self.assertIn("Ana Silva", html)
        self.assertIn("Rua A 10, Porto", html)


class TestCalculo(TesteBase):
    def test_valores(self):
        # Sofá 2×(25+15)=80 · Televisão frágil 10+5=15 · Piano (fora do catálogo) 10 → 105 min
        with self.app.app_context():
            inv = json.loads(json.dumps(INVENTARIO))
            c = calcular_orcamento(inv, self.app.config)
        self.assertEqual(c["tempo_estimado"], 105)
        self.assertEqual(c["subtotal"], Decimal("78.75"))   # 105/60 × 45
        self.assertEqual(c["valor_iva"], Decimal("18.11"))  # 78.75 × 0.23
        self.assertEqual(c["total"], Decimal("96.86"))


class TestPersistencia(TesteBase):
    def test_pedido_guardado_e_resumo(self):
        r = self.client.post("/orcamento", data=pedido(), follow_redirects=True)
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        for esperado in ("ORC-", "Ana Silva", "Rua A 10, Porto", "Rua B 20, Braga",
                         "Sala", "Escritório", "2× Sofá", "1 h 45 min",
                         "45,00 €", "78,75 €", "18,11 €", "96,86 €", "registado com sucesso"):
            self.assertIn(esperado, html)

        self.assertEqual(self.consulta("SELECT COUNT(*) FROM cliente")[0][0], 1)
        self.assertEqual(self.consulta("SELECT COUNT(*) FROM divisao")[0][0], 2)
        self.assertEqual(self.consulta("SELECT COUNT(*) FROM objeto")[0][0], 3)
        linha = self.consulta("SELECT tempo_estimado, subtotal, valor_iva, total, estado FROM orcamento")[0]
        self.assertEqual(linha, (105, 78.75, 18.11, 96.86, "Pendente"))
        sofa = self.consulta("SELECT necessita_desmontagem, fragil FROM objeto WHERE descricao='Sofá'")[0]
        tv = self.consulta("SELECT necessita_desmontagem, fragil FROM objeto WHERE descricao='Televisão'")[0]
        self.assertEqual(sofa, (1, 0))
        self.assertEqual(tv, (0, 1))

    def test_numeros_unicos(self):
        for _ in range(3):
            self.client.post("/orcamento", data=pedido())
        numeros = [n for (n,) in self.consulta("SELECT numero_orcamento FROM orcamento")]
        self.assertEqual(len(numeros), 3)
        self.assertEqual(len(set(numeros)), 3)
        self.assertTrue(all(n.startswith("ORC-") for n in numeros))

    def test_cliente_com_varias_mudancas_e_orcamentos(self):
        self.client.post("/orcamento", data=pedido(morada_destino="Rua B 20, Braga"))
        self.client.post("/orcamento", data=pedido(email="ANA@exemplo.pt", morada_destino="Rua C 5, Faro"))
        self.client.post("/orcamento", data=pedido(email="outro@exemplo.pt"))
        self.assertEqual(self.consulta("SELECT COUNT(*) FROM cliente")[0][0], 2)
        self.assertEqual(self.consulta("SELECT COUNT(*) FROM mudanca")[0][0], 3)
        self.assertEqual(self.consulta("SELECT COUNT(*) FROM orcamento")[0][0], 3)
        por_cliente = self.consulta(
            "SELECT COUNT(*) FROM mudanca GROUP BY id_cliente ORDER BY 1 DESC")
        self.assertEqual([n for (n,) in por_cliente], [2, 1])

    def test_dados_permanentes(self):
        self.client.post("/orcamento", data=pedido())
        outra = create_app({"DATABASE": self.caminho, "TESTING": True}).test_client()
        self.assertEqual(outra.get("/orcamento/1").status_code, 200)


if __name__ == "__main__":
    unittest.main()
