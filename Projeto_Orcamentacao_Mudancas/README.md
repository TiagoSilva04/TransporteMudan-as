# Sprint 2 — incremento intermédio

Esta pasta contém um snapshot autónomo do Sprint 2, separado do projeto completo. Implementa o fluxo principal do cliente com Flask: formulário, inventário por divisões, validação, cálculo de estimativa, persistência SQLite e resumo.

## Sprint Goal

Implementar o fluxo principal do pedido de orçamento, do inventário à persistência e ao resumo, com validação e testes funcionais, deixando as divergências ainda abertas e a gestão completa para o Sprint 3.

## Estado perante o Sprint 1

O backlog oficial S1 tem sete histórias: US01–US04 Must, US05–US06 Should e US07 Could. A rastreabilidade está em docs/01_Rastreabilidade_Sprint2.md.

- US02, US03 no âmbito implementado, US04 e US05 estão implementadas.
- US06 (inventário dinâmico e CSS responsivo) e US07 (404) também existem neste snapshot.
- US01 está parcial: não recolhe/calcula distância nem serviços extra.
- O desenho S1 previa distância/volume e uma tabela única; a implementação tem cinco tabelas normalizadas e estimativa por tempo de inventário. As diferenças estão em docs/02_Arquitetura_e_Dados_as_built.md.
- O plano S1 colocou refinamento de US06 e US07 no Sprint 3, embora US06 seja Should. A divergência de calendário está documentada.

## Sprint 3

docs/08_Backlog_Sprint3.md transporta o que falta dos Sprints 0/1 e da versão final: completar US01, decidir volume, criar área da empresa, integrar estados/impressão/PDF, testar e rever a segurança. Tarifas e regras comerciais carecem de aprovação do PO.

## Executar

Requer Python 3 e Internet na primeira instalação das dependências. No Windows, execute Iniciar_Aplicacao.bat; mantenha a janela aberta e aceda a http://127.0.0.1:5000.

Ou, numa PowerShell nesta pasta:

    python -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    python run.py

A base SQLite é criada em instance/mudancas.db e fica fora do controlo de versões.

## Testes

    python -m unittest -v

Última execução no snapshot: 42 testes, 42 passaram, 0 falharam. Ver docs/03_Resultado_Testes.md e docs/demo_smoke_log.txt.

## Estrutura

    app/       Flask, rotas, validação, cálculo, SQLite, templates e static
    config.py  valores provisórios de estimativa
    run.py     ponto de entrada
    tests/     unittest
    docs/      rastreabilidade S1/S2, as-built, testes, registos e backlog S3

## Cerimónias e evidência

04_Daily_Scrum.md contém entradas simuladas, identificadas como tal (o modelo S1 permite uma Daily simulada, mas a aceitação para S2 deve ser confirmada). 05_Sprint_Review_e_Demo.md regista guião e ensaio técnico; não afirma que ocorreu uma Review de equipa. 06_Retrospectiva.md é proposta de ações, não ata realizada.

Git está configurado apenas localmente nesta pasta, com histórico legível. Não há remoto GitHub configurado.
