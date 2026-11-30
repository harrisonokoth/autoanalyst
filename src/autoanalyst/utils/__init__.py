"""Small shared helpers used across AutoAnalyst."""
from __future__ import annotations

import math
from typing import Any

import numpy as np


def json_safe(obj: Any) -> Any:
    """Recursively convert numpy/pandas scalars, timestamps, and NaN into JSON-safe values."""
    import datetime as _dt
    import decimal as _decimal

    if obj is None:
        return None
    if isinstance(obj, dict):
        return {str(k): json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [json_safe(v) for v in obj]
    if isinstance(obj, (str, bool)):
        return obj
    if isinstance(obj, int):
        return int(obj)
    if isinstance(obj, float):
        return None if (math.isnan(obj) or math.isinf(obj)) else float(obj)

    if isinstance(obj, np.generic):
        try:
            return json_safe(obj.item())
        except (AttributeError, TypeError):
            pass
    if isinstance(obj, np.ndarray):
        return [json_safe(v) for v in obj.tolist()]

    try:
        import pandas as _pd
        if obj is _pd.NaT or _pd.isna(obj):
            return None
        if isinstance(obj, _pd.Timestamp):
            return obj.isoformat() if not _pd.isna(obj) else None
        if isinstance(obj, _pd.Timedelta):
            return str(obj)
    except ImportError:
        pass

    if isinstance(obj, (_dt.datetime, _dt.date, _dt.time)):
        return obj.isoformat()
    if isinstance(obj, _dt.timedelta):
        return str(obj)
    if isinstance(obj, _decimal.Decimal):
        return float(obj)

    try:
        import pathlib
        if isinstance(obj, pathlib.PurePath):
            return str(obj)
    except ImportError:
        pass

    return str(obj)


def require(package: str, feature: str, extra: str | None = None):
    """Import an optional dependency, or raise a helpful OptionalDependencyError."""
    import importlib
    from autoanalyst.exceptions import OptionalDependencyError

    try:
        return importlib.import_module(package)
    except ImportError as exc:
        raise OptionalDependencyError(package, feature, extra) from exc