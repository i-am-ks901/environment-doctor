
from envdoctor.checks import (
    check_environment_variables,
    check_python,
    check_tool,
    run_diagnostics,
)
from envdoctor.config import AppConfig


def test_python_version_passes():
    result = check_python("3.11")
    assert result.status == "pass"


def test_missing_tool_is_warning(monkeypatch):
    monkeypatch.setattr("envdoctor.checks.shutil.which", lambda _: None)

    result = check_tool("missing-tool")

    assert result.status == "warning"
    assert result.value == "Not found"


def test_missing_required_tool_is_failure(monkeypatch):
    monkeypatch.setattr("envdoctor.checks.shutil.which", lambda _: None)

    result = check_tool("missing-tool", required=True)

    assert result.status == "fail"


def test_environment_path_missing(monkeypatch):
    monkeypatch.delenv("PATH", raising=False)

    result = check_environment_variables()

    assert result.status == "fail"


def test_environment_path_present(monkeypatch):
    monkeypatch.setenv("PATH", "some-directory")

    result = check_environment_variables()

    assert result.status == "pass"


def test_run_diagnostics_returns_results():
    config = AppConfig(
        required_tools=(),
        optional_tools=(),
    )

    results = run_diagnostics(config)

    assert len(results) == 3
    assert all(hasattr(result, "status") for result in results)
