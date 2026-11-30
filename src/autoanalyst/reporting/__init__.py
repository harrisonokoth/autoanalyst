"""HTML/JSON/Markdown report generation."""
from __future__ import annotations

import html
import os
from datetime import datetime, timezone

from autoanalyst.result import AnalysisResult
from autoanalyst.version import __version__


def _esc(x) -> str:
    return html.escape("" if x is None else str(x))


def _table(headers, rows) -> str:
    th = "".join(f"<th>{_esc(h)}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{_esc(c)}</td>" for c in r) + "</tr>" for r in rows
    )
    return f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>"


def _embed(path: str) -> str:
    rel = os.path.basename(path)
    return f'<figure><img src="{_esc(rel)}" alt="{_esc(rel)}"/></figure>'


def build_html(result: AnalysisResult) -> str:
    o = result.overview
    parts: list[str] = []
    parts.append(f"""<!doctype html><html><head><meta charset="utf-8">
<title>AutoAnalyst Report</title>
<style>
body{{font-family:-apple-system,Segoe UI,Roboto,sans-serif;max-width:1100px;margin:2rem auto;padding:0 1rem;color:#222;}}
h1{{border-bottom:3px solid #4f81bd;padding-bottom:.3rem;}}
h2{{margin-top:2rem;color:#2c4d72;}}
table{{border-collapse:collapse;width:100%;margin:.5rem 0 1.5rem;font-size:.9rem;}}
th,td{{border:1px solid #ddd;padding:.4rem .6rem;text-align:left;}}
th{{background:#f2f5f9;}}
.insight{{border-left:4px solid #999;padding:.5rem 1rem;margin:.6rem 0;background:#fafafa;}}
.insight.critical{{border-color:#c0504d;}} .insight.warning{{border-color:#e0a800;}} .insight.info{{border-color:#4f81bd;}}
figure{{margin:.5rem 0;}} img{{max-width:100%;height:auto;border:1px solid #eee;}}
.muted{{color:#666;font-size:.85rem;}}
</style></head><body>
<h1>AutoAnalyst Report</h1>
<p class="muted">Generated {datetime.now(timezone.utc).isoformat(timespec="seconds")} &middot; AutoAnalyst v{__version__}</p>
""")

    parts.append("<h2>1. Dataset Overview</h2>")
    parts.append(_table(
        ["Metric", "Value"],
        [
            ["Rows", f"{o.n_rows:,}"],
            ["Columns", o.n_cols],
            ["Memory", f"{o.memory_bytes/1024:.1f} KiB"],
            ["Duplicate rows", o.duplicate_rows],
            ["Numeric / Categorical / Datetime / Text",
             f"{o.n_numeric} / {o.n_categorical} / {o.n_datetime} / {o.n_text}"],
            ["Candidate keys", ", ".join(o.candidate_keys) or "—"],
        ],
    ))

    parts.append("<h2>2. Executive Summary</h2>")
    parts.append(f"<pre>{_esc(result.summary())}</pre>")

    if result.quality:
        q = result.quality
        parts.append("<h2>3. Data Quality</h2>")
        parts.append(_table(
            ["Component", "Score (0-100)"],
            [["Overall", f"{q.score:.1f}"], ["Completeness", f"{q.completeness:.1f}"],
             ["Uniqueness", f"{q.uniqueness:.1f}"], ["Validity", f"{q.validity:.1f}"],
             ["Consistency", f"{q.consistency:.1f}"]],
        ))
        parts.append(f"<p class='muted'>{_esc(q.details['note'])}</p>")
        if q.warnings:
            parts.append("<ul>" + "".join(f"<li>{_esc(w)}</li>" for w in q.warnings) + "</ul>")

    parts.append("<h2>4. Column Profiles</h2>")
    rows = [[p.name, p.role, p.dtype, p.missing_pct, p.unique,
             p.mean if p.mean is not None else "—",
             p.median if p.median is not None else "—"] for p in result.profiles]
    parts.append(_table(
        ["Column", "Role", "dtype", "Missing %", "Unique", "Mean", "Median"], rows,
    ))

    if result.correlations:
        parts.append("<h2>5. Correlations</h2>")
        parts.append(_table(
            ["A", "B", "r", "Method", "n"],
            [[c.var_a, c.var_b, f"{c.coefficient:.3f}", c.method, c.n]
             for c in result.correlations[:20]],
        ))

    if result.outliers:
        parts.append("<h2>6. Outliers</h2>")
        parts.append(_table(
            ["Column", "Method", "n", "Lower", "Upper"],
            [[o.column, o.method, o.n_outliers, o.lower_bound, o.upper_bound]
             for o in result.outliers],
        ))

    if result.insights:
        parts.append("<h2>7. Automated Insights</h2>")
        for ins in result.insights:
            parts.append(
                f"<div class='insight {ins.severity}'>"
                f"<strong>{_esc(ins.title)}</strong><br/>"
                f"{_esc(ins.description)}<br/>"
                f"<em>Evidence:</em> {_esc(ins.evidence)}<br/>"
                f"<em>Next step:</em> {_esc(ins.next_step)}"
                + (f"<br/><em>Limitations:</em> {_esc(ins.limitations)}" if ins.limitations else "")
                + "</div>"
            )

    if result.cleaning_log and result.cleaning_log.operations:
        parts.append("<h2>8. Cleaning Log</h2>")
        parts.append(f"<pre>{_esc(result.cleaning_log.operations)}</pre>")

    if result.artifacts:
        parts.append("<h2>9. Visualizations</h2>")
        for name, path in result.artifacts.items():
            if path.endswith(".png"):
                parts.append(f"<h3>{_esc(name)}</h3>" + _embed(path))

    parts.append("<h2>10. Methodology & Limitations</h2>")
    parts.append(
        "<p>This report is generated by automated heuristics. Statistical tests assume "
        "standard conditions (normality, independence) that are <strong>not</strong> verified "
        "automatically. Findings are descriptive and should not be interpreted as causal. "
        "Outlier flags and quality scores are decision aids, not verdicts. Always review the "
        "raw data and analytical assumptions before drawing conclusions.</p>"
    )
    parts.append(f"<p class='muted'>Config: {_esc(result.config)}</p>")
    parts.append("</body></html>")
    return "\n".join(parts)


def write_html_report(result: AnalysisResult, path: str) -> str:
    html_str = build_html(result)
    parent = os.path.dirname(os.path.abspath(path))
    os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html_str)
    return path


def write_markdown_report(result: AnalysisResult, path: str) -> str:
    lines = ["# AutoAnalyst Report", "", f"Rows: {result.overview.n_rows}, Cols: {result.overview.n_cols}", ""]
    for ins in result.insights:
        lines += [f"## [{ins.severity.upper()}] {ins.title}", ins.description, f"*Evidence:* {ins.evidence}", ""]
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return path