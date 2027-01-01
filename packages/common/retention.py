"""Customer retention measured on the same customers, year over year."""

from __future__ import annotations

import pandas as pd

WINDOW_MONTHS = 12

RETENTION_COLUMNS = ["nrr", "grr", "gross_churn", "base_customers", "returning_customers"]


def build_customer_retention(orders: pd.DataFrame) -> pd.DataFrame:
    """Compare each customer's latest 12 months with their previous 12 months.

    The base is every customer with revenue in the previous window; customers who only
    bought in the latest window are left out. Months without two full windows stay empty.

    - nrr: latest revenue of the base / previous revenue of the base
    - grr: same ratio, capping each customer at their previous revenue
    - gross_churn: share of previous revenue from customers with no revenue in the latest window
    """
    columns = ["month", *RETENTION_COLUMNS]
    frame = orders[["CUSTOMERNAME", "ORDERDATE", "SALES"]].dropna()
    if frame.empty:
        return pd.DataFrame(columns=columns)

    frame = frame.assign(month=pd.to_datetime(frame["ORDERDATE"]).dt.to_period("M"))
    months = pd.period_range(frame["month"].min(), frame["month"].max(), freq="M")
    revenue = (
        frame.groupby(["CUSTOMERNAME", "month"])["SALES"]
        .sum()
        .unstack(fill_value=0.0)
        .reindex(columns=months, fill_value=0.0)
    )

    rows = []
    for end, month in enumerate(months, start=1):
        row = {"month": str(month), **dict.fromkeys(RETENTION_COLUMNS, float("nan"))}
        start = end - 2 * WINDOW_MONTHS
        if start >= 0:
            previous = revenue.iloc[:, start : end - WINDOW_MONTHS].sum(axis=1)
            latest = revenue.iloc[:, end - WINDOW_MONTHS : end].sum(axis=1)
            previous = previous[previous > 0]
            latest = latest[previous.index]
            base = previous.sum()
            if base > 0:
                row.update(
                    nrr=latest.sum() / base,
                    grr=latest.clip(upper=previous).sum() / base,
                    gross_churn=previous[latest <= 0].sum() / base,
                    base_customers=len(previous),
                    returning_customers=int((latest > 0).sum()),
                )
        rows.append(row)
    return pd.DataFrame(rows, columns=columns)


def build_monthly_telemetry(orders: pd.DataFrame) -> pd.DataFrame:
    """Monthly revenue (`month`, `SALES`) with the retention measured up to each month."""
    frame = orders.dropna(subset=["ORDERDATE"])
    month = pd.to_datetime(frame["ORDERDATE"]).dt.to_period("M").astype(str).rename("month")
    monthly = frame.groupby(month)["SALES"].sum().reset_index()
    return monthly.merge(build_customer_retention(orders), on="month", how="left")


def format_ratio(value: float | None) -> str:
    return "n/a" if value is None or pd.isna(value) else f"{value:.1%}"
