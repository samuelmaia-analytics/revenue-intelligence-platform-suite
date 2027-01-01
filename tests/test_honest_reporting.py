from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

from common import build_data_quality_scorecard, generate_executive_insight_report

ROOT = Path(__file__).resolve().parents[1]


def _scorecard(tmp_path: Path, nrr: float | None, churn: float | None) -> dict:
    source = tmp_path / "data.csv"
    source.write_text("id\n1\n", encoding="utf-8")
    return build_data_quality_scorecard(
        summary={"latest_month": "2026-02", "nrr_latest": nrr, "gross_churn_latest": churn},
        monthly_revenue=pd.DataFrame({"month": ["2026-02"], "SALES": [1.0]}),
        risk_df=pd.DataFrame({"Risk Score": [0.9]}),
        customer_file_path=source,
        sales_file_path=source,
    )


def test_scorecard_is_healthy_only_when_every_check_passes(tmp_path: Path) -> None:
    assert _scorecard(tmp_path, 0.95, 0.05)["status"] == "healthy"

    failed = _scorecard(tmp_path, 0.95, 0.15)
    assert failed["overall_score"] >= 85
    assert failed["status"] == "watch"


def test_scorecard_marks_missing_retention_as_not_evaluated(tmp_path: Path) -> None:
    scorecard = _scorecard(tmp_path, None, None)
    status = {check["check"]: check["status"] for check in scorecard["checks"]}
    assert status["nrr_floor"] == status["gross_churn_ceiling"] == "not_evaluated"
    assert scorecard["status"] != "healthy"
    report = generate_executive_insight_report({"nrr_latest": None}, scorecard, [])
    assert not any("NRR is" in insight["detail"] for insight in report["insights"])


def test_published_artifacts_do_not_report_simulated_auc() -> None:
    for name in ("summary.json", "data_quality_scorecard.json"):
        text = (ROOT / "reports" / "showcase" / name).read_text(encoding="utf-8")
        assert "auc" not in text.lower()


def _validator(tmp_path: Path, monkeypatch, scorecard_status: str):
    spec = importlib.util.spec_from_file_location(
        "validator_under_test", ROOT / "scripts" / "validate_showcase_artifacts.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for source in (ROOT / "reports" / "showcase").glob("*.json"):
        (tmp_path / source.name).write_bytes(source.read_bytes())
    path = tmp_path / "data_quality_scorecard.json"
    scorecard = json.loads(path.read_text(encoding="utf-8"))
    scorecard["status"] = scorecard_status
    path.write_text(json.dumps(scorecard), encoding="utf-8")
    monkeypatch.setattr(module, "SHOWCASE_DIR", tmp_path)
    return module


def test_validator_reports_kpi_outside_target(tmp_path: Path, monkeypatch, capsys) -> None:
    _validator(tmp_path, monkeypatch, "watch").main()
    assert "Outside target" in capsys.readouterr().out


def test_validator_blocks_healthy_status_with_failed_check(tmp_path: Path, monkeypatch) -> None:
    with pytest.raises(SystemExit, match="healthy"):
        _validator(tmp_path, monkeypatch, "healthy").main()
