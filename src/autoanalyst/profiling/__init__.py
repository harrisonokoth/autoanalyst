"""Dataset profiling: overview + per-column statistics."""
from __future__ import annotations

import warnings

import pandas as pd

from autoanalyst.result import ColumnProfile, DatasetOverview

_IDENT_HINT = ("id", "key", "code", "uuid", "guid")


def _looks_like_identifier_name(name: str) -> bool:
    lowered = name.lower()
    return any(h in lowered for h in _IDENT_HINT)


def _is_monotonic_unique_integer(s: pd.Series) -> bool:
    """True if s looks like an auto-generated primary key (1, 2, 3, ...).

    Requires: integer dtype, no NaN, strictly increasing.
    This is intentionally narrow — a shuffled unique integer column is *not*
    an identifier, because it might be a measurement or an encoded category.
    """
    if not pd.api.types.is_integer_dtype(s) or s.isna().any():
        return False
    return bool(s.is_monotonic_increasing)


def _infer_role(s: pd.Series, n_rows: int) -> str:
    non_null = s.dropna()
    if non_null.empty:
        return "unknown"
    nunique = non_null.nunique()
    if nunique <= 1:
        return "constant"

    if pd.api.types.is_datetime64_any_dtype(s):
        return "datetime"
    if pd.api.types.is_bool_dtype(s):
        return "categorical"

    if pd.api.types.is_numeric_dtype(s):
        name = str(s.name) if s.name is not None else ""
        if _looks_like_identifier_name(name):
            return "identifier"
        if _is_monotonic_unique_integer(s):
            return "identifier"
        return "numeric"

    # object / string
    avg_len = non_null.astype(str).str.len().mean()
    if nunique > 0.5 * len(non_null) and avg_len > 30:
        return "text"

    # try date-like (suppress pandas format-inference warning; this is a
    # deliberate heuristic probe, not a strict parse)
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", UserWarning)
            parsed = pd.to_datetime(non_null.head(50), errors="coerce")
        if parsed.notna().mean() > 0.9:
            return "datetime"
    except Exception:
        pass

    return "categorical"


def profile_column(s: pd.Series, n_rows: int) -> ColumnProfile:
    role = _infer_role(s, n_rows)
    non_null = int(s.notna().sum())
    missing = int(s.isna().sum())
    missing_pct = round(100.0 * missing / n_rows, 2) if n_rows else 0.0
    nunique = int(s.nunique(dropna=True))
    unique_pct = round(100.0 * nunique / max(non_null, 1), 2)

    vc = s.value_counts(dropna=True)
    top_value = vc.index[0] if len(vc) else None
    top_freq = int(vc.iloc[0]) if len(vc) else None

    prof = ColumnProfile(
        name=str(s.name), dtype=str(s.dtype), role=role,
        non_null=non_null, missing=missing, missing_pct=missing_pct,
        unique=nunique, unique_pct=unique_pct,
        top_value=(top_value if role != "text" else None),
        top_freq=top_freq,
    )

    if role == "numeric":
        clean = pd.to_numeric(s, errors="coerce").dropna()
        if not clean.empty:
            prof.mean = float(clean.mean())
            prof.median = float(clean.median())
            prof.std = float(clean.std(ddof=1)) if len(clean) > 1 else None
            prof.min = float(clean.min())
            prof.max = float(clean.max())
            prof.q1 = float(clean.quantile(0.25))
            prof.q3 = float(clean.quantile(0.75))
            prof.skew = float(clean.skew()) if len(clean) > 2 else None
            prof.kurtosis = float(clean.kurt()) if len(clean) > 3 else None
    elif role == "datetime":
        clean = pd.to_datetime(s, errors="coerce").dropna()
        if not clean.empty:
            prof.min = str(clean.min())
            prof.max = str(clean.max())
    return prof


def build_overview(df: pd.DataFrame, profiles: list[ColumnProfile]) -> DatasetOverview:
    roles = [p.role for p in profiles]
    candidate_keys = [
        p.name for p in profiles
        if p.role == "identifier"
        or (p.unique == len(df) and p.missing == 0 and df.shape[0] > 0)
    ]
    return DatasetOverview(
        n_rows=int(len(df)),
        n_cols=int(df.shape[1]),
        memory_bytes=int(df.memory_usage(deep=True).sum()),
        duplicate_rows=int(df.duplicated().sum()),
        n_numeric=roles.count("numeric"),
        n_categorical=roles.count("categorical"),
        n_datetime=roles.count("datetime"),
        n_text=roles.count("text"),
        candidate_keys=candidate_keys,
    )


def profile_dataset(df: pd.DataFrame) -> tuple[DatasetOverview, list[ColumnProfile]]:
    profiles = [profile_column(df[c], len(df)) for c in df.columns]
    return build_overview(df, profiles), profiles