from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd

TELEMETRY_SOURCE = "sample-sales-csv"
TELEMETRY_COLUMNS = ["month", "revenue_usd", "nrr", "gross_churn", "source_system", "ingested_at"]


def build_telemetry_rows(monthly_revenue: pd.DataFrame) -> pd.DataFrame:
    """Shape monthly revenue for storage. Retention stays empty when it was not measured."""
    rows = monthly_revenue.rename(columns={"SALES": "revenue_usd"}).copy()
    for column in ("nrr", "gross_churn"):
        if column not in rows:
            rows[column] = float("nan")
    rows["source_system"] = TELEMETRY_SOURCE
    rows["ingested_at"] = pd.Timestamp.now(tz="UTC").isoformat()
    return rows.reindex(columns=TELEMETRY_COLUMNS)


def latest_kpis(telemetry: pd.DataFrame) -> dict[str, Any]:
    if telemetry.empty:
        return {
            "latest_month": None,
            "latest_revenue_usd": 0.0,
            "nrr_latest": None,
            "gross_churn_latest": None,
            "source_system": TELEMETRY_SOURCE,
        }
    latest = telemetry.iloc[-1]
    return {
        "latest_month": str(latest["month"]),
        "latest_revenue_usd": float(latest["revenue_usd"]),
        "nrr_latest": None if pd.isna(latest["nrr"]) else float(latest["nrr"]),
        "gross_churn_latest": (
            None if pd.isna(latest["gross_churn"]) else float(latest["gross_churn"])
        ),
        "source_system": str(latest["source_system"]),
    }


class TelemetryConnector(ABC):
    """Standard connector interface for enterprise telemetry sources."""

    @abstractmethod
    def fetch_monthly_revenue_telemetry(self) -> pd.DataFrame:
        """Return monthly revenue telemetry with NRR and churn metrics."""

    @abstractmethod
    def fetch_latest_kpis(self) -> dict[str, Any]:
        """Return a latest KPI snapshot for executive consumption."""
