"""The main Analyst orchestrator."""
from __future__ import annotations

import os
from typing import Any

from autoanalyst.config import AnalystConfig
from autoanalyst.result import AnalysisResult
from autoanalyst.io import load_dataframe
from autoanalyst.profiling import profile_dataset
from autoanalyst.quality import (
    assess_quality, detect_outliers_iqr, detect_outliers_zscore,
)
from autoanalyst.cleaning import clean_dataframe
from autoanalyst.statistics import correlate
from autoanalyst.insights import generate_insights
from autoanalyst.visualization import generate_charts


class Analyst:
    """Entry point for running an AutoAnalyst analysis.

    Examples
    --------
    >>> analyst = Analyst("data.csv")
    >>> result = analyst.run()
    >>> print(result.summary())
    >>> result.export("report.html")
    """

    def __init__(self, source: Any, config: AnalystConfig | dict | None = None):
        if config is None:
            self.config = AnalystConfig()
        elif isinstance(config, dict):
            self.config = AnalystConfig.from_dict(config)
        elif isinstance(config, AnalystConfig):
            self.config = config
        else:
            raise TypeError("config must be AnalystConfig, dict, or None")
        self._source = source
        self._df, self._load_info = load_dataframe(source)

    @property
    def dataframe(self):
        """A copy of the loaded DataFrame."""
        return self._df.copy()

    @property
    def load_info(self):
        return self._load_info

    def run(self, **overrides: Any) -> AnalysisResult:
        """Execute the configured pipeline.

        Keyword overrides are applied to a copy of the config for this run only.
        """
        cfg = self.config
        if overrides:
            data = cfg.to_dict()
            data.update(overrides)
            cfg = AnalystConfig.from_dict(data)

        df = self._df
        cleaning_log = None
        if cfg.clean:
            df, cleaning_log = clean_dataframe(df, cfg)

        overview, profiles = profile_dataset(df)
        quality = assess_quality(df, profiles, cfg) if cfg.run_quality else None

        outliers = []
        if cfg.run_quality:
            outliers = detect_outliers_iqr(df, profiles, cfg)
            outliers += detect_outliers_zscore(df, profiles, cfg)

        correlations = correlate(df, profiles, cfg) if cfg.run_eda else []
        insights = (
            generate_insights(df, profiles, quality, correlations, outliers, cfg)
            if cfg.run_insights else []
        )

        artifacts: dict[str, str] = {}
        if cfg.run_visualizations:
            artifacts = generate_charts(df, profiles, cfg, cfg.output_dir)

        return AnalysisResult(
            overview=overview,
            profiles=profiles,
            quality=quality,
            outliers=outliers,
            correlations=correlations,
            insights=insights,
            cleaning_log=cleaning_log,
            statistics=[],  # populated by explicit stats calls (see examples)
            config=cfg.to_dict(),
            artifacts=artifacts,
        )