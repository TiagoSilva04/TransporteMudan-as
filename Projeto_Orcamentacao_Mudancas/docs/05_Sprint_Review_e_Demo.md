# 05 — Sprint Review e demonstração técnica

## Guião preparado (12 minutos)

| Ordem | Demonstração | Tempo |
|---|---|---:|
| 1 | Sprint Goal, prioridades Must/Should e âmbito entregue | 2 min |
| 2 | Formulário, validação e inventário dinâmico por divisão | 3 min |
| 3 | Submeter pedido válido e explicar estimativa, referência e resumo | 2 min |
| 4 | Comparar o modelo as-built e executar `python -m unittest -v` | 3 min |
| 5 | Mostrar US01 parcial e backlog Sprint 3 rastreado a S0/S1 | 2 min |

## Ensaio técnico registado

Em 02-12-2026, foi executada a bateria do snapshot: 42/42 testes passaram. Isto comprova a execução automatizada e o percurso de teste, mas não comprova a realização de uma Sprint Review de equipa nem a presença de participantes.

## Checklist antes da Review real

- [ ] Confirmar responsável/apresentador e participantes.
- [ ] Iniciar com `Iniciar_Aplicacao.bat` e testar o browser no computador da apresentação.
- [ ] Preparar um pedido de demonstração sem dados pessoais reais.
- [ ] Executar os testes antes da sessão.
- [ ] Registar perguntas, feedback e decisões da equipa.

**Ata da Sprint Review:** pendente; não foi fornecido registo de reunião.

## Resultado do smoke test local

Foi usado o Flask test client em 02-12-2026: GET / e /orcamento = 200; POST inválido = 400; POST válido = 302 para o resumo; GET do resumo = 200. A saída está guardada em demo_smoke_log.txt. Este ensaio técnico não substitui uma Review com a equipa.

