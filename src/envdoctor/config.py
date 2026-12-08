
import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from envdoctor.exceptions import ConfigurationError


@dataclass(frozen=True)
class AppConfig:
    min_python_version: str = "3.11"
    min_disk_gb: float = 2.0
    required_tools: tuple[str, ...] = ("git",)
    optional_tools: tuple[str, ...] = (
        "node",
        "npm",
        "docker",
        "code",
    )
    report_formats: tuple[str, ...] = ("json", "text")
    output_dir: Path = Path("reports")


DEFAULT_CONFIG = AppConfig()

ALLOWED_SECTIONS = {"general", "tools", "report"}

ALLOWED_KEYS = {
    "general": {"min_python_version", "min_disk_gb"},
    "tools": {"required", "optional"},
    "report": {"formats", "output_dir"},
}


def _validate_sections(data: dict[str, Any]) -> None:
    unknown_sections = set(data) - ALLOWED_SECTIONS

    if unknown_sections:
        raise ConfigurationError(
            f"Unknown configuration sections: "
            f"{', '.join(sorted(unknown_sections))}"
        )

    for section, values in data.items():
        if not isinstance(values, dict):
            raise ConfigurationError(
                f"Configuration section '{section}' must be a table."
            )

        unknown_keys = set(values) - ALLOWED_KEYS[section]

        if unknown_keys:
            raise ConfigurationError(
                f"Unknown keys in section '{section}': "
                f"{', '.join(sorted(unknown_keys))}"
            )


def _validate_python_version(value: Any) -> str:
    if not isinstance(value, str):
        raise ConfigurationError(
            "min_python_version must be a string such as '3.11'."
        )

    if not re.fullmatch(r"\d+\.\d+", value):
        raise ConfigurationError(
            "min_python_version must use the MAJOR.MINOR format."
        )

    major, minor = map(int, value.split("."))

    if major < 3 or (major == 3 and minor < 11):
        raise ConfigurationError(
            "Environment Doctor requires a minimum Python version of 3.11."
        )

    return value


def _validate_disk_space(value: Any) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ConfigurationError("min_disk_gb must be a number.")

    if value <= 0:
        raise ConfigurationError("min_disk_gb must be greater than zero.")

    return float(value)


def _validate_tools(value: Any, field_name: str) -> tuple[str, ...]:
    if not isinstance(value, list):
        raise ConfigurationError(
            f"tools.{field_name} must be a list of tool names."
        )

    if not all(
        isinstance(tool, str) and tool.strip()
        for tool in value
    ):
        raise ConfigurationError(
            f"Every entry in tools.{field_name} must be a non-empty string."
        )

    tools = tuple(tool.strip() for tool in value)

    if len(set(tools)) != len(tools):
        raise ConfigurationError(
            f"Duplicate tools found in tools.{field_name}."
        )

    return tools


def _validate_formats(value: Any) -> tuple[str, ...]:
    if isinstance(value, str):
        value = [value]

    if not isinstance(value, list):
        raise ConfigurationError(
            "report.formats must be a string or a list."
        )

    if not all(isinstance(item, str) for item in value):
        raise ConfigurationError(
            "Every report format must be a string."
        )

    formats = tuple(item.lower().strip() for item in value)

    if "both" in formats:
        if len(formats) != 1:
            raise ConfigurationError(
                "'both' cannot be combined with other report formats."
            )
        return ("json", "text")

    if not formats or any(
        item not in {"json", "text"} for item in formats
    ):
        raise ConfigurationError(
            "Report formats must be 'json', 'text', or 'both'."
        )

    if len(set(formats)) != len(formats):
        raise ConfigurationError("Duplicate report formats are not allowed.")

    return formats


def _build_config(data: dict[str, Any]) -> AppConfig:
    _validate_sections(data)

    general = data.get("general", {})
    tools = data.get("tools", {})
    report = data.get("report", {})

    min_python_version = _validate_python_version(
        general.get(
            "min_python_version",
            DEFAULT_CONFIG.min_python_version,
        )
    )

    min_disk_gb = _validate_disk_space(
        general.get("min_disk_gb", DEFAULT_CONFIG.min_disk_gb)
    )

    required_tools = _validate_tools(
        tools.get("required", list(DEFAULT_CONFIG.required_tools)),
        "required",
    )

    optional_tools = _validate_tools(
        tools.get("optional", list(DEFAULT_CONFIG.optional_tools)),
        "optional",
    )

    overlap = set(required_tools) & set(optional_tools)

    if overlap:
        raise ConfigurationError(
            "Tools cannot be both required and optional: "
            + ", ".join(sorted(overlap))
        )

    report_formats = _validate_formats(
        report.get("formats", "both")
    )

    output_dir_value = report.get(
        "output_dir",
        str(DEFAULT_CONFIG.output_dir),
    )

    if (
        not isinstance(output_dir_value, str)
        or not output_dir_value.strip()
    ):
        raise ConfigurationError(
            "report.output_dir must be a non-empty string."
        )

    return AppConfig(
        min_python_version=min_python_version,
        min_disk_gb=min_disk_gb,
        required_tools=required_tools,
        optional_tools=optional_tools,
        report_formats=report_formats,
        output_dir=Path(output_dir_value),
    )


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load and validate a TOML configuration file.

    If no path is supplied, the default configuration is returned.
    """
    if path is None:
        return DEFAULT_CONFIG

    config_path = Path(path)

    try:
        with config_path.open("rb") as file:
            data = tomllib.load(file)

    except FileNotFoundError as exc:
        raise ConfigurationError(
            f"Configuration file not found: {config_path}"
        ) from exc

    except PermissionError as exc:
        raise ConfigurationError(
            f"Permission denied reading configuration: {config_path}"
        ) from exc

    except tomllib.TOMLDecodeError as exc:
        raise ConfigurationError(
            f"Invalid TOML configuration: {exc}"
        ) from exc

    except OSError as exc:
        raise ConfigurationError(
            f"Could not read configuration file: {exc}"
        ) from exc

    try:
        return _build_config(data)
    except ConfigurationError:
        raise
    except (TypeError, ValueError) as exc:
        raise ConfigurationError(
            f"Invalid configuration value: {exc}"
        ) from exc
