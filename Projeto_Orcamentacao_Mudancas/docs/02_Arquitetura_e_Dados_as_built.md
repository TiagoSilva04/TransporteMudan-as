# 02 — Arquitetura, dados e contrato as built

Comparação feita com o modelo de dados, arquitetura e contrato do Modelo_Entregaveis_Sprint_1_Plano.docx.

## Arquitetura

**Desenhado (S1):** aplicação web Flask com HTML/CSS/JavaScript/Jinja, módulos Python para rotas, validação, cálculo e modelos, e SQLite.  
**Implementado:** mantém essas tecnologias e separação modular. Jinja renderiza páginas no servidor; JavaScript gere o inventário; a validação autoritativa corre no servidor. Não existe API REST; a interface usa formulários HTML e rotas Flask.

## Modelo de dados

**Desenhado (S1):** tabela Orcamento com moradas, distância, volume, preço total e detalhes dos itens em JSON.  
**Implementado (S2):** esquema normalizado com cliente, mudanca, divisao, objeto e orcamento; chaves estrangeiras, restrições e gravação do pedido numa única transação. O email identifica clientes reutilizáveis.

**Justificação:** o esquema relacional permite guardar e consultar separadamente cliente, mudança e inventário, assegurando integridade referencial e rollback testado. A divergência fica explícita para validação do PO.

## Divergências funcionais

- distancia_km não é persistida nem usada no cálculo.
- volume_m3 não é calculado ou guardado; o sistema estima tempo a partir dos objetos.
- Serviços extra não são recolhidos nem tarifados.
- Preço/hora, IVA, tempos e catálogo em config.py são provisórios.
- Sprint 0 propõe consulta/atualização de pedidos numa área da empresa; a área não existe neste snapshot S2.

Estas divergências seguem para docs/08_Backlog_Sprint3.md. Nenhum valor comercial foi inventado.

## Contrato de rotas

Os caminhos principais de S1 mantêm-se. O corpo real do POST evoluiu:

| Rota prevista em S1 | Implementação real | Parâmetros / resposta |
|---|---|---|
| GET / | Igual | Página inicial, 200 |
| GET /orcamento | Igual | Formulário, 200 |
| POST /orcamento | Igual | nome, email, telefone, morada_origem, morada_destino, data_pretendida, inventario_json; inválido 400, válido 302 para resumo |
| GET /orcamento/<id> | Igual | Resumo 200; inexistente 404 |

O exemplo S1 mencionava origem, destino, distância e itens; S2 envia campos de cliente/mudança e inventário JSON, sem distância nem extras. API REST: não aplicável; contrato HTML/Flask registado acima.

Ver backlog de S3 para completar US01, decidir volumetria, criar área da empresa, testar regressão visual e fechar documentação.
