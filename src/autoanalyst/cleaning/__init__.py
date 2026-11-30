"""Non-destructive data cleaning."""
from __future__ import annotations

import pandas as pd

from autoanalyst.config import AnalystConfig
from autoanalyst.result import CleaningLog


def _standardize_names(df: pd.DataFrame, log: CleaningLog) -> pd.DataFrame:
    new_cols = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    if new_cols != list(df.columns):
        log.record("standardize_column_names",
                   mapping=dict(zip(map(str, df.columns), new_cols)))
        df = df.copy()
        df.columns = new_cols
    return df


def _handle_missing(df: pd.DataFrame, strategy: str, log: CleaningLog) -> pd.DataFrame:
    if strategy == "none":
        return df
    before = len(df)
    if strategy == "drop_rows":
        df = df.dropna().copy()
        log.record("drop_missing_rows", dropped=before - len(df))
    elif strategy == "drop_cols":
        keep = [c for c in df.columns if df[c].notna().any()]
        dropped = [c for c in df.columns if c not in keep]
        df = df[keep].copy()
        log.record("drop_missing_columns", dropped_columns=dropped)
    elif strategy in ("mean", "median", "mode"):
        df = df.copy()
        filled: dict[str, str] = {}
        for c in df.columns:
            if df[c].isna().sum() == 0:
                continue
            if strategy == "mode":
                val = df[c].mode()
                if len(val):
                    df[c] = df[c].fillna(val.iloc[0])
                    filled[c] = "mode"
            elif pd.api.types.is_numeric_dtype(df[c]):
                fn = df[c].mean if strategy == "mean" else df[c].median
                df[c] = df[c].fillna(fn())
                filled[c] = strategy
        log.record(f"impute_{strategy}", columns=filled)
    return df


def clean_dataframe(df: pd.DataFrame, config: AnalystConfig) -> tuple[pd.DataFrame, CleaningLog]:
    """Return a cleaned *copy*; original is untouched."""
    log = CleaningLog()
    out = df.copy()
    out = _standardize_names(out, log)
    out = _handle_missing(out, config.missing_strategy, log)
    return out, log