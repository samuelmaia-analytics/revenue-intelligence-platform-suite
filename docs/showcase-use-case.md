# Showcase Use Case

## Official Use Case

Reduce revenue churn in B2B customers by prioritizing retention actions with financial impact.

## Target User

- Revenue Lead
- Retention Ops
- CRM/CSM managers

## Decision Questions

1. Which customers should be contacted first, according to the rules?
2. Which action should be executed first for each risk cluster?
3. How does the simulated recovery change under each uplift percentage?

## Inputs

- Sales transactions from `modules/analise-vendas-python/dados_processados/vendas_simples.csv`
- Customer behavior from `modules/revenue-intelligence/data/raw/E-commerce Customer Behavior - Sheet1.csv`

The two datasets are public samples and are not linked to each other.

## Outputs

- Executive KPI board with revenue, NRR, lost-customer revenue and the rule-based score.
- Top retention priorities with simulated recovery per account.
- Weekly leadership action plan.

## Success Criteria

- Leadership can identify top-risk accounts in under 5 minutes.
- Action list is prioritized by financial impact, not only by model score.
- Scenario controls (uplift/budget) produce transparent ROI assumptions.
