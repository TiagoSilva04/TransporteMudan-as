# 03 — Resultado dos testes

## Execução registada

- Data: 02-12-2026
- Comando: `python -m unittest -v`
- Ambiente: Windows; Python 3.14.5 do ambiente virtual do projeto completo, usado apenas como runtime de teste; Flask disponível.
- Resultado: **42 testes executados; 42 passaram; 0 falharam; 2,635 segundos.**
- Resultado do processo: `OK`.

A saída detalhada está guardada em docs/run_test_log.txt. O conjunto está em `tests/test_app.py` e cobre cálculo, páginas/rotas, validação, persistência SQLite, transações, formatação e reutilização do cliente.

## Casos representativos

| ID | Caso | Resultado esperado | Resultado observado |
|---|---|---|---|
| T01 | Submeter campos ou inventário inválidos | HTTP 400, erros apresentados, sem escrita parcial | Passou |
| T02 | 2 sofás com desmontagem + TV frágil + piano | 105 min; base 78,75 €; IVA 18,11 €; total 96,86 € | Passou |
| T03 | Pedido válido | Persistência transacional, referência única e resumo acessível | Passou |

Os valores são estimativas produzidas pela configuração atual, não uma proposta comercial validada.

A demonstração de rotas pelo Flask test client também foi executada. Ver demo_smoke_log.txt.


Registo completo da última execução: run_test_log.txt.
