from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest

from common.retention import build_customer_retention, build_monthly_telemetry
from platform_connectors import (
    DuckDBTelemetryConnector,
    SQLiteTelemetryConnector,
    seed_demo_telemetry,
    seed_demo_telemetry_duckdb,
)

SALES_PATH = (
    Path(__file__).resolve().parents[1]
    / "modules/analise-vendas-python/dados_processados/vendas_simples.csv"
)


def _orders(rows: list[tuple[str, str, float]]) -> pd.DataFrame:
    frame = pd.DataFrame(rows, columns=["ORDERDATE", "CUSTOMERNAME", "SALES"])
    frame["ORDERDATE"] = pd.to_datetime(frame["ORDERDATE"])
    return frame


def _two_years() -> pd.DataFrame:
    return _orders(
        [
            ("2023-01-10", "Grew", 100.0),
            ("2023-02-10", "Shrank", 100.0),
            ("2023-03-10", "Left", 200.0),
            ("2024-01-10", "Grew", 150.0),
            ("2024-02-10", "Shrank", 50.0),
            ("2024-12-10", "New", 1000.0),
        ]
    )


def test_retention_follows_the_same_customers_across_years() -> None:
    latest = build_customer_retention(_two_years()).iloc[-1]

    assert latest["month"] == "2024-12"
    assert latest["nrr"] == pytest.approx(200 / 400)  # o cliente novo fica fora
    assert latest["grr"] == pytest.approx((100 + 50) / 400)
    assert latest["gross_churn"] == pytest.approx(200 / 400)
    assert (latest["base_customers"], latest["returning_customers"]) == (3, 2)


def test_retention_is_not_capped() -> None:
    orders = _orders([("2023-01-10", "A", 100.0), ("2024-12-10", "A", 300.0)])
    assert build_customer_retention(orders).iloc[-1]["nrr"] == pytest.approx(3.0)


def test_retention_is_missing_without_two_full_years() -> None:
    orders = _orders([("2024-01-10", "A", 100.0), ("2024-06-10", "A", 90.0)])
    assert build_customer_retention(orders)["nrr"].isna().all()


def test_retention_counts_months_without_sales() -> None:
    months = build_customer_retention(_two_years())["month"]
    assert months.tolist() == pd.period_range("2023-01", "2024-12", freq="M").astype(str).tolist()


def test_sample_data_matches_the_independent_calculation() -> None:
    orders = pd.read_csv(SALES_PATH, parse_dates=["ORDERDATE"])
    result = build_customer_retention(orders).set_index("month")

    first = orders[orders["ORDERDATE"].dt.year == 2003].groupby("CUSTOMERNAME")["SALES"].sum()
    second = orders[orders["ORDERDATE"].dt.year == 2004].groupby("CUSTOMERNAME")["SALES"].sum()
    second = second.reindex(first.index).fillna(0)

    assert result.loc["2004-12", "nrr"] == pytest.approx(second.sum() / first.sum())
    assert result.loc["2004-12", "gross_churn"] == pytest.approx(
        first[second == 0].sum() / first.sum()
    )
    assert result.loc["2004-12", "returning_customers"] == 61
    assert result["nrr"].notna().sum() == 6


@pytest.mark.parametrize(
    ("seed", "connector", "file_name"),
    [
        (seed_demo_telemetry, SQLiteTelemetryConnector, "t.sqlite"),
        (seed_demo_telemetry_duckdb, DuckDBTelemetryConnector, "t.duckdb"),
    ],
)
def test_telemetry_keeps_retention_and_missing_values(
    tmp_path: Path, seed, connector, file_name: str
) -> None:
    path = tmp_path / file_name
    seed(path, build_monthly_telemetry(_two_years()))
    seed(path, build_monthly_telemetry(_two_years()))  # refazer não duplica

    rows = connector(path).fetch_monthly_revenue_telemetry()
    latest = connector(path).fetch_latest_kpis()

    assert pd.isna(rows.iloc[0]["nrr"])
    assert rows["month"].is_unique
    assert latest["nrr_latest"] == pytest.approx(0.5)
    assert latest["gross_churn_latest"] == pytest.approx(0.5)
    assert latest["source_system"] == "sample-sales-csv"


def test_telemetry_does_not_invent_retention_from_monthly_sales(tmp_path: Path) -> None:
    path = tmp_path / "t.sqlite"
    monthly = pd.DataFrame({"month": ["2026-01", "2026-02"], "SALES": [100.0, 500.0]})
    seed_demo_telemetry(path, monthly)
    assert SQLiteTelemetryConnector(path).fetch_latest_kpis()["nrr_latest"] is None
