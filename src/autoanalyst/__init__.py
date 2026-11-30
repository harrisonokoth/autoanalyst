"""AutoAnalyst — automated, extensible data analysis framework."""
from autoanalyst.version import __version__
from autoanalyst.analyst import Analyst
from autoanalyst.result import AnalysisResult
from autoanalyst.config import AnalystConfig
from autoanalyst.exceptions import (
    AutoAnalystError,
    DataLoadError,
    ConfigError,
    OptionalDependencyError,
)

__all__ = [
    "Analyst",
    "AnalysisResult",
    "AnalystConfig",
    "AutoAnalystError",
    "DataLoadError",
    "ConfigError",
    "OptionalDependencyError",
    "__version__",
]