"""Chart generation. Matplotlib is optional."""
from __future__ import annotations

import os

import pandas as pd

from autoanalyst.config import AnalystConfig
from autoanalyst.result import ColumnProfile
from autoanalyst.utils import require


def _mpl():
    require("matplotlib", "visualizations", "visualization")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def generate_charts(
    df: pd.DataFrame, profiles: list[ColumnProfile],
    config: AnalystConfig, out_dir: str,
) -> dict[str, str]:
    """Generate and save charts. Returns {name: path}."""
    plt = _mpl()
    os.makedirs(out_dir, exist_ok=True)
    artifacts: dict[str, str] = {}

    numeric = [p for p in profiles if p.role == "numeric"]
    categorical = [p for p in profiles if p.role == "categorical"]

    # Missingness bar chart
    if any(p.missing > 0 for p in profiles):
        miss = {p.name: p.missing_pct for p in profiles if p.missing > 0}
        fig, ax = plt.subplots(figsize=(8, max(3, 0.3 * len(miss))))
        ax.barh(list(miss.keys()), list(miss.values()), color="#c0504d")
        ax.set_xlabel("Missing %")
        ax.set_title("Missing values by column")
        path = os.path.join(out_dir, "missingness.png")
        fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)
        artifacts["missingness"] = path

    # Histograms for first few numeric columns
    for p in numeric[:6]:
        fig, ax = plt.subplots(figsize=(6, 4))
        pd.to_numeric(df[p.name], errors="coerce").dropna().hist(ax=ax, bins=30, color="#4f81bd")
        ax.set_title(f"Distribution: {p.name}")
        path = os.path.join(out_dir, f"hist_{p.name}.png")
        fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)
        artifacts[f"hist_{p.name}"] = path

    # Category bar chart for low-cardinality categoricals
    for p in categorical:
        if 2 <= p.unique <= config.max_plot_categories:
            vc = df[p.name].value_counts().head(config.max_plot_categories)
            fig, ax = plt.subplots(figsize=(7, 4))
            vc.plot(kind="bar", ax=ax, color="#9bbb59")
            ax.set_title(f"Frequency: {p.name}")
            path = os.path.join(out_dir, f"bar_{p.name}.png")
            fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)
            artifacts[f"bar_{p.name}"] = path

    # Correlation heatmap
    if len(numeric) >= 2:
        sub = df[[p.name for p in numeric]].apply(pd.to_numeric, errors="coerce")
        corr = sub.corr(method=config.correlation_method)
        fig, ax = plt.subplots(figsize=(min(10, 1 + len(corr)), min(10, 1 + len(corr))))
        im = ax.imshow(corr.values, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(corr))); ax.set_xticklabels(corr.columns, rotation=45, ha="right")
        ax.set_yticks(range(len(corr))); ax.set_yticklabels(corr.columns)
        ax.set_title("Correlation matrix")
        fig.colorbar(im, ax=ax)
        path = os.path.join(out_dir, "correlation.png")
        fig.tight_layout(); fig.savefig(path, dpi=100); plt.close(fig)
        artifacts["correlation"] = path

    return artifacts