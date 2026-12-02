# Sistema de Orçamentação de Transportes e Mudanças

Aplicação web para recolher pedidos de orçamento de mudanças. O cliente preenche os seus dados, indica os detalhes da mudança e cria um inventário por divisões. A aplicação valida a informação, calcula uma estimativa e apresenta um resumo do pedido.

## Funcionalidades

- Formulário de pedido de orçamento
- Inventário de objetos organizado por divisões
- Validação dos dados introduzidos
- Estimativa de tempo, preço base, IVA e valor total
- Guardar pedidos numa base de dados SQLite
- Consultar o resumo do pedido
- Testes automatizados das funcionalidades

Os valores usados nos cálculos são indicativos e configuráveis. Não constituem uma proposta comercial vinculativa.

## Tecnologias

- Python 3
- Flask
- SQLite
- HTML, CSS e JavaScript

## Requisitos

- Python 3 instalado
- Ligação à Internet na primeira instalação das dependências

## Instalação e execução

Na pasta que contém `run.py`, abre o PowerShell e executa:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python run.py
