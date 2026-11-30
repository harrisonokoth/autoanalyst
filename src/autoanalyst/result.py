"""Structured result objects returned by Analyst.run()."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Any


@dataclass
class ColumnProfile:
    name: str
    dtype: str
    role: str               # numeric|categorical|datetime|text|identifier|constant|unknown
    non_null: int
    missing: int
    missing_pct: float
    unique: int
    unique_pct: float
    top_value: Any = None
    top_freq: int | None = None
    mean: float | None = None
    median: float | None = None
    std: float | None = None
    min: Any = None
    max: Any = None
    q1: float | None = None
    q3: float | None = None
    skew: float | None = None
    kurtosis: float | None = None


@dataclass
class DatasetOverview:
    n_rows: int
    n_cols: int
    memory_bytes: int
    duplicate_rows: int
    n_numeric: int
    n_categorical: int
    n_datetime: int
    n_text: int
    candidate_keys: list[str] = field(default_factory=list)


@dataclass
class QualityReport:
    score: float                      # 0..100
    completeness: float
    uniqueness: float
    validity: float
    consistency: float
    details: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


@dataclass
class OutlierReport:
    column: str
    method: str
    n_outliers: int
    lower_bound: float | None
    upper_bound: float | None
    indices_sample: list[int] = field(default_factory=list)


@dataclass
class CorrelationEntry:
    var_a: str
    var_b: str
    coefficient: float
    method: str
    n: int


@dataclass
class Insight:
    title: str
    description: str
    evidence: str
    variables: list[str]
    severity: str            # info|warning|critical
    next_step: str
    limitations: str = ""


@dataclass
class CleaningLog:
    operations: list[dict[str, Any]] = field(default_factory=list)

    def record(self, op: str, **kwargs: Any) -> None:
        self.operations.append({"operation": op, **kwargs})


@dataclass
class StatisticalResult:
    test_name: str
    statistic: float
    p_value: float
    effect_size: float | None
    effect_size_name: str | None
    n: int
    notes: str = ""


@dataclass
class AnalysisResult:
    """Top-level result container. Access typed sub-results as attributes."""

    overview: DatasetOverview
    profiles: list[ColumnProfile]
    quality: QualityReport | None
    outliers: list[OutlierReport]
    correlations: list[CorrelationEntry]
    insights: list[Insight]
    cleaning_log: CleaningLog | None
    statistics: list[StatisticalResult]
    config: dict[str, Any]
    artifacts: dict[str, str] = field(default_factory=dict)  # name -> file path

    # Convenience views -----------------------------------------------------
    @property
    def missing_values(self) -> dict[str, float]:
        return {p.name: p.missing_pct for p in self.profiles if p.missing > 0}

    def summary(self) -> str:
        lines = [
            "AutoAnalyst Analysis Summary",
            "=" * 30,
            f"Rows: {self.overview.n_rows:,}  Columns: {self.overview.n_cols}",
            f"Duplicate rows: {self.overview.duplicate_rows}",
        ]
        if self.quality:
            lines.append(f"Quality score: {self.quality.score:.1f}/100")
        lines.append(f"Insights: {len(self.insights)}")
        lines.append(f"Correlations computed: {len(self.correlations)}")
        lines.append(f"Outlier columns flagged: {len(self.outliers)}")
        if self.cleaning_log and self.cleaning_log.operations:
            lines.append(f"Cleaning ops: {len(self.cleaning_log.operations)}")
        return "\n".join(lines)

    def export_json(self, path: str) -> str:
        import json
        from autoanalyst.utils import json_safe

        payload = json_safe(asdict(self))
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2)
        self.artifacts["json"] = path
        return path

    def export(self, path: str) -> str:
        """Export a full HTML report to `path`."""
        from autoanalyst.reporting import write_html_report

        return write_html_report(self, path)