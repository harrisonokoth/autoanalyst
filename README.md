# AutoAnalyst

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status](https://img.shields.io/badge/status-0.1.0%20MVP-orange)](CHANGELOG.md)

An extensible, local-first Python framework that automates the routine parts of
tabular data analysis: profiling, quality assessment, cleaning, exploratory
statistics, and reporting.

AutoAnalyst turns a CSV, DataFrame, Excel workbook, or Parquet file into a
structured, reproducible analysis with an HTML report, JSON export, and charts —
without sending data anywhere, without an API key, and without a network
connection.

> **Status: v0.1.0 (MVP).** Core pipeline is implemented, tested, and working
> end-to-end. Advanced modules (survey weighting, machine learning, AI-assisted
> interpretation, PDF/Excel report export) are documented extension points, not
> shipped features. See [Scope and limitations](#scope-and-limitations) before
> adopting.

---

## Table of contents

- [Why AutoAnalyst](#why-autoanalyst)
- [Installation](#installation)
- [Quickstart](#quickstart)
- [What it produces](#what-it-produces)
- [Supported inputs](#supported-inputs)
- [Python API](#python-api)
- [Command-line interface](#command-line-interface)
- [Configuration](#configuration)
- [Scope and limitations](#scope-and-limitations)
- [Statistical safeguards](#statistical-safeguards)
- [Privacy and security](#privacy-and-security)
- [Development](#development)
- [Roadmap](#roadmap)
- [Citation](#citation)
- [License](#license)

---

## Why AutoAnalyst

Most "automated EDA" tools stop at `df.describe()`. AutoAnalyst is designed for
analysts who need a **defensible, reproducible artifact** — not a notebook they
have to reconstruct.

It is built around five principles:

1. **Local-first.** No data leaves the machine. No external AI call is required
   for any core function.
2. **Non-destructive.** Cleaning returns a copy. The original DataFrame is never
   mutated (verified by test).
3. **Honest about uncertainty.** Correlations are reported with sample sizes.
   Outliers are flagged, not removed. Quality scores disclose their weighting.
4. **Structured results, not loose dictionaries.** Every analysis step returns a
   typed dataclass, not an ad-hoc dict.
5. **Explicit over automatic.** Machine learning and AI interpretation are not
   triggered by default. Statistical testing is opt-in.

If you need something that turns a file into a chart grid with no caveats,
AutoAnalyst is not the right tool. If you need something that produces a report
you can hand to a reviewer with its assumptions intact, keep reading.

---

## Installation

Requires **Python 3.10+**.

### From source (current)

```bash
git clone <https://github.com/harrisonokoth/autoanalyst > autoanalyst
cd autoanalyst
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (Git Bash / PowerShell)
source .venv/Scripts/activate

python -m pip install --upgrade pip
pip install -e ".[all,dev]"

Extras
AutoAnalyst keeps heavy dependencies optional. Install only what you need:

Extra	Provides	Typical use
(core)	pandas, numpy	Loading, profiling, cleaning, basic stats
statistics	scipy, statsmodels	Correlations (Spearman/Kendall), t-tests, regression
visualization	matplotlib, seaborn	Chart generation
excel	openpyxl	.xlsx input
parquet	pyarrow	.parquet / .feather input
dev	pytest, ruff, mypy, build	Running tests, linting, building distributions
all	Everything above	Most users
Minimal install (no charts, no inferential statistics):

bash
pip install -e .
Full install:

bash
pip install -e ".[all,dev]"
Verifying the install
bash
python -c "import autoanalyst; print(autoanalyst.__version__)"
# 0.1.0

pytest -q
# 9 passed
Quickstart
From a CSV file
python
from autoanalyst import Analyst

result = Analyst("data.csv").run()

print(result.summary())
result.export("report.html")
result.export_json("results.json")
From a DataFrame
python
import pandas as pd
from autoanalyst import Analyst

df = pd.read_excel("survey.xlsx", sheet_name="responses")
result = Analyst(df).run()

# Your original df is unchanged.
assert len(df) == result.overview.n_rows or df.isna().any().any()
With explicit configuration
python
from autoanalyst import Analyst

result = Analyst(
    "data.csv",
    config={
        "clean": True,
        "missing_strategy": "median",
        "correlation_method": "spearman",
        "output_dir": "reports/run_2026_01",
        "run_visualizations": True,
        "run_insights": True,
    },
).run()

print(result.summary())
result.export("reports/run_2026_01/report.html")
Inspecting structured results
python
# Everything below is a typed dataclass, not a dict.
result.overview           # DatasetOverview: n_rows, n_cols, duplicates, candidate keys
result.profiles           # list[ColumnProfile]: role, missing %, stats per column
result.quality            # QualityReport: score + component breakdown + warnings
result.correlations       # list[CorrelationEntry]: coefficient, n, method
result.outliers           # list[OutlierReport]: IQR and z-score flags
result.insights           # list[Insight]: title, description, evidence, severity, next step
result.missing_values     # dict[str, float]: column -> missing %
result.cleaning_log       # CleaningLog: every operation applied (if clean=True)
What it produces
Running .run() generates:

DatasetOverview — rows, columns, memory, duplicate count, inferred column
roles, candidate primary keys.

Per-column profiles — dtype, inferred role (numeric / categorical /
datetime / text / identifier / constant / unknown), missing %, unique
count, top value, plus distribution statistics for numeric columns (mean,
median, std, quartiles, skew, kurtosis).

Quality report — a 0–100 composite score with four components
(completeness, uniqueness, validity, consistency) and explicit weighting.

Outlier flags — IQR and z-score per numeric column. Flagged ≠ wrong.

Correlations — pairwise coefficients with sample sizes and method.

Insights — rule-based observations, each with evidence, severity, and a
recommended next step.

Charts (optional) — missingness bar chart, histograms, category bar charts,
correlation heatmap. Saved as PNG.

HTML report — a standalone report containing all of the above, with a
methodology and limitations section. No external assets required.

JSON export — the same structured data, JSON-serializable, with ISO
timestamps.

Markdown export — a condensed insights-focused report.

Supported inputs
AutoAnalyst detects format from the file extension. Analyst(path) and
load_dataframe(path) both dispatch correctly without you specifying the format.

Format	Extension	Extra required
CSV	.csv	—
TSV	.tsv	—
Excel (modern)	.xlsx	autoanalyst[excel]
Excel (legacy)	.xls	xlrd
JSON (records)	.json	—
JSON Lines	.jsonl	—
Parquet	.parquet	autoanalyst[parquet]
Feather	.feather	autoanalyst[parquet]
Pickle	.pkl, .pickle	⚠️ explicit allow_pickle=True required
SPSS	.sav	pyreadstat
Stata	.dta	—
You can also pass a pandas.DataFrame directly, or any object exposing
.to_pandas() (a duck-typed bridge for Polars and similar).

When extension detection is wrong
python
from autoanalyst.io import load_dataframe

df, info = load_dataframe("data.dat", fmt="csv", delimiter=";", encoding="latin-1")
print(info)  # LoadInfo(source=..., format='csv', n_rows=..., n_cols=...)
Python API
The public surface is small by design.

Analyst(source, config=None)
source may be a path, a DataFrame, or an object with .to_pandas().

Analyst.run(**overrides) -> AnalysisResult
Runs the configured pipeline and returns an AnalysisResult. Keyword overrides
are applied to a copy of the config for that run only.

python
result = Analyst("data.csv").run(
    run_visualizations=False,
    run_statistics=True,         # planned; see limitations
    missing_strategy="mode",
)
AnalysisResult
Attribute	Type	Description
.overview	DatasetOverview	Dimensions, memory, duplicates, roles
.profiles	list[ColumnProfile]	Per-column statistics
.quality	QualityReport | None	Composite score + breakdown
.correlations	list[CorrelationEntry]	Pairwise coefficients
.outliers	list[OutlierReport]	Per-column outlier flags
.insights	list[Insight]	Evidence-backed observations
.missing_values	dict[str, float]	Column → missing %
.cleaning_log	CleaningLog | None	Operations applied (if cleaned)
.artifacts	dict[str, str]	Generated chart file paths
.summary()	str	Human-readable summary
.export(path)	str	Write HTML report
.export_json(path)	str	Write JSON export
AnalystConfig
Every field is validated on construction. Unknown keys raise ConfigError.

python
from autoanalyst import AnalystConfig

cfg = AnalystConfig(
    clean=True,
    missing_strategy="median",
    correlation_method="spearman",
    alpha=0.05,
    confidence=0.95,
    missing_warn_pct=20.0,
    missing_high_pct=50.0,
    outlier_zscore=3.0,
    output_dir="reports",
    report_format="html",
    random_seed=42,
)
Full field list is in autoanalyst/config.py.

Convenience functions
python
from autoanalyst.core import analyze, profile

result = analyze("data.csv", run_visualizations=False)
result = profile("data.csv")  # fast: profiling only
Command-line interface
Installed as autoanalyst (or python -m autoanalyst.cli).

bash
# Full analysis → HTML report
autoanalyst analyze data.csv

# Explicit output directory, JSON export
autoanalyst analyze data.csv --report json --output reports/

# Clean missing values, skip charts
autoanalyst analyze data.csv --clean --missing median --no-charts

# Profile only (fast, no charts, no quality)
autoanalyst profile data.csv

# Version
autoanalyst --version
Exit codes: 0 success, 1 analysis error (invalid input, unsupported format),
2 usage error.

The analyze command accepts any format load_dataframe supports — Excel,
Parquet, etc. — because it delegates to Analyst(path).

Configuration
Configuration is a validated AnalystConfig dataclass. You can pass a dict or a
config object to Analyst(...). There is no YAML/JSON file loader in v0.1.0 —
that's a planned extension.

Missing-data strategies
Strategy	Behavior
"none" (default)	Do not modify data
"drop_rows"	Remove rows with any missing value
"drop_cols"	Remove columns with any missing value
"mean"	Impute numeric columns with mean
"median"	Impute numeric columns with median
"mode"	Impute any column with mode
Imputation limitation: none of these methods distinguish MCAR / MAR / MNAR.
Mean/median imputation assumes the missing values are like the observed values,
which is often false. The cleaning log records exactly what was applied; the
report does not claim imputation is unbiased. For survey or clinical data with
non-random missingness, use multiple imputation externally and pass the
completed data to Analyst.

Statistical thresholds
Field	Default	Meaning
missing_warn_pct	20.0	Missing % above this raises a warning
missing_high_pct	50.0	Missing % above this is critical
outlier_zscore	3.0	Z-score magnitude for outlier flagging
alpha	0.05	Significance level for tests (planned)
confidence	0.95	CI level (planned)
correlation_method	"pearson"	pearson, spearman, kendall
Scope and limitations
This section is deliberately long. Automated analysis is easy to over-trust, and
the README is the right place to be explicit.

Implemented
Unified loading for CSV, TSV, Excel, JSON, JSONL, Parquet, Feather, SPSS, Stata.

Automatic column role inference (numeric / categorical / datetime / text /
identifier / constant).

Descriptive statistics per numeric column (mean, median, std, quartiles, IQR,
skew, kurtosis).

Missingness analysis with configurable thresholds.

Duplicate row detection.

Data quality score with disclosed weighting and limitations.

Outlier detection (IQR, z-score).

Cleaning: column name normalization, missing-data handling, non-destructive.

Correlation (Pearson; Spearman/Kendall via [statistics] extra).

Rule-based insights with evidence and recommended next steps.

Chart generation (matplotlib): missingness, histograms, category bars,
correlation heatmap.

HTML report, JSON export, Markdown export.

CLI: analyze, profile, --version.

9-test suite covering core workflows including non-mutation guarantee.

Not implemented (do not expect these to work)
Machine learning pipelines. run_machine_learning is accepted as a config
flag but is currently a no-op. No model training occurs.

AI-assisted interpretation. run_ai_insights and the AI config flags are
placeholders for a future provider-independent adapter. No provider is wired.

Survey weights, clustering, stratification. Weighted descriptive statistics
and design-corrected variances are not implemented. Do not use AutoAnalyst as a
substitute for a proper survey package (e.g. samplics, survey).

PDF and Excel report export. Only HTML, JSON, Markdown are implemented.

Statistical tests inside Analyst.run(). The statistics module provides
t_test_independent, chi_square, and linear_regression as standalone
functions. They are not automatically invoked or included in the report.

Time-series analysis, forecasting, change-point detection.

Causal inference. AutoAnalyst does not claim or support any causal analysis.

Plugin discovery. No entry-point mechanism is wired.

Assumptions the code cannot verify
Normality for parametric tests is not checked automatically.

Independence of observations is assumed, never verified.

Variance homogeneity is not verified for t-tests (Welch is the default).

Linearity is assumed for linear regression diagnostics.

Missingness mechanism (MCAR/MAR/MNAR) is not assessable from data alone.

Where these matter, the code emits caveats rather than claims. A result that
says "Welch t-test, p = 0.03" also carries the note that normality was not
checked. This is deliberate.

Known limitations
Pairwise-complete correlations can be biased under non-random missingness.

Quality score is a heuristic. Semantic errors (e.g. a "gender" column that
says "yes"/"no") are invisible to it.

Outlier flags are not verdicts. They use IQR and z-score, both of which
assume roughly symmetric distributions; skewed data will over-flag. The
recommended next step is always "inspect", not "remove".

Insights are rule-based. They are deterministic and reproducible, but they
are not exhaustive — the absence of an insight does not mean the data is clean.

Large datasets: profiling is O(n) in rows, correlations O(k²) in numeric
columns, charts render the full column (no sampling). A 10M-row file will
work but is slow; a 5,000-column file will exhaust memory in the correlation
matrix. Chunked reading is supported at the load_dataframe level but not yet
wired into Analyst.

Statistical safeguards
AutoAnalyst is designed around the assumption that most automated statistical
output should not be trusted without review. Specific safeguards:

Sample sizes are always reported alongside coefficients and test statistics.

Effect sizes accompany p-values in the statistics module (Cohen's d,
Cramér's V, R²).

Outliers are flagged, never silently removed. The cleaning engine has no
"remove outliers" strategy by design.

Cleaning logs every operation, so a cleaning step is never hidden.

Charts use honest axes. No truncated y-axes to exaggerate differences.

Correlations are labeled "correlation", never "relationship" or "effect".

If you use AutoAnalyst in research, the methodology section of the HTML report
should accompany any published result. It reproduces the exact config used and
documents every assumption the code did not verify.

Privacy and security
All processing is local. No network calls, no telemetry, no phone-home.

No AI is used for core analysis. The AI flags are placeholders.

Pickle files are gated. Loading a .pkl file requires allow_pickle=True
because unpickling is equivalent to running arbitrary code.

Sensitive column detection is not implemented in v0.1.0. If you analyze
PII-bearing data, review the HTML report before sharing it — it contains
column names, top categorical values, and sample outlier indices.

Reports embed raw values for top categorical frequency and outlier indices.
For datasets with identifying information, do not distribute the HTML report
without review.

API keys are not read, logged, or required anywhere in v0.1.0.

Report security issues privately — see SECURITY.md (to be added; contact the
maintainer listed in pyproject.toml).

Development
bash
# Environment
python -m venv .venv
source .venv/Scripts/activate      # Windows
# source .venv/bin/activate        # Linux / macOS
pip install -e ".[all,dev]"

# Tests
pytest -q
pytest --cov=autoanalyst --cov-report=term-missing

# Lint and type-check
ruff check src tests
mypy src/autoanalyst

# Build distributions
python -m build
twine check dist/*
Project layout
text
autoanalyst/
├── pyproject.toml
├── README.md
├── LICENSE
├── CHANGELOG.md
├── src/autoanalyst/
│   ├── analyst.py          # Orchestrator (Analyst.run)
│   ├── config.py           # AnalystConfig dataclass
│   ├── result.py           # AnalysisResult + per-step dataclasses
│   ├── exceptions.py       # Domain exceptions
│   ├── io/                 # Unified data loading
│   ├── profiling/          # Column + dataset profiling
│   ├── quality/            # Quality scoring, outlier detection
│   ├── cleaning/           # Non-destructive cleaning
│   ├── statistics/         # Correlations, tests, regression
│   ├── visualization/      # Chart generation
│   ├── insights/           # Rule-based insight engine
│   ├── reporting/          # HTML/JSON/Markdown writers
│   ├── cli/                # argparse-based CLI
│   └── utils/              # json_safe, require
├── tests/
│   ├── conftest.py
│   └── unit/test_core.py
└── examples/
    └── basic_analysis.py
Each module has one responsibility and no circular imports. Extending the pipeline
means adding a module, adding a config flag, and calling it from Analyst.run.
Adding a new insight rule means adding one block to insights.generate_insights.

Roadmap
Ordered by what would most improve the project, not by what's easiest.

result.cleaned_dataframe — expose the cleaned frame on the result so
users can write it out without re-running the cleaner.

Auto statistical test selection — when run_statistics=True, pick a test
from the column roles (t-test for numeric + binary, chi-square for 2
categoricals), populate result.statistics, and add a report section.

CI matrix — GitHub Actions on Python 3.11/3.12/3.13 × Linux/Windows/macOS,
plus ruff and mypy gates.

Docs site — MkDocs with an API reference, tutorials, and a worked example
on a public dataset (not synthetic).

PDF export — via weasyprint as an optional extra.

Survey module — weighted descriptives, design-corrected proportions, and
a documented boundary: anything beyond design-based variance is out of scope.

AI interpretation adapter — provider-independent interface, disabled by
default, requires explicit consent=True and send_raw_data=False (aggregate
statistics only). This is deliberately last.

Nothing on this list is started. If you need one of them, open an issue rather
than assuming it's in progress.

Citation
If you use AutoAnalyst in a research context, cite it as:

bibtex
@software{autoanalyst2026,
  title  = {AutoAnalyst: An Extensible Automated Data Analysis Framework},
  author = {AutoAnalyst Contributors},
  year   = {2026},
  version = {0.1.0},
  url    = {https://github.com/harrisonokoth/autoanalyst},
  note   = {Local-first Python package for automated profiling, quality
            assessment, cleaning, exploratory statistics, and reporting.}
}
A CITATION.cff file will be added alongside the first tagged release.

License
MIT. See LICENSE.

Acknowledgments
AutoAnalyst builds directly on the Python scientific stack — pandas, NumPy,
SciPy, statsmodels, scikit-learn (planned), and matplotlib. Their maintainers do
the hard work; this package is orchestration and opinionation on top.



