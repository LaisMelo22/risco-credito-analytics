# Análise de Risco de Crédito e Data Mart (Credit Risk Analytics)

Projeto aplicado de estruturação de dados e análise de inadimplência desenvolvido em Python, SQL (SQLite) e Power BI. O objetivo foi transformar uma base bruta com inconsistências (nulos, duplicidades e outliers) em uma camada analítica padronizada para apoiar decisões comerciais e de política de crédito.

*Nota: os dados utilizados neste repositório são sintéticos, gerados via script em Python para demonstrar o pipeline ponta a ponta de engenharia e análise de risco.*

## Painel Interativo (Power BI)

### Visão Geral da Carteira
![Dashboard Visão Geral](assets/dashboard_visao_geral.png)

### Filtro Dinâmico por Produto (ex.: Educação)
![Dashboard Filtro Educação](assets/dashboard_filtro_educacao.png)

### Execução do Pipeline no Terminal
![Pipeline no VS Code](assets/pipeline_terminal.png)

## Estrutura do Repositório

* `01-ingestao_saneamento.py`: gera a base bruta simulada (`credito_bruto.csv`), remove duplicidades, sinaliza outliers sem apagar registros e imputa nulos usando a mediana por produto.
* `02-camada_analitica_risco.sql`: cria a view `vw_dm_risco_credito` com faixas de idade, renda, comprometimento de renda e flag de inadimplência.
* `02-carregar_sqlite.py`: carrega os dados tratados no banco local (`risco_credito.db`), executa o script SQL, exibe o resumo de risco no terminal e exporta `dm_risco_credito.csv` para consumo no Power BI.
* `credito_bruto.csv`: base inicial gerada com valores nulos, duplicados e outliers.
* `credito_tratado.csv`: base saneada pronta para carga no SQLite.
* `dm_risco_credito.csv`: saída final da camada analítica conectada ao Power BI.
* `assets/`: capturas de tela do dashboard e da execução no terminal.
* `.gitignore`: ignora o banco local (`*.db`), cache do Python e configurações do VS Code.

## Como Executar

1. Instale as dependências:
   ```bash
   pip install pandas numpy