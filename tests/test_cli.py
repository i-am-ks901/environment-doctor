
import sys

from envdoctor.cli import main
from envdoctor.models import CheckResult


def test_cli_success(monkeypatch, capsys):
    monkeypatch.setattr(
        sys,
        "argv",
        ["envdoctor", "check", "--no-report"],
    )

    exit_code = main()

    assert exit_code == 0
    assert "Environment Doctor" in capsys.readouterr().out


def test_cli_malformed_configuration(tmp_path, monkeypatch, capsys):
    config_file = tmp_path / "bad.toml"
    config_file.write_text("[general\n", encoding="utf-8")

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "envdoctor",
            "check",
            "--config",
            str(config_file),
            "--no-report",
        ],
    )

    exit_code = main()

    assert exit_code == 2
    assert "Configuration error" in capsys.readouterr().err


def test_cli_required_check_failure(monkeypatch):
    monkeypatch.setattr(
        sys,
        "argv",
        ["envdoctor", "check", "--no-report"],
    )

    monkeypatch.setattr(
        "envdoctor.cli.run_diagnostics",
        lambda config: (
            CheckResult(
                name="Tool: git",
                status="fail",
                value="Not found",
                message="Git is missing.",
            ),
        ),
    )

    assert main() == 1


def test_cli_without_command(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["envdoctor"])

    exit_code = main()

    assert exit_code == 0
    assert "usage:" in capsys.readouterr().out
