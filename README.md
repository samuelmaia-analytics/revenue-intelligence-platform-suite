# Revenue Intelligence Suite

**Português** · [English](README.en.md)

[![CI](https://github.com/samuelmaia-analytics/revenue-intelligence-platform-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/samuelmaia-analytics/revenue-intelligence-platform-suite/actions/workflows/ci.yml)

A receita pode crescer enquanto clientes antigos param de comprar. Este projeto compara o que os mesmos clientes compraram em 12 meses e nos 12 anteriores, mostra quanto da receita vinha de quem não voltou e reúne tudo em um painel e uma API.

[Abrir a demonstração](https://revenue-intelligence-platform-suite.streamlit.app/), em inglês e com dados públicos de exemplo.

![Painel com a receita do último mês, a retenção dos mesmos clientes, a pontuação por regras e a recuperação simulada](assets/painel.png)

## Como funciona

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/diagrama-pt-claro-celular.svg">
  <source media="(max-width: 640px)" srcset="assets/diagrama-pt-celular.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrama-pt-claro.svg">
  <img src="assets/diagrama-pt.svg" alt="Diagrama com a base de varejo e a base de vendas em caminhos separados, até a conferência, o painel e a API" width="960">
</picture>

- **Retenção por cliente.** Quem comprou no período anterior forma a base. Clientes novos ficam fora da conta, e o resultado não tem teto.
- **Falha sempre visível.** O painel só mostra "Healthy" quando todas as checagens passam, mesmo que a nota geral seja alta.
- **Arquivo inválido não segue.** O CI para se um resultado não cumprir o contrato. Um indicador fora da meta é informado, sem parar o CI.

## O que aparece na demonstração

| Medida | Resultado em maio de 2005, último mês da base |
|---|---|
| Clientes que voltaram a comprar | 65 de 77 |
| Retenção de receita (NRR) | 99,9% |
| Receita anterior que vinha de quem não voltou | 19,6%, acima do limite de 10% |
| Situação das checagens | "Watch", porque uma delas falhou |

O NRR perto de 100% esconde a perda: quem ficou comprou mais e compensou quem saiu. Por isso os dois números aparecem juntos.

Para refazer os resultados, execute `python scripts/run_showcase_demo.py`.

## Como executar

Use Python 3.11.

```bash
pip install -e ".[dev]"
python scripts/run_showcase_demo.py
streamlit run apps/executive-dashboard/app.py
```

Para abrir a API:

```bash
uvicorn apps.executive_api.main:app
```

Para rodar os testes:

```bash
pytest
python scripts/validate_showcase_artifacts.py
```

## O que há no repositório

| Pasta | Conteúdo |
|---|---|
| `apps/` | Painel em Streamlit e API em FastAPI |
| `packages/common/` | Cálculo da retenção, checagens e contratos |
| `platform_connectors/` | Gravação em SQLite ou DuckDB |
| `modules/` | Cinco projetos de análise reunidos, um deles com dbt e scikit-learn |

## Limites

- As duas bases são públicas, do Kaggle, e não têm ligação entre si: [vendas de 2003 a 2005](https://www.kaggle.com/datasets/kyanyoga/sample-sales-data) e 350 clientes da base "E-commerce Customer Behavior".
- A pontuação por regras usa pesos fixos: 50% tempo sem comprar, 35% satisfação e 15% gasto. Ela ordena contatos e não prevê perda de receita.
- A recuperação exibida é uma simulação com o percentual escolhido na tela. Nenhum ganho foi medido.
- O modelo de churn é um exemplo técnico. As datas dos pedidos são simuladas, e por isso sua precisão não é divulgada.
- As vendas incluem pedidos cancelados, em espera e em disputa. Sem os cancelados, o NRR seria de 95,1%.

## Documentação

- [Arquitetura](docs/architecture.md)
- [Definição dos indicadores](docs/semantic-metric-layer.md)
- [Regras dos textos do painel](docs/insight-rules.md)
- [Contratos de dados](docs/data-contracts.md)
- [Privacidade e LGPD](docs/privacy-and-lgpd-policy.md)
- [Índice completo](docs/README.md)

## Licença

[CC BY-NC 4.0](LICENSE): uso não comercial, com atribuição. Módulos com arquivo `LICENSE` próprio seguem a licença indicada nele.

## Autor

**Samuel de Andrade Maia**, Analyst, Data Engineering na Avanade desde outubro de 2026. Este é um projeto pessoal. O código, os dados e os resultados não representam entregas da Avanade nem de seus clientes.

[LinkedIn](https://www.linkedin.com/in/samuelmaia-analytics/) · [Portfólio](https://www.samuelmaia-analytics.com.br/) · [Currículo em PDF](https://samuelmaia-analytics.github.io/samuelmaia-analytics/assets/Samuel_Maia_Curriculo.pdf)
