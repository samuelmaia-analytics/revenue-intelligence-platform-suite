from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("page", ["app.py", "pages/1_Executive_KPI_Board.py"])
def test_page_shows_the_scorecard_currently_on_disk(tmp_path: Path, page: str) -> None:
    for folder in ("apps/executive-dashboard", "reports/showcase", "config"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    for name in (
        "modules/analise-vendas-python/dados_processados/vendas_simples.csv",
        "modules/revenue-intelligence/data/raw/E-commerce Customer Behavior - Sheet1.csv",
    ):
        (tmp_path / name).parent.mkdir(parents=True)
        shutil.copy(ROOT / name, tmp_path / name)
    (tmp_path / "platform_connectors").mkdir()
    (tmp_path / "pyproject.toml").touch()

    app = AppTest.from_file(str(tmp_path / "apps/executive-dashboard/app.py"), default_timeout=60)
    app.run()
    if page != "app.py":
        app.switch_page(page)
    path = tmp_path / "reports/showcase/data_quality_scorecard.json"
    scorecard = json.loads(path.read_text(encoding="utf-8"))
    for score in (11.1, 22.2):
        path.write_text(json.dumps({**scorecard, "overall_score": score}), encoding="utf-8")
        app.run()
        assert not app.exception
        assert any(f">{score}<" in block.value for block in app.markdown)
