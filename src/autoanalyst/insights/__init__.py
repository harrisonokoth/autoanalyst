"""Rule-based, evidence-backed insights."""
from __future__ import annotations

import pandas as pd

from autoanalyst.config import AnalystConfig
from autoanalyst.result import (
    ColumnProfile, CorrelationEntry, Insight, OutlierReport, QualityReport,
)


def generate_insights(
    df: pd.DataFrame,
    profiles: list[ColumnProfile],
    quality: QualityReport | None,
    correlations: list[CorrelationEntry],
    outliers: list[OutlierReport],
    config: AnalystConfig,
) -> list[Insight]:
    insights: list[Insight] = []

    for p in profiles:
        if p.missing_pct >= config.missing_high_pct:
            insights.append(Insight(
                title=f"High missingness in '{p.name}'",
                description=f"{p.missing_pct:.1f}% of values are missing.",
                evidence=f"{p.missing:,} missing out of {p.non_null + p.missing:,} rows.",
                variables=[p.name], severity="critical",
                next_step="Consider dropping the column or investigating collection issues.",
                limitations="Missingness may be informative (MNAR); assess cause before imputing.",
            ))
        elif p.missing_pct >= config.missing_warn_pct:
            insights.append(Insight(
                title=f"Notable missingness in '{p.name}'",
                description=f"{p.missing_pct:.1f}% of values are missing.",
                evidence=f"{p.missing:,} missing values.",
                variables=[p.name], severity="warning",
                next_step="Review missingness pattern before imputation.",
            ))
        if p.role == "constant":
            insights.append(Insight(
                title=f"Constant column '{p.name}'",
                description="The column has only one distinct value.",
                evidence=f"Top value frequency: {p.top_freq}.",
                variables=[p.name], severity="info",
                next_step="Consider removing constant columns from modeling.",
            ))
        if p.role == "categorical" and p.unique > 0.5 * len(df) and len(df) > 20:
            insights.append(Insight(
                title=f"High-cardinality categorical '{p.name}'",
                description=f"{p.unique} distinct categories across {len(df)} rows.",
                evidence=f"Unique ratio: {p.unique_pct:.1f}%.",
                variables=[p.name], severity="warning",
                next_step="Consider grouping rare categories or treating as text.",
            ))

    for c in correlations[:3]:
        if abs(c.coefficient) >= 0.7:
            insights.append(Insight(
                title=f"Strong {c.method} correlation: {c.var_a} vs {c.var_b}",
                description=f"r = {c.coefficient:.3f} (n = {c.n}).",
                evidence="Magnitude >= 0.7 on a pairwise complete-case basis.",
                variables=[c.var_a, c.var_b], severity="info",
                next_step="Inspect scatter plot; verify no data leakage or shared denominator.",
                limitations=(
                    "Correlation is not causation. Pairwise deletion may bias the estimate. "
                    "Outliers can inflate/deflate r."
                ),
            ))

    for o in outliers[:3]:
        insights.append(Insight(
            title=f"Outliers detected in '{o.column}'",
            description=f"{o.n_outliers} values flagged by {o.method}.",
            evidence=f"Bounds: [{o.lower_bound}, {o.upper_bound}].",
            variables=[o.column], severity="info",
            next_step="Inspect flagged records; do NOT auto-delete — outliers can be valid.",
            limitations="Outlier ≠ error. Domain knowledge is required.",
        ))

    if quality and quality.uniqueness < 95:
        insights.append(Insight(
            title="Duplicate rows present",
            description=f"Uniqueness score: {quality.uniqueness:.1f}/100.",
            evidence=f"{df.duplicated().sum()} exact duplicate rows.",
            variables=[], severity="warning",
            next_step="Review duplicates before deduplication; may be legitimate repeated events.",
        ))

    return insights