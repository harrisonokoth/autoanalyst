"""Typed configuration with validation."""
from __future__ import annotations

from dataclasses import dataclass, field, fields
from typing import Any

from autoanalyst.exceptions import ConfigError


@dataclass
class AnalystConfig:
    """Immutable-by-convention configuration for an analysis run."""

    # Feature toggles
    run_profile: bool = True
    run_quality: bool = True
    run_eda: bool = True
    run_statistics: bool = False
    run_visualizations: bool = True
    run_insights: bool = True
    run_machine_learning: bool = False  # planned; no-op in v0.1
    run_ai_insights: bool = False        # planned; no-op in v0.1

    # Cleaning
    clean: bool = False
    missing_strategy: str = "none"  # none|drop_rows|drop_cols|mean|median|mode

    # Thresholds
    missing_warn_pct: float = 20.0
    missing_high_pct: float = 50.0
    outlier_zscore: float = 3.0
    alpha: float = 0.05
    confidence: float = 0.95
    correlation_method: str = "pearson"  # pearson|spearman|kendall
    max_plot_categories: int = 30

    # Reporting
    report_format: str = "html"  # html|json|markdown
    output_dir: str = "autoanalyst_output"
    random_seed: int = 42

    # AI / privacy (planned; only toggles are wired)
    ai_provider: str | None = None
    ai_send_raw_data: bool = False

    _VALID_MISSING = {"none", "drop_rows", "drop_cols", "mean", "median", "mode"}
    _VALID_CORR = {"pearson", "spearman", "kendall"}
    _VALID_FORMAT = {"html", "json", "markdown"}

    def __post_init__(self) -> None:
        self.validate()

    def validate(self) -> None:
        if self.missing_strategy not in self._VALID_MISSING:
            raise ConfigError(f"missing_strategy must be one of {self._VALID_MISSING}")
        if self.correlation_method not in self._VALID_CORR:
            raise ConfigError(f"correlation_method must be one of {self._VALID_CORR}")
        if self.report_format not in self._VALID_FORMAT:
            raise ConfigError(f"report_format must be one of {self._VALID_FORMAT}")
        if not (0 < self.alpha < 1):
            raise ConfigError("alpha must be between 0 and 1")
        if not (0 < self.confidence < 1):
            raise ConfigError("confidence must be between 0 and 1")
        if self.missing_warn_pct > self.missing_high_pct:
            raise ConfigError("missing_warn_pct must be <= missing_high_pct")

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AnalystConfig":
        """Build config from a dict, rejecting unknown keys."""
        known = {f.name for f in fields(cls)}
        unknown = set(data) - known
        if unknown:
            raise ConfigError(f"Unknown config keys: {sorted(unknown)}")
        return cls(**data)

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}