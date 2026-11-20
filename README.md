# Sistema Web de Orçamentação de Transportes e Mudanças — Fase 1

Primeira versão funcional (projeto académico): o cliente indica os seus dados, a mudança e um
inventário por divisões; o sistema estima o tempo, calcula preço base, IVA e total **estimados** (valores indicativos, não vinculativos), guarda tudo
em SQLite e apresenta o resumo.

**Tecnologias:** Python 3, Flask, Jinja2, SQLite, HTML5, CSS3 e JavaScript simples.

## Instalação e execução

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Abra http://127.0.0.1:5000. A base de dados `instance/mudancas.db` é criada automaticamente
no primeiro arranque (também com `flask --app run init-db`).

## Testes

```bash
python -m unittest -v
```

Cobrem: páginas, validação, inventário, cálculo de tempo/preço/IVA/total, gravação na base de
dados, unicidade do número de orçamento e apresentação do resumo.

## Estrutura

```
config.py            Configuração e parâmetros PROVISÓRIOS de cálculo
run.py               Ponto de entrada
app/__init__.py      Fábrica da aplicação e filtros Jinja
app/db.py            Ligação SQLite e criação das tabelas
app/schema.sql       Tabelas CLIENTE, MUDANCA, DIVISAO, OBJETO, ORCAMENTO
app/models.py        Inserção e consulta de dados
app/calculo.py       Lógica de cálculo (independente de Flask)
app/validacao.py     Validação dos formulários
app/routes.py        Rotas
app/templates/       Páginas HTML (Jinja2)
app/static/          CSS e JavaScript (inventário dinâmico)
tests/               Testes automáticos
```

## Relações da base de dados

`CLIENTE 1—N MUDANCA 1—N ORCAMENTO` e `MUDANCA 1—N DIVISAO 1—N OBJETO`. Um cliente (identificado
pelo email) pode ter várias mudanças, e cada mudança pode ter vários orçamentos.

## Rotas

| Método | Rota                | Função                                  |
|--------|---------------------|-----------------------------------------|
| GET    | `/`                 | Página inicial                          |
| GET    | `/orcamento`        | Formulário de pedido                    |
| POST   | `/orcamento`        | Valida, calcula, guarda e redireciona   |
| GET    | `/orcamento/<id>`   | Resumo do orçamento                     |

## Cálculo

```
tempo = Σ quantidade × (tempo base + desmontagem + fragilidade)   [minutos]
preço base = tempo/60 × preço por hora
IVA = preço base × taxa de IVA
total = preço base + IVA
```

Todos os valores estão em `config.py` e são **provisórios**: preço/hora 45 €, IVA 23 %,
desmontagem +15 min, frágil +5 min, 10 min para objetos fora do catálogo e a tabela de tempos
por objeto. O `tempo_estimado` é guardado em minutos.

## Preparado para os próximos sprints

Parâmetros isolados em `config.py` (passam facilmente para a BD/área administrativa), campo
`estado` já existente em `orcamento`, lógica de cálculo e validação em módulos próprios, e
rotas num *blueprint* que aceita novos módulos (admin, autenticação) sem reestruturar.

## Declaração de utilização de IA

O ChatGPT/Codex foi utilizado como ferramenta de apoio durante a implementação e a preparação da
documentação. As sugestões foram analisadas e adaptadas pelo estudante, que mantém a
responsabilidade pelas decisões e pelo conteúdo final do projeto.
