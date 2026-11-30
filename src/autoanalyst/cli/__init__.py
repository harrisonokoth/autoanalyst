"""Command-line interface. Uses argparse (stdlib) to avoid extra deps."""
from __future__ import annotations

import argparse
import sys

from autoanalyst.version import __version__


def _cmd_analyze(args) -> int:
    from autoanalyst import Analyst
    from autoanalyst.exceptions import AutoAnalystError

    try:
        cfg = {
            "report_format": args.report,
            "output_dir": args.output,
            "run_visualizations": not args.no_charts,
            "clean": args.clean,
            "missing_strategy": args.missing,
        }
        result = Analyst(args.input, config=cfg).run()
        print(result.summary())

        import os
        os.makedirs(args.output, exist_ok=True)
        if args.report == "html":
            path = os.path.join(args.output, "report.html")
            result.export(path)
            print(f"HTML report: {path}")
        elif args.report == "json":
            path = os.path.join(args.output, "results.json")
            result.export_json(path)
            print(f"JSON export: {path}")
        elif args.report == "markdown":
            from autoanalyst.reporting import write_markdown_report
            path = os.path.join(args.output, "report.md")
            write_markdown_report(result, path)
            print(f"Markdown report: {path}")
        return 0
    except AutoAnalystError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def _cmd_profile(args) -> int:
    from autoanalyst import Analyst
    from autoanalyst.exceptions import AutoAnalystError
    try:
        r = Analyst(args.input).run(
            run_quality=False, run_eda=False,
            run_insights=False, run_visualizations=False,
        )
        print(r.summary())
        return 0
    except AutoAnalystError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="autoanalyst", description="Automated data analysis.")
    p.add_argument("--version", action="version", version=f"autoanalyst {__version__}")
    sub = p.add_subparsers(dest="command")

    a = sub.add_parser("analyze", help="Run a full analysis.")
    a.add_argument("input")
    a.add_argument("--report", choices=["html", "json", "markdown"], default="html")
    a.add_argument("--output", default="autoanalyst_output")
    a.add_argument("--clean", action="store_true")
    a.add_argument("--missing", default="none",
                   choices=["none", "drop_rows", "drop_cols", "mean", "median", "mode"])
    a.add_argument("--no-charts", action="store_true")
    a.set_defaults(func=_cmd_analyze)

    pr = sub.add_parser("profile", help="Profile only.")
    pr.add_argument("input")
    pr.set_defaults(func=_cmd_profile)

    args = p.parse_args(argv)
    if not getattr(args, "command", None):
        p.print_help()
        return 2
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())