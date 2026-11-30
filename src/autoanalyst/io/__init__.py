"""Data ingestion: unified loader for files and in-memory objects."""
from __future__ import annotations

import os
from dataclasses import dataclass

import pandas as pd

from autoanalyst.exceptions import DataLoadError
from autoanalyst.utils import require

_EXT_MAP = {
    ".csv": "csv",
    ".tsv": "tsv",
    ".xlsx": "xlsx",
    ".xls": "xls",
    ".json": "json",
    ".jsonl": "jsonl",
    ".parquet": "parquet",
    ".feather": "feather",
    ".pkl": "pickle",
    ".pickle": "pickle",
    ".sav": "sav",
    ".dta": "dta",
}


@dataclass
class LoadInfo:
    source: str
    format: str
    n_rows: int
    n_cols: int
    encoding: str | None = None


def detect_format(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    if ext not in _EXT_MAP:
        raise DataLoadError(
            f"Unsupported file extension '{ext}'. Supported: {sorted(_EXT_MAP)}"
        )
    return _EXT_MAP[ext]


def load_dataframe(
    source,
    *,
    fmt: str | None = None,
    encoding: str | None = None,
    delimiter: str | None = None,
    usecols: list[str] | None = None,
    allow_pickle: bool = False,
) -> tuple[pd.DataFrame, LoadInfo]:
    """Load a DataFrame from a path or in-memory object.

    Returns (df, LoadInfo). Never mutates the input object.
    """
    # In-memory inputs
    if isinstance(source, pd.DataFrame):
        return source.copy(), LoadInfo("<DataFrame>", "dataframe", *source.shape)
    if hasattr(source, "to_pandas") and not isinstance(source, (str, bytes)):
        # duck-typed polars/etc. support without hard dependency
        df = source.to_pandas()
        return df, LoadInfo(f"<{type(source).__name__}>", "object", *df.shape)

    if not isinstance(source, (str, os.PathLike)):
        raise DataLoadError(f"Cannot load source of type {type(source).__name__}")

    path = os.fspath(source)
    if not os.path.exists(path):
        raise DataLoadError(f"File not found: {path}")

    fmt = fmt or detect_format(path)

    try:
        if fmt in ("csv", "tsv"):
            sep = delimiter or ("\t" if fmt == "tsv" else ",")
            df = pd.read_csv(
                path, sep=sep, encoding=encoding or "utf-8",
                usecols=usecols, low_memory=False,
            )
        elif fmt == "xlsx":
            require("openpyxl", "Excel .xlsx loading", "excel")
            df = pd.read_excel(path, engine="openpyxl", usecols=usecols)
        elif fmt == "xls":
            df = pd.read_excel(path, usecols=usecols)
        elif fmt == "json":
            df = pd.read_json(path)
        elif fmt == "jsonl":
            df = pd.read_json(path, lines=True)
        elif fmt == "parquet":
            require("pyarrow", "Parquet loading", "parquet")
            df = pd.read_parquet(path, columns=usecols)
        elif fmt == "feather":
            require("pyarrow", "Feather loading", "parquet")
            df = pd.read_feather(path)
        elif fmt == "pickle":
            if not allow_pickle:
                raise DataLoadError(
                    "Pickle files can execute arbitrary code. "
                    "Pass allow_pickle=True only for trusted files."
                )
            df = pd.read_pickle(path)
        elif fmt == "sav":
            require("pyreadstat", "SPSS .sav loading")
            df, _ = require("pyreadstat", "SPSS loading").read_sav(path)
        elif fmt == "dta":
            df = pd.read_stata(path)
        else:  # pragma: no cover - guarded by detect_format
            raise DataLoadError(f"Unhandled format: {fmt}")
    except (DataLoadError,):
        raise
    except Exception as exc:  # wrap parsing errors with context
        raise DataLoadError(f"Failed to load '{path}' as {fmt}: {exc}") from exc

    return df, LoadInfo(path, fmt, len(df), df.shape[1], encoding)