# 01 — Rastreabilidade oficial do Sprint 2

Este registo cruza o Product Backlog e o plano de Sprint 1 com o snapshot. As prioridades e IDs são os oficiais do documento Sprint 1.

| ID / prioridade | Requisito | Evidência | Estado |
|---|---|---|---|
| US01 — Must | Formulário com detalhes da mudança: divisões, inventário, distâncias e serviços extra, para estimativa em euros. | Formulário, inventário JS, validação e cálculo. | Parcial: cliente, moradas, data e inventário por divisão funcionam; distância não é calculada e serviços extra não estão no formulário. Passar o restante para S3, com regras de preço aprovadas pelo PO. |
| US02 — Must | Validar dados de entrada para apoiar cálculos precisos. | app/validacao.py e testes. | Implementada para os campos e inventário existentes. |
| US03 — Must | Consultar resumo detalhado do orçamento e itens. | orcamento_resumo.html, routes.py, models.py. | Implementada para tempo/preço atuais; o volume do desenho S1 não é calculado. |
| US04 — Must | Registar orçamentos em SQLite para manter histórico. | schema.sql, db.py, models.py. | Implementada em cinco tabelas relacionais e transação única. |
| US05 — Should | Testes automatizados da lógica e rotas. | tests/test_app.py. | 42 testes passaram no snapshot. |
| US06 — Should | Interface responsiva e dinâmica para adicionar/remover itens. | inventario.js e style.css. | Implementada; o refinamento previsto para S3 requer regressão visual. |
| US07 — Could | Página de erro 404 personalizada. | routes.py, 404.html e testes. | Implementada, embora o plano técnico S1 a previsse para S3. |

## Decisões de âmbito

US01 é parcial. Não foram inventadas tarifas de quilómetro ou serviços extra porque S0/S1 não definem valores nem fórmula. A divergência está explícita e segue para S3.

O plano S1 contém uma inconsistência: US06 tem prioridade Should, mas as tarefas de refinamento estão atribuídas ao Sprint 3. Neste snapshot a interação dinâmica e os estilos responsivos já existem; fica para S3 validar/refinar e concluir integração.
