# Revenue Intelligence Suite

[Português](README.md) · **English**

[![CI](https://github.com/samuelmaia-analytics/revenue-intelligence-platform-suite/actions/workflows/ci.yml/badge.svg)](https://github.com/samuelmaia-analytics/revenue-intelligence-platform-suite/actions/workflows/ci.yml)

Revenue can grow while long-standing customers stop buying. This project compares what the same customers bought in 12 months and in the 12 months before, shows how much revenue came from those who did not return, and brings the results together in a dashboard and an API.

[Open the demo](https://revenue-intelligence-platform-suite.streamlit.app/), which uses public sample data.

![Dashboard with the latest month's revenue, same-customer retention, the rule-based score and the simulated recovery](assets/painel.png)

## How it works

<picture>
  <source media="(max-width: 640px) and (prefers-color-scheme: light)" srcset="assets/diagrama-en-claro-celular.svg">
  <source media="(max-width: 640px)" srcset="assets/diagrama-en-celular.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/diagrama-en-claro.svg">
  <img src="assets/diagrama-en.svg" alt="Diagram with the retail dataset and the sales dataset on separate paths, leading to the checks, the dashboard and the API" width="960">
</picture>

- **Retention by customer.** Customers who bought in the previous period form the base. New customers are left out, and the result is not capped.
- **Failures stay visible.** The dashboard only shows "Healthy" when every check passes, even if the overall score is high.
- **Invalid files stop the run.** CI stops if a result breaks its contract. A metric outside its target is reported without stopping CI.

## What the demo shows

| Measure | Result in May 2005, the last month in the data |
|---|---|
| Customers who bought again | 65 of 77 |
| Net revenue retention (NRR) | 99.9% |
| Previous revenue from customers who did not return | 19.6%, above the 10% limit |
| Check status | "Watch", because one check failed |

An NRR close to 100% hides the loss: customers who stayed bought more and made up for those who left. That is why both numbers appear together.

To reproduce the results, run `python scripts/run_showcase_demo.py`.

## How to run

Use Python 3.11.

```bash
pip install -e ".[dev]"
python scripts/run_showcase_demo.py
streamlit run apps/executive-dashboard/app.py
```

To start the API:

```bash
uvicorn apps.executive_api.main:app
```

To run the tests:

```bash
pytest
python scripts/validate_showcase_artifacts.py
```

## What is in the repository

| Folder | Contents |
|---|---|
| `apps/` | Streamlit dashboard and FastAPI service |
| `packages/common/` | Retention calculation, checks and contracts |
| `platform_connectors/` | Storage in SQLite or DuckDB |
| `modules/` | Five analytics projects brought together, one of them with dbt and scikit-learn |

## Limits

- Both datasets are public, from Kaggle, and are not linked: [sales from 2003 to 2005](https://www.kaggle.com/datasets/kyanyoga/sample-sales-data) and 350 customers from "E-commerce Customer Behavior".
- The rule-based score uses fixed weights: 50% time since last purchase, 35% satisfaction and 15% spend. It ranks contacts and does not predict revenue loss.
- The recovery shown is a simulation based on the percentage chosen on screen. No gain was measured.
- The churn model is a technical example. Its order dates are simulated, so its accuracy is not reported.
- Sales include cancelled, on-hold and disputed orders. Without the cancelled ones, NRR would be 95.1%.

## Documentation

- [Architecture](docs/architecture.md)
- [Metric definitions](docs/semantic-metric-layer.md)
- [Rules behind the dashboard texts](docs/insight-rules.md)
- [Data contracts](docs/data-contracts.md)
- [Privacy and LGPD](docs/privacy-and-lgpd-policy.md)
- [Full index](docs/README.md)

## License

[CC BY-NC 4.0](LICENSE): non-commercial use with attribution. Modules with their own `LICENSE` file follow that license.

## Author

**Samuel de Andrade Maia**, Analyst, Data Engineering at Avanade since October 2026. This is a personal project. The code, data and results do not represent work delivered by Avanade or for its clients.

[LinkedIn](https://www.linkedin.com/in/samuelmaia-analytics/) · [Portfolio](https://www.samuelmaia-analytics.com.br/en.html) · [Résumé (PDF, in Portuguese)](https://samuelmaia-analytics.github.io/samuelmaia-analytics/assets/Samuel_Maia_Curriculo.pdf)
