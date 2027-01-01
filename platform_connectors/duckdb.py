from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from .base import TELEMETRY_COLUMNS, TelemetryConnector, build_telemetry_rows, latest_kpis

try:
    import duckdb
except ModuleNotFoundError:  # pragma: no cover - optional runtime dependency
    duckdb = None


TELEMETRY_TABLE_SQL = """
CREATE TABLE revenue_telemetry (
    month VARCHAR PRIMARY KEY,
    revenue_usd DOUBLE NOT NULL,
    nrr DOUBLE,
    gross_churn DOUBLE,
    source_system VARCHAR NOT NULL,
    ingested_at VARCHAR NOT NULL
);
"""


class DuckDBTelemetryConnector(TelemetryConnector):
    """DuckDB-backed telemetry connector used as enterprise-like mock."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def fetch_monthly_revenue_telemetry(self) -> pd.DataFrame:
        if duckdb is None:
            raise ModuleNotFoundError("duckdb is required for DuckDBTelemetryConnector")
        if not self.db_path.exists():
            return pd.DataFrame(columns=TELEMETRY_COLUMNS)
        with duckdb.connect(str(self.db_path)) as conn:
            return conn.sql(
                """
                SELECT month, revenue_usd, nrr, gross_churn, source_system, ingested_at
                FROM revenue_telemetry
                ORDER BY month
                """
            ).df()

    def fetch_latest_kpis(self) -> dict[str, Any]:
        return latest_kpis(self.fetch_monthly_revenue_telemetry())


def seed_demo_telemetry_duckdb(db_path: Path, monthly_revenue: pd.DataFrame) -> None:
    if duckdb is None:
        raise ModuleNotFoundError("duckdb is required for seed_demo_telemetry_duckdb")
    db_path.parent.mkdir(parents=True, exist_ok=True)

    rows = build_telemetry_rows(monthly_revenue)
    with duckdb.connect(str(db_path)) as conn:
        # The table is rebuilt from the sample data on every run.
        conn.execute("DROP TABLE IF EXISTS revenue_telemetry")
        conn.execute(TELEMETRY_TABLE_SQL)
        conn.register("rows_df", rows)
        conn.execute("INSERT INTO revenue_telemetry SELECT * FROM rows_df")
