"""End-to-end example on a real CSV file.

Usage:
    python examples/basic_analysis.py                    # uses data.csv in cwd
    python examples/basic_analysis.py path/to/file.csv   # explicit path
"""
import sys
from pathlib import Path

import pandas as pd

from autoanalyst import Analyst

csv_path = sys.argv[1] if len(sys.argv) > 1 else "autoanalyst_complex_test_dataset.csv"

if not Path(csv_path).exists():
    sys.exit(
        f"File not found: {csv_path}\n"
        f"Usage: python examples/basic_analysis.py [path/to/file.csv]"
    )

df = pd.read_csv(csv_path)
print(f"Loaded {len(df):,} rows x {df.shape[1]} cols from {csv_path}")
print(df.dtypes.to_string())
print()

result = Analyst(
    df,
    config={
        "clean": True,
        "missing_strategy": "median",
        "output_dir": "example_out",
    },
).run()

print(result.summary())

out_dir = Path("example_out")
out_dir.mkdir(exist_ok=True)
result.export(str(out_dir / "report.html"))
result.export_json(str(out_dir / "results.json"))
print(f"Wrote {out_dir}/report.html and {out_dir}/results.json")