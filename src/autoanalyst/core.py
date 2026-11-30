"""Convenience one-shot functions mirroring the Analyst API."""
from __future__ import annotations

from autoanalyst.analyst import Analyst


def analyze(source, **config_kwargs):
    """Quick one-liner: analyze a source and return its AnalysisResult."""
    return Analyst(source, config=config_kwargs or None).run()


def profile(source):
    """Return only (overview, profiles) without running the full pipeline."""
    return Analyst(source).run(run_quality=False, run_eda=False,
                               run_insights=False, run_visualizations=False)