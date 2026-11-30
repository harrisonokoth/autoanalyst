# AutoAnalyst

### From raw data to meaningful insights.

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Cross--platform-lightgrey)]()
[![Architecture](https://img.shields.io/badge/Architecture-Modular-blue)]()
[![Data Processing](https://img.shields.io/badge/Processing-Local--First-success)]()

**AutoAnalyst** is an extensible, local-first Python framework for automated data profiling, data quality assessment, data cleaning, exploratory data analysis, statistical exploration, visualization, and analytical reporting.

It transforms raw tabular datasets into structured analytical results and professional reports, helping data scientists, researchers, analysts, and organizations understand their data more efficiently.

AutoAnalyst is designed around reproducibility, statistical transparency, data privacy, and extensibility.

> **Current release: 0.1.0 — MVP**
>
> This release provides the foundational analytical pipeline. Advanced capabilities such as automated machine learning, AI-powered interpretation, complex survey analysis, and forecasting are planned extensions, not current features.

---

## Table of Contents

- [Overview](#overview)
- [Why AutoAnalyst](#why-autoanalyst)
- [Core Capabilities](#core-capabilities)
- [Architecture](#architecture)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Supported Data Formats](#supported-data-formats)
- [Analytical Outputs](#analytical-outputs)
- [Command-Line Interface](#command-line-interface)
- [Configuration](#configuration)
- [Data Quality and Statistical Methodology](#data-quality-and-statistical-methodology)
- [Privacy and Security](#privacy-and-security)
- [Limitations](#limitations)
- [Development Setup](#development-setup)
- [Testing](#testing)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [Citation](#citation)
- [License](#license)

---

## Overview

Data analysis often involves repetitive tasks:

- Inspecting datasets.
- Identifying variable types.
- Measuring missingness.
- Detecting duplicate records.
- Assessing data quality.
- Calculating descriptive statistics.
- Exploring correlations.
- Identifying potential outliers.
- Generating visualizations.
- Preparing analytical reports.

AutoAnalyst brings these routine activities into one reusable Python framework.

Instead of repeatedly writing the same analytical code for every dataset, users can run a consistent workflow and obtain structured results.

### Analytical workflow

```text
          RAW DATA
              |
              v
       DATA INGESTION
              |
              v
       DATA PROFILING
              |
              v
      DATA QUALITY CHECKS
              |
              v
      DATA PREPROCESSING
              |
              v
   EXPLORATORY DATA ANALYSIS
              |
              v
    STATISTICAL EXPLORATION
              |
              v
       VISUALIZATION
              |
              v
      AUTOMATED INSIGHTS
              |
              v
       REPORT GENERATION
              |
              v
      ANALYTICAL OUTPUTS
```

---

## Why AutoAnalyst?

AutoAnalyst aims to make routine data analysis more consistent, reproducible, and accessible.

### 1. Local-first processing

Core analysis runs locally on the user's machine.

No external AI API, cloud account, or internet connection is required for the core analytical workflow.

### 2. Reproducible analysis

Analytical operations are designed to produce structured results that can be inspected, exported, and reproduced.

### 3. Non-destructive cleaning

Cleaning operations should preserve the original input data and record transformations rather than silently modifying source records.

### 4. Statistical transparency

Results should include relevant sample sizes, analytical methods, and methodological limitations.

### 5. Modular architecture

Individual analytical components can be extended without redesigning the entire package.

### 6. Practical reporting

Analysis results can be exported into reusable formats suitable for further examination and communication.

---

## Core Capabilities

The following capabilities describe the current foundational implementation.

| Module | Capability | Status |
|---|---|---|
| Data ingestion | Multiple tabular formats | Implemented |
| Profiling | Dataset and column profiling | Implemented |
| Data quality | Missingness and duplicate checks | Implemented |
| Data quality | Heuristic quality scoring | Implemented |
| Cleaning | Non-destructive preprocessing | Implemented |
| Statistics | Descriptive statistics | Implemented |
| Statistics | Correlation analysis | Implemented |
| Outlier detection | IQR and Z-score | Implemented |
| Insights | Rule-based analytical observations | Implemented |
| Visualization | Basic automated charts | Implemented |
| Reporting | HTML reports | Implemented |
| Reporting | JSON and Markdown exports | Implemented |
| CLI | Analysis and profiling commands | Implemented |
| Machine learning | Automated predictive pipelines | Planned |
| AI interpretation | External and local model adapters | Planned |
| Survey analytics | Complex survey design support | Planned |
| Time series | Forecasting and advanced analysis | Planned |
| PDF and Excel reporting | Dedicated export engines | Planned |

Feature availability is determined by the installed release and optional dependencies.

---

## Architecture

AutoAnalyst uses a modular `src`-based Python package architecture.

```text
autoanalyst/
│
├── pyproject.toml
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CONTRIBUTING.md
├── SECURITY.md
│
├── src/
│   └── autoanalyst/
│       ├── __init__.py
│       ├── version.py
│       ├── exceptions.py
│       ├── config.py
│       ├── result.py
│       ├── analyst.py
│       ├── core.py
│       │
│       ├── io/
│       ├── profiling/
│       ├── quality/
│       ├── cleaning/
│       ├── statistics/
│       ├── visualization/
│       ├── insights/
│       ├── reporting/
│       ├── cli/
│       └── utils/
│
├── tests/
│   ├── conftest.py
│   └── unit/
│
└── examples/
    └── basic_analysis.py
```

### Module responsibilities

| Module | Responsibility |
|---|---|
| `io` | Data loading and format handling |
| `profiling` | Dataset and variable profiling |
| `quality` | Data quality assessment and outlier screening |
| `cleaning` | Data cleaning and preprocessing |
| `statistics` | Statistical calculations and analytical methods |
| `visualization` | Charts and graphical representations |
| `insights` | Rule-based analytical observations |
| `reporting` | HTML, JSON, and Markdown reports |
| `cli` | Command-line functionality |
| `utils` | Shared internal utilities |

The architecture is intended to support future expansion without compromising the simplicity of the public API.

---

## Installation

### Requirements

- Python 3.10 or newer.
- pip.
- A supported operating system: Windows, Linux, or macOS.

### 1. Clone the repository

```bash
git clone https://github.com/harrisonokoth/autoanalyst.git

cd autoanalyst
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows — Git Bash:**

```bash
source .venv/Scripts/activate
```

**Windows — PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

### 4. Upgrade pip

```bash
python -m pip install --upgrade pip
```

### 5. Install AutoAnalyst

Minimal installation:

```bash
pip install -e .
```

Full development installation:

```bash
pip install -e ".[all,dev]"
```

The optional dependency groups depend on the extras declared in `pyproject.toml`.

### 6. Verify installation

```bash
python -c "import autoanalyst; print(autoanalyst.__version__)"
```

---

## Quick Start

### Analyze a CSV dataset

```python
from autoanalyst import Analyst

# Initialize the analyst
analyst = Analyst("dataset.csv")

# Execute analysis
result = analyst.run()

# Display summary
print(result.summary())

# Export reports
result.export("analysis_report.html")

result.export_json("analysis_results.json")
```

### Analyze a pandas DataFrame

```python
import pandas as pd

from autoanalyst import Analyst

# Load data
df = pd.read_csv("dataset.csv")

# Initialize analysis
analyst = Analyst(df)

# Run analysis
result = analyst.run()

# Inspect results
print(result.summary())
```

### Analyze and clean data

```python
from autoanalyst import Analyst

result = Analyst("dataset.csv").run(
    clean=True,
    missing_strategy="median"
)

print(result.summary())
```

The original input should remain unchanged. Inspect the cleaning log and resulting data before using cleaned data in subsequent analyses.

---

## Usage

### 1. Dataset overview

```python
from autoanalyst import Analyst

result = Analyst("dataset.csv").run()

print(result.overview)
```

The overview provides information about:

- Dataset dimensions.
- Number of records.
- Number of variables.
- Memory consumption.
- Duplicate records.
- Inferred variable roles.

### 2. Column profiling

```python
for profile in result.profiles:
    print(profile)
```

Column profiling examines:

- Data types.
- Missing values.
- Unique values.
- Variable roles.
- Numerical distributions.
- Categorical frequencies.

### 3. Data quality assessment

```python
print(result.quality)
```

The quality assessment evaluates selected data quality dimensions and provides warnings where potential issues are identified.

### 4. Missing values

```python
print(result.missing_values)
```

This provides missing-value percentages by column.

### 5. Correlation analysis

```python
for correlation in result.correlations:
    print(correlation)
```

Correlation analysis provides coefficients and corresponding sample sizes.

Pearson correlation is part of the core functionality. Spearman and Kendall support depends on the optional statistics installation and the implemented configuration.

### 6. Outlier assessment

```python
for outlier in result.outliers:
    print(outlier)
```

Outlier screening uses statistical thresholds to identify observations requiring further investigation.

Outliers are flagged, not automatically removed.

### 7. Automated insights

```python
for insight in result.insights:
    print(insight.title)
    print(insight.description)
    print(insight.recommendation)
```

Insights are generated using deterministic rules and available analytical evidence.

### 8. Export results

```python
# HTML report
result.export("report.html")

# JSON report
result.export_json("results.json")
```

The reporting implementation also provides Markdown export.

---

## Supported Data Formats

AutoAnalyst supports the following input formats through its data-loading layer.

| Format | Extension | Dependency |
|---|---|---|
| CSV | `.csv` | Core |
| TSV | `.tsv` | Core |
| JSON | `.json` | Core |
| JSON Lines | `.jsonl` | Core |
| Excel | `.xlsx` | openpyxl |
| Legacy Excel | `.xls` | xlrd |
| Parquet | `.parquet` | pyarrow |
| Feather | `.feather` | pyarrow |
| SPSS | `.sav` | pyreadstat |
| Stata | `.dta` | pandas support |
| Pickle | `.pkl`, `.pickle` | Core, explicit opt-in |

Pickle loading requires explicit permission because unpickling untrusted files can execute arbitrary code.

### DataFrame support

```python
import pandas as pd

from autoanalyst import Analyst

df = pd.read_csv("dataset.csv")

result = Analyst(df).run()
```

Objects exposing a compatible `.to_pandas()` method can also be supported through the ingestion interface.

---

## Analytical Outputs

An analysis returns an `AnalysisResult` object.

The current public result interface includes:

| Attribute / Method | Description |
|---|---|
| `overview` | Dataset overview |
| `profiles` | Column-level profiling |
| `quality` | Data quality report |
| `correlations` | Correlation results |
| `outliers` | Outlier assessments |
| `insights` | Rule-based insights |
| `missing_values` | Missing-value percentages |
| `cleaning_log` | Applied cleaning operations |
| `artifacts` | Generated visualization paths |
| `summary()` | Human-readable summary |
| `export()` | HTML report export |
| `export_json()` | JSON export |

Availability of optional result fields depends on the analysis configuration.

---

## Command-Line Interface

AutoAnalyst provides a command-line interface for routine analytical workflows.

### Run a complete analysis

```bash
autoanalyst analyze dataset.csv
```

### Specify report output

```bash
autoanalyst analyze dataset.csv --report html --output reports/
```

### Clean missing values

```bash
autoanalyst analyze dataset.csv --clean --missing median
```

### Skip chart generation

```bash
autoanalyst analyze dataset.csv --no-charts
```

### Profile a dataset

```bash
autoanalyst profile dataset.csv
```

### Display version

```bash
autoanalyst --version
```

The CLI accepts the supported input formats through the common data-loading interface.

---

## Configuration

AutoAnalyst uses a validated `AnalystConfig` configuration object.

Example:

```python
from autoanalyst import Analyst, AnalystConfig

config = AnalystConfig(
    clean=False,
    missing_strategy="none",
    correlation_method="pearson",
    alpha=0.05,
    confidence=0.95,
    missing_warn_pct=20.0,
    missing_high_pct=50.0,
    outlier_zscore=3.0,
    output_dir="reports",
    report_format="html",
    random_seed=42,
)

result = Analyst(
    "dataset.csv",
    config=config
).run()
```

Configuration options should be checked against the actual fields supported by the installed release.

### Missing-value strategies

| Strategy | Behavior |
|---|---|
| `none` | Preserve missing values |
| `drop_rows` | Remove rows containing missing values |
| `drop_cols` | Remove columns containing missing values |
| `mean` | Impute numeric values using the mean |
| `median` | Impute numeric values using the median |
| `mode` | Impute using the most frequent value |

Imputation is not automatically unbiased. Users should consider the underlying missingness mechanism and the objectives of their analysis before selecting a strategy.

---

## Data Quality and Statistical Methodology

AutoAnalyst is designed to provide analytical support, not to replace statistical judgement.

### Missingness

Missing values are reported using counts and percentages.

Missingness patterns may influence the validity of subsequent analyses.

### Duplicates

Fully duplicated rows are distinguished from repeated identifiers.

Repeated identifiers do not necessarily represent duplicated observations.

### Outliers

The current implementation supports IQR and Z-score-based screening.

Outlier detection is exploratory. Flagged observations should be investigated before any exclusion or transformation.

### Correlations

Correlation coefficients describe statistical association, not causation.

Pairwise complete observations may produce different sample sizes for different variable pairs.

### Quality scores

The data quality score is a configurable heuristic.

It should not be interpreted as a universal certification of dataset quality.

### Statistical testing

Standalone statistical functions may be available through the statistics module. They are not automatically selected and executed as part of the standard analysis pipeline in this release.

Users should verify assumptions, sample sizes, and methodology before reporting inferential results.

---

## Privacy and Security

Privacy is a central design principle of AutoAnalyst.

### Local processing

Core data analysis is performed locally.

The current release does not require external AI services or transmit datasets to a remote analytical service.

### No mandatory API keys

No external AI API key is required.

### Pickle security

Pickle files can execute arbitrary code when loaded.

Only load pickle files from trusted sources and explicitly enable pickle loading when required.

### Sensitive information

Generated reports can contain column names, category frequencies, and other dataset-derived information.

Review reports before sharing them, particularly when working with personal, health, financial, or otherwise confidential information.

### Responsible use

Users remain responsible for:

- Appropriate data access permissions.
- Data protection obligations.
- Reviewing generated reports.
- Verifying analytical findings.
- Protecting exported files.
- Applying appropriate research ethics and statistical methodology.

For security vulnerabilities, please use the private reporting procedure documented in `SECURITY.md` once configured.

---

## Limitations

AutoAnalyst 0.1.0 is a foundational release.

The following features are not currently implemented as complete end-to-end capabilities:

- Automated machine learning pipelines.
- AI-powered interpretation.
- Survey weighting and complex survey design analysis.
- Time-series forecasting.
- Causal inference.
- Advanced predictive modelling.
- Automated statistical test selection.
- PDF report generation.
- Excel report generation.
- Fully implemented plugin discovery.
- Distributed or out-of-memory processing.

Some configuration flags or architectural extension points may exist for future capabilities. Their presence does not mean that the corresponding functionality is available.

### Performance considerations

Correlation analysis can become expensive as the number of numerical variables increases.

Visualization of very large datasets may also require substantial memory and processing time.

For large-scale analytical workloads, assess resource requirements before running a complete analysis.

---

## Development Setup

Contributions and development work are welcome.

### 1. Clone the repository

```bash
git clone https://github.com/harrisonokoth/autoanalyst.git

cd autoanalyst
```

### 2. Create an environment

```bash
python -m venv .venv
```

Activate it using the instructions under [Installation](#installation).

### 3. Install development dependencies

```bash
pip install -e ".[all,dev]"
```

### 4. Run tests

```bash
pytest -q
```

### 5. Run linting

```bash
ruff check src tests
```

### 6. Run type checking

```bash
mypy src/autoanalyst
```

### 7. Build distributions

```bash
python -m build
```

### 8. Validate distributions

```bash
twine check dist/*
```

---

## Testing

AutoAnalyst uses pytest for automated testing.

The test suite should cover:

- Data ingestion.
- Dataset profiling.
- Missing-value detection.
- Duplicate detection.
- Data quality assessment.
- Cleaning operations.
- Correlation analysis.
- Outlier screening.
- Result serialization.
- Report generation.
- CLI behavior.
- Error handling.
- Optional dependency behavior.

Run the tests:

```bash
pytest -v
```

For coverage:

```bash
pytest --cov=autoanalyst --cov-report=term-missing
```

Test results should be verified against the current source code before being used in release announcements or documentation badges.

---

## Roadmap

AutoAnalyst is intended to evolve into a comprehensive analytical framework.

The following roadmap represents planned development, not currently available functionality.

### Phase 1 — Core analytics

- [x] Foundational package architecture.
- [x] Data ingestion.
- [x] Dataset profiling.
- [x] Missing-value assessment.
- [x] Duplicate detection.
- [x] Basic data quality scoring.
- [x] Descriptive statistics.
- [x] Correlation analysis.
- [x] Outlier screening.
- [x] Rule-based insights.
- [x] HTML reporting.
- [x] JSON export.
- [x] CLI foundation.

### Phase 2 — Advanced data analysis

- [ ] Expanded statistical methods.
- [ ] Advanced data validation.
- [ ] Enhanced cleaning workflows.
- [ ] More visualization types.
- [ ] Improved analytical summaries.
- [ ] Better performance for large datasets.
- [ ] Expanded integration tests.

### Phase 3 — Research analytics

- [ ] Survey data analysis.
- [ ] Weighted descriptive statistics.
- [ ] Likert-scale analysis.
- [ ] Reliability analysis.
- [ ] Epidemiological measures.
- [ ] Research-oriented report templates.

### Phase 4 — Predictive analytics

- [ ] Classification.
- [ ] Regression modelling.
- [ ] Clustering.
- [ ] Model evaluation.
- [ ] Feature importance.
- [ ] Time-series analysis.
- [ ] Forecasting.

### Phase 5 — Intelligent analytics

- [ ] Provider-independent AI adapters.
- [ ] Optional AI-assisted interpretation.
- [ ] Advanced automated insight generation.
- [ ] Plugin architecture.
- [ ] Interactive reporting.

### Phase 6 — Production ecosystem

- [ ] Comprehensive cross-platform CI.
- [ ] Stable public API.
- [ ] Expanded documentation.
- [ ] Performance benchmarking.
- [ ] PyPI distribution.
- [ ] Versioned documentation.
- [ ] Long-term compatibility policy.

---

## Contributing

Contributions are welcome.

You can contribute through:

- Bug reports.
- Feature requests.
- Documentation improvements.
- Statistical method implementations.
- Performance improvements.
- Test coverage.
- New integrations.
- Code reviews.

### Contribution workflow

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Add or update tests.
5. Run the test suite.
6. Commit your changes.
7. Submit a pull request.

Use descriptive commit messages and include relevant tests for new functionality.

For major changes, open an issue first to discuss the proposed implementation.

---

## Citation

If you use AutoAnalyst in academic or research work, please cite the software and its corresponding release.

```bibtex
@software{okoth2026autoanalyst,
  title   = {AutoAnalyst: An Extensible Automated Data Analysis Framework},
  author  = {Okoth, Harrison},
  year    = {2026},
  version = {0.1.0},
  url     = {https://github.com/harrisonokoth/autoanalyst}
}
```

Please use the appropriate version number when citing a different release.

---

## License

AutoAnalyst is distributed under the MIT License.

You are free to use, modify, distribute, and build upon this software in accordance with the terms of the license.

See the [LICENSE](LICENSE) file for details.

---

## Acknowledgements

AutoAnalyst builds upon the Python scientific computing ecosystem.

We acknowledge the maintainers and contributors of:

- [Python](https://www.python.org/)
- [pandas](https://pandas.pydata.org/)
- [NumPy](https://numpy.org/)
- [SciPy](https://scipy.org/)
- [statsmodels](https://www.statsmodels.org/)
- [Matplotlib](https://matplotlib.org/)
- [Seaborn](https://seaborn.pydata.org/)
- [scikit-learn](https://scikit-learn.org/)

Their work makes modern data science and scientific computing accessible to the wider community.

---

## Project

**AutoAnalyst**

*From raw data to meaningful insights.*

Developed and maintained by **Harrison Okoth** and future contributors.

GitHub: https://github.com/harrisonokoth/autoanalyst

Issues and contributions are welcome.
