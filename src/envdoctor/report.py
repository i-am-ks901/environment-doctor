
import json
from pathlib import Path

from envdoctor.exceptions import ReportGenerationError
from envdoctor.models import DiagnosticReport


def render_text(report: DiagnosticReport) -> str:
    lines = [
        "=" * 65,
        f" {report.app_name} v{report.app_version}",
        "=" * 65,
        f"Generated: {report.generated_at.astimezone().strftime('%Y-%m-%d %H:%M:%S %Z')}",
        f"Overall Status: {report.overall_status.upper()}",
        "",
        "SUMMARY",
        "-" * 65,
        f"Total checks: {report.summary['total']}",
        f"Passed:       {report.summary['passed']}",
        f"Warnings:     {report.summary['warnings']}",
        f"Failed:       {report.summary['failed']}",
        "",
        "DIAGNOSTIC RESULTS",
        "-" * 65,
    ]

    for check in report.checks:
        lines.extend([
            f"[{check.status.upper()}] {check.name}",
            f"  Value:   {check.value}",
            f"  Message: {check.message}",
        ])

        if check.recommendation:
            lines.append(f"  Advice:  {check.recommendation}")

        lines.append("")

    lines.append("=" * 65)

    return "\n".join(lines)


def save_json(report: DiagnosticReport, output_path: str | Path) -> Path:
    path = Path(output_path)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(
            json.dumps(report.to_dict(), indent=4, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        return path

    except (OSError, TypeError, ValueError) as exc:
        raise ReportGenerationError(
            f"Could not save JSON report to '{path}': {exc}"
        ) from exc


def save_text(report: DiagnosticReport, output_path: str | Path) -> Path:
    path = Path(output_path)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_text(report) + "\n", encoding="utf-8")
        return path

    except OSError as exc:
        raise ReportGenerationError(
            f"Could not save text report to '{path}': {exc}"
        ) from exc
