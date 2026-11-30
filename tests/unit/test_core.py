import json
import os

import pandas as pd
import pytest

from autoanalyst import Analyst, AnalystConfig
from autoanalyst.config import AnalystConfig as Cfg
from autoanalyst.exceptions import ConfigError, DataLoadError


def test_import():
    import autoanalyst
    assert autoanalyst.__version__


def test_dataframe_input(sample_df):
    r = Analyst(sample_df).run()
    assert r.overview.n_rows == len(sample_df)
    assert r.overview.n_cols == sample_df.shape[1]


def test_original_not_mutated(messy_df):
    before = messy_df.copy(deep=True)
    Analyst(messy_df, config={"clean": True, "missing_strategy": "mean"}).run()
    pd.testing.assert_frame_equal(messy_df, before)


def test_config_validation():
    with pytest.raises(ConfigError):
        Cfg(missing_strategy="bogus")
    with pytest.raises(ConfigError):
        Cfg.from_dict({"nope": 1})


def test_json_export(sample_df, tmp_path):
    r = Analyst(sample_df).run(run_visualizations=False)
    out = tmp_path / "out.json"
    r.export_json(str(out))
    data = json.loads(out.read_text())
    assert "overview" in data


def test_html_export(sample_df, tmp_path):
    r = Analyst(sample_df).run(run_visualizations=False)
    out = tmp_path / "report.html"
    r.export(str(out))
    text = out.read_text()
    assert "AutoAnalyst Report" in text
    assert "Dataset Overview" in text


def test_missing_file():
    with pytest.raises(DataLoadError):
        Analyst("/nonexistent/path.csv")


def test_quality_and_outliers(messy_df):
    r = Analyst(messy_df).run(run_visualizations=False)
    assert r.quality is not None
    assert 0 <= r.quality.score <= 100
    # constant column should not raise and should be flagged
    assert any(p.role == "constant" for p in r.profiles)


def test_correlations(sample_df):
    r = Analyst(sample_df).run(run_visualizations=False)
    assert len(r.correlations) >= 1
    for c in r.correlations:
        assert -1.0001 <= c.coefficient <= 1.0001