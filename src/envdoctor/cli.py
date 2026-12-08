
import argparse
import sys
from pathlib import Path

from envdoctor import __version__
from envdoctor.checks import run_diagnostics
from envdoctor.config import load_config
from envdoctor.exceptions import (
    ConfigurationError,
    ReportGenerationError,
)
from envdoctor.models import DiagnosticReport
from envdoctor.report import render_text, save_json, save_text


EXIT_SUCCESS = 0
EXIT_CHECK_FAILURE = 1
EXIT_CONFIGURATION_ERROR = 2
EXIT_INTERNAL_ERROR = 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="envdoctor",
        description="Inspect your developer environment and generate a health report.",
    )

    subparsers = parser.add_subparsers(dest="command")

    check_parser = subparsers.add_parser(
        "check",
        help="Run developer environment diagnostics.",
    )

    check_parser.add_argument(
        "--config",
        type=Path,
        help="Path to a TOML configuration file.",
    )

    check_parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory where reports will be saved.",
    )

    check_parser.add_argument(
        "--format",
        choices=["json", "text", "both"],
        default="both",
        help="Report format to generate (default: both).",
    )

    check_parser.add_argument(
        "--no-report",
        action="store_true",
        help="Display results without saving report files.",
    )

    return parser


def run_check(args: argparse.Namespace) -> int:
    config = load_config(args.config)

    results = run_diagnostics(config)

    report = DiagnosticReport(
        app_name="Environment Doctor",
        app_version=__version__,
        checks=results,
    )

    print(render_text(report))

    if not args.no_report:
        output_dir = args.output_dir or config.output_dir
        formats = (
            ("json", "text")
            if args.format == "both"
            else (args.format,)
        )

        for report_format in formats:
            if report_format == "json":
                path = save_json(
                    report,
                    output_dir / "environment-report.json",
                )
            else:
                path = save_text(
                    report,
                    output_dir / "environment-report.txt",
                )

            print(f"Report saved: {path}")

    required_failures = any(
        result.status == "fail"
        and (
            result.name == "Python Version"
            or result.name == "Disk Space"
            or result.name == "Environment Variables"
            or result.name.startswith("Tool:")
                and result.name.removeprefix("Tool: ").strip()
                in config.required_tools
        )
        for result in results
    )

    return EXIT_CHECK_FAILURE if required_failures else EXIT_SUCCESS


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    if args.command != "check":
        parser.print_help()
        return EXIT_SUCCESS

    try:
        return run_check(args)

    except ConfigurationError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return EXIT_CONFIGURATION_ERROR

    except ReportGenerationError as exc:
        print(f"Report error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR

    except Exception as exc:
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return EXIT_INTERNAL_ERROR


if __name__ == "__main__":
    sys.exit(main())
