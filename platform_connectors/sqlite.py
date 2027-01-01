from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

import pandas as pd

from .base import TELEMETRY_COLUMNS, TelemetryConnector, build_telemetry_rows, latest_kpis


TELEMETRY_TABLE_SQL = """
CREATE TABLE revenue_telemetry (
    month TEXT PRIMARY KEY,
    revenue_usd REAL NOT NULL,
    nrr REAL,
    gross_churn REAL,
    source_system TEXT NOT NULL,
    ingested_at TEXT NOT NULL
);
"""


class SQLiteTelemetryConnector(TelemetryConnector):
    """SQLite-backed telemetry connector used as enterprise-like mock."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def fetch_monthly_revenue_telemetry(self) -> pd.DataFrame:
        if not self.db_path.exists():
            return pd.DataFrame(columns=TELEMETRY_COLUMNS)
        with sqlite3.connect(self.db_path) as conn:
            return pd.read_sql_query(
                """
                SELECT month, revenue_usd, nrr, gross_churn, source_system, ingested_at
                FROM revenue_telemetry
                ORDER BY month
                """,
                conn,
            )

    def fetch_latest_kpis(self) -> dict[str, Any]:
        return latest_kpis(self.fetch_monthly_revenue_telemetry())


def seed_demo_telemetry(db_path: Path, monthly_revenue: pd.DataFrame) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)

    rows = build_telemetry_rows(monthly_revenue)
    with sqlite3.connect(db_path) as conn:
        # The table is rebuilt from the sample data on every run.
        conn.execute("DROP TABLE IF EXISTS revenue_telemetry")
        conn.execute(TELEMETRY_TABLE_SQL)
        rows.to_sql("revenue_telemetry", conn, if_exists="append", index=False)
