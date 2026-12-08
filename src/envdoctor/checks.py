
import os
import platform
import shutil
import sys
from pathlib import Path

from envdoctor.config import AppConfig
from envdoctor.models import CheckResult


def check_python(min_version: str) -> CheckResult:
    current = sys.version_info
    required = tuple(map(int, min_version.split(".")))
    current_version = f"{current.major}.{current.minor}.{current.micro}"

    if current[:2] >= required:
        return CheckResult(
            name="Python Version",
            status="pass",
            value=current_version,
            message=f"Python {current_version} meets the minimum requirement.",
            category="environment",
        )

    return CheckResult(
        name="Python Version",
        status="fail",
        value=current_version,
        message=f"Python {min_version} or newer is required.",
        category="environment",
        recommendation=f"Install Python {min_version} or newer.",
    )


def check_disk_space(min_disk_gb: float) -> CheckResult:
    try:
        usage = shutil.disk_usage(Path.cwd())
        free_gb = usage.free / (1024 ** 3)

        if free_gb >= min_disk_gb:
            return CheckResult(
                name="Disk Space",
                status="pass",
                value=f"{free_gb:.2f} GB free",
                message="Available disk space meets the requirement.",
                category="system",
            )

        return CheckResult(
            name="Disk Space",
            status="fail",
            value=f"{free_gb:.2f} GB free",
            message=f"At least {min_disk_gb:.2f} GB of free space is required.",
            category="system",
            recommendation="Free up disk space before continuing.",
        )

    except OSError as exc:
        return CheckResult(
            name="Disk Space",
            status="warning",
            value="Unavailable",
            message=f"Could not determine disk space: {exc}",
            category="system",
        )


def check_environment_variables() -> CheckResult:
    path_value = os.environ.get("PATH")

    if path_value:
        path_entries = [
            entry for entry in path_value.split(os.pathsep) if entry
        ]

        return CheckResult(
            name="Environment Variables",
            status="pass",
            value=f"{len(path_entries)} PATH entries",
            message="PATH environment variable is configured.",
            category="environment",
        )

    return CheckResult(
        name="Environment Variables",
        status="fail",
        value="PATH missing",
        message="The PATH environment variable is missing or empty.",
        category="environment",
        recommendation="Configure the PATH environment variable.",
    )


def check_tool(tool_name: str, required: bool = False) -> CheckResult:
    executable = shutil.which(tool_name)

    if executable:
        return CheckResult(
            name=f"Tool: {tool_name}",
            status="pass",
            value=executable,
            message=f"{tool_name} is installed and available.",
            category="tools",
        )

    return CheckResult(
        name=f"Tool: {tool_name}",
        status="fail" if required else "warning",
        value="Not found",
        message=f"{tool_name} was not found on PATH.",
        category="tools",
        recommendation=f"Install {tool_name} and ensure it is available on PATH.",
    )


def run_diagnostics(config: AppConfig) -> tuple[CheckResult, ...]:
    results = [
        check_python(config.min_python_version),
        check_disk_space(config.min_disk_gb),
        check_environment_variables(),
    ]

    for tool in config.required_tools:
        results.append(check_tool(tool, required=True))

    for tool in config.optional_tools:
        results.append(check_tool(tool, required=False))

    return tuple(results)
