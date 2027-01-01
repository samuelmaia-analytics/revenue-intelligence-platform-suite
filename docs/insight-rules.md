# Executive Insight Rules

The texts in the executive insights come from fixed rules. The platform does not call a language model.

## How it works
- `packages/common/executive.py` compares validated metrics with the limits in the client profile
- each limit that is crossed adds one insight with its measured value and the limit
- the result is saved to `reports/showcase/executive_insights.json`, with the limits used and `llm_enabled: false`

## Rules
- only metrics that pass the contracts can feed an insight
- a metric that was not evaluated does not generate an insight
- recommendations are fixed texts linked to each rule, not predictions
