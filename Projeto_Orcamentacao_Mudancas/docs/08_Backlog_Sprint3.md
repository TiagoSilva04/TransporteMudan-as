# 08 — Backlog proposto para o Sprint 3

O Sprint 3 deve fechar o projeto completo a partir da proposta do Sprint 0 e do plano do Sprint 1. Prioridades e critérios comerciais devem ser confirmados com o Product Owner antes de codificar.

| Ordem | Trabalho pendente / fonte | Resultado esperado | Critério de aceitação |
|---:|---|---|---|
| 1 | Completar US01 Must — S1: distância e serviços extra | Recolher/guardar distância e serviços; definir fórmula e preços aprovados pelo PO. | Dois testes demonstram o efeito de cada input no total; regras configuráveis e documentadas. |
| 2 | Resolver divergência do volume — modelo S1 / proposta S0 | PO decide se volumetria faz parte do produto final; se sim, definir unidade/fórmula e apresentar no resumo. | Decisão registada; se aceite, cálculo e testes reproduzíveis. |
| 3 | Área da empresa — proposta S0 | Consultar pedidos e atualizar estado, com proteção de acesso conforme decisão de segurança. | Utilizador autorizado lista/filtra pedidos e atualiza estado; testes de acesso e persistência. |
| 4 | Completar fluxo de gestão da versão final | Integrar /pedidos, estados e impressão/guarda em PDF, se mantidos na versão final. | Fluxos completos testados; estado e resumo coerentes; impressão legível. |
| 5 | Fechar plano S1 para US06/US07 | Rever feedback de inventário/responsividade; confirmar 404, já presente no snapshot. | Regressão em ecrãs acordados e rotas inexistentes; corrigir falhas. |
| 6 | Testes finais e documentação | Regressão cliente, gestão, cálculo, dados e instalação; atualizar README e as-built. | Suite passa; outra pessoa instala/arranca; manual corresponde à entrega. |
| 7 | Segurança e implantação | Definir autenticação/autorizações antes de expor a área da empresa. | Nenhuma rota administrativa pública sem controlo; configuração documentada. |

US02, US03 no âmbito implementado, US04, US05, a parte dinâmica/responsiva de US06 e US07 estão no snapshot S2. Não repetir trabalho; validar regressões e integrar com funcionalidades novas. US01 permanece parcial.

Este backlog é proposta rastreada dos documentos S0/S1 e do estado do código; equipa/PO devem aprovar prioridades e critérios no Sprint Planning.
