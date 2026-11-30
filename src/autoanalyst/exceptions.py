"""Domain exceptions."""
from __future__ import annotations


class AutoAnalystError(Exception):
    """Base exception for all AutoAnalyst errors."""


class DataLoadError(AutoAnalystError):
    """Raised when data ingestion fails."""


class ConfigError(AutoAnalystError):
    """Raised when configuration is invalid."""


class AnalysisError(AutoAnalystError):
    """Raised when an analysis step cannot complete."""


class OptionalDependencyError(AutoAnalystError):
    """Raised when an optional dependency is missing.

    Message includes the pip install hint.
    """

    def __init__(self, package: str, feature: str, extra: str | None = None):
        hint = f"autoanalyst[{extra}]" if extra else package
        super().__init__(
            f"Feature '{feature}' requires '{package}'. "
            f"Install with: pip install {hint}"
        )
        self.package = package
        self.feature = feature