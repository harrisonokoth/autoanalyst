"""Core statistical analysis (descriptive, correlation, tests, regression)."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from autoanalyst.config import AnalystConfig
from autoanalyst.result import CorrelationEntry, StatisticalResult
from autoanalyst.utils import require


def correlate(
    df: pd.DataFrame, profiles, config: AnalystConfig,
) -> list[CorrelationEntry]:
    numeric = [p.name for p in profiles if p.role == "numeric"]
    if len(numeric) < 2:
        return []
    sub = df[numeric].apply(pd.to_numeric, errors="coerce")
    method = config.correlation_method
    if method in ("spearman", "kendall"):
        require("scipy", f"{method} correlation", "statistics")
    corr = sub.corr(method=method)
    entries: list[CorrelationEntry] = []
    for i, a in enumerate(numeric):
        for b in numeric[i + 1:]:
            val = corr.loc[a, b]
            if pd.isna(val):
                continue
            n = int(sub[[a, b]].dropna().shape[0])
            entries.append(CorrelationEntry(
                var_a=a, var_b=b, coefficient=float(val),
                method=method, n=n,
            ))
    entries.sort(key=lambda e: abs(e.coefficient), reverse=True)
    return entries


def t_test_independent(
    df: pd.DataFrame, value_col: str, group_col: str, config: AnalystConfig,
) -> StatisticalResult | None:
    scipy_stats = require("scipy.stats", "t-tests", "statistics")
    sub = df[[value_col, group_col]].dropna()
    groups = sub[group_col].unique()
    if len(groups) != 2:
        return None
    a = pd.to_numeric(sub.loc[sub[group_col] == groups[0], value_col], errors="coerce").dropna()
    b = pd.to_numeric(sub.loc[sub[group_col] == groups[1], value_col], errors="coerce").dropna()
    if len(a) < 2 or len(b) < 2:
        return None
    t, p = scipy_stats.ttest_ind(a, b, equal_var=False)
    # Cohen's d (pooled)
    n1, n2 = len(a), len(b)
    sp = math.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
    d = (a.mean() - b.mean()) / sp if sp > 0 else float("nan")
    return StatisticalResult(
        test_name=f"Welch t-test: {value_col} by {group_col}",
        statistic=float(t), p_value=float(p),
        effect_size=float(d), effect_size_name="Cohen's d",
        n=n1 + n2,
        notes=f"groups={list(map(str, groups))}; assumption: normality not verified.",
    )


def chi_square(
    df: pd.DataFrame, col_a: str, col_b: str, config: AnalystConfig,
) -> StatisticalResult | None:
    scipy_stats = require("scipy.stats", "chi-square test", "statistics")
    sub = df[[col_a, col_b]].dropna()
    if len(sub) < 10:
        return None
    table = pd.crosstab(sub[col_a], sub[col_b])
    if table.shape[0] < 2 or table.shape[1] < 2:
        return None
    chi2, p, dof, _ = scipy_stats.chi2_contingency(table)
    n = int(table.values.sum())
    k = min(table.shape) - 1
    cramers_v = math.sqrt(chi2 / (n * k)) if n * k else float("nan")
    return StatisticalResult(
        test_name=f"Chi-square: {col_a} x {col_b}",
        statistic=float(chi2), p_value=float(p),
        effect_size=float(cramers_v), effect_size_name="Cramér's V",
        n=n,
        notes="Expected cell counts <5 not automatically verified.",
    )


def linear_regression(
    df: pd.DataFrame, y: str, xs: list[str], config: AnalystConfig,
) -> StatisticalResult | None:
    sm = require("statsmodels.api", "regression", "statistics")
    sub = df[[y] + xs].dropna()
    if len(sub) <= len(xs) + 1:
        return None
    X = sm.add_constant(sub[xs].astype(float))
    model = sm.OLS(sub[y].astype(float), X).fit()
    return StatisticalResult(
        test_name=f"OLS: {y} ~ {' + '.join(xs)}",
        statistic=float(model.fvalue) if model.fvalue is not None else float("nan"),
        p_value=float(model.f_pvalue) if model.f_pvalue is not None else float("nan"),
        effect_size=float(model.rsquared), effect_size_name="R^2",
        n=int(model.nobs),
        notes=f"adj_R2={model.rsquared_adj:.3f}; assumptions not auto-verified.",
    )