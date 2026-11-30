"""Data quality assessment and scoring."""
from __future__ import annotations

import numpy as np
import pandas as pd

from autoanalyst.config import AnalystConfig
from autoanalyst.result import (
    ColumnProfile, OutlierReport, QualityReport,
)


def _completeness(df: pd.DataFrame) -> float:
    if df.size == 0:
        return 100.0
    return 100.0 * (1 - df.isna().sum().sum() / df.size)


def _uniqueness(df: pd.DataFrame) -> float:
    if len(df) == 0:
        return 100.0
    return 100.0 * (1 - df.duplicated().sum() / len(df))


def _validity(profiles: list[ColumnProfile]) -> float:
    """Heuristic: penalize columns that are entirely missing or constant-with-data."""
    if not profiles:
        return 100.0
    good = sum(
        1 for p in profiles
        if p.role not in ("constant", "unknown") and p.missing_pct < 100
    )
    return 100.0 * good / len(profiles)


def _consistency(df: pd.DataFrame) -> float:
    """Heuristic: penalize object columns with high whitespace/case variance.

    This is intentionally conservative — we measure *suspicion*, not truth.
    """
    obj_cols = [c for c in df.columns if df[c].dtype == object]
    if not obj_cols:
        return 100.0
    penalties = 0
    for c in obj_cols:
        vals = df[c].dropna().astype(str)
        if len(vals) == 0:
            continue
        stripped = vals.str.strip()
        if (stripped != vals).mean() > 0.01:
            penalties += 1
            continue
        lowered = stripped.str.lower()
        # same lowercase value maps to >1 original casing
        groups = pd.DataFrame({"orig": stripped, "low": lowered}).drop_duplicates()
        dup_low = groups["low"].duplicated().any()
        if dup_low:
            penalties += 1
    return 100.0 * (1 - penalties / len(obj_cols))


def assess_quality(
    df: pd.DataFrame,
    profiles: list[ColumnProfile],
    config: AnalystConfig,
) -> QualityReport:
    comp = _completeness(df)
    uniq = _uniqueness(df)
    valid = _validity(profiles)
    consist = _consistency(df)

    # Documented weighting: completeness & uniqueness dominate.
    score = 0.40 * comp + 0.25 * uniq + 0.20 * valid + 0.15 * consist

    warnings: list[str] = []
    for p in profiles:
        if p.missing_pct >= config.missing_high_pct:
            warnings.append(f"'{p.name}' is {p.missing_pct:.1f}% missing (high).")
        elif p.missing_pct >= config.missing_warn_pct:
            warnings.append(f"'{p.name}' is {p.missing_pct:.1f}% missing.")
    if uniq < 95:
        warnings.append(f"Duplicate rows detected ({df.duplicated().sum()}).")

    return QualityReport(
        score=round(score, 2),
        completeness=round(comp, 2),
        uniqueness=round(uniq, 2),
        validity=round(valid, 2),
        consistency=round(consist, 2),
        details={
            "weighting": {
                "completeness": 0.40, "uniqueness": 0.25,
                "validity": 0.20, "consistency": 0.15,
            },
            "note": (
                "Quality score is a configurable heuristic, not an objective "
                "universal measure. It cannot detect semantic errors."
            ),
        },
        warnings=warnings,
    )


def detect_outliers_iqr(
    df: pd.DataFrame, profiles: list[ColumnProfile], config: AnalystConfig,
) -> list[OutlierReport]:
    reports: list[OutlierReport] = []
    numeric = [p for p in profiles if p.role == "numeric"]
    for p in numeric:
        s = pd.to_numeric(df[p.name], errors="coerce").dropna()
        if len(s) < 5:
            continue
        q1, q3 = s.quantile(0.25), s.quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lo, hi = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        mask = (s < lo) | (s > hi)
        n_out = int(mask.sum())
        if n_out == 0:
            continue
        reports.append(OutlierReport(
            column=p.name, method="IQR (1.5x)",
            n_outliers=n_out,
            lower_bound=float(lo), upper_bound=float(hi),
            indices_sample=[int(i) for i in s[mask].index[:10]],
        ))
    return reports


def detect_outliers_zscore(
    df: pd.DataFrame, profiles: list[ColumnProfile], config: AnalystConfig,
) -> list[OutlierReport]:
    reports: list[OutlierReport] = []
    for p in [p for p in profiles if p.role == "numeric"]:
        s = pd.to_numeric(df[p.name], errors="coerce").dropna()
        if len(s) < 5 or s.std(ddof=1) == 0:
            continue
        z = (s - s.mean()) / s.std(ddof=1)
        mask = z.abs() > config.outlier_zscore
        n_out = int(mask.sum())
        if n_out == 0:
            continue
        reports.append(OutlierReport(
            column=p.name, method=f"Z-score (|z|>{config.outlier_zscore})",
            n_outliers=n_out, lower_bound=None, upper_bound=None,
            indices_sample=[int(i) for i in s[mask].index[:10]],
        ))
    return reports