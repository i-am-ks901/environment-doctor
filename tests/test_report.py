
import json
from datetime import datetime, timezone

from envdoctor.models import CheckResult, DiagnosticReport
from envdoctor.report import render_text, save_json, save_text


def create_report():
    return DiagnosticReport(
        app_name="Environment Doctor",
        app_version="1.0.0",
        checks=(
            CheckResult(
                name="Python Version",
                status="pass",
                value="3.14.7",
                message="Python version is supported.",
            ),
            CheckResult(
                name="Docker",
                status="warning",
                value="Not found",
                message="Docker was not found.",
            ),
        ),
        generated_at=datetime(2026, 12, 8, tzinfo=timezone.utc),
    )


def test_report_summary():
    report = create_report()

    assert report.overall_status == "warning"
    assert report.summary == {
        "total": 2,
        "passed": 1,
        "warnings": 1,
        "failed": 0,
    }


def test_render_text():
    output = render_text(create_report())

    assert "Environment Doctor" in output
    assert "Python Version" in output
    assert "Docker" in output
    assert "WARNING" in output


def test_save_json(tmp_path):
    report = create_report()
    output = save_json(report, tmp_path / "report.json")

    data = json.loads(output.read_text(encoding="utf-8"))

    assert data["application"] == "Environment Doctor"
    assert data["overall_status"] == "warning"
    assert len(data["checks"]) == 2


def test_save_text(tmp_path):
    report = create_report()
    output = save_text(report, tmp_path / "report.txt")

    content = output.read_text(encoding="utf-8")

    assert "Environment Doctor" in content
    assert "Python Version" in content
