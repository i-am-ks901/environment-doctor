
import pytest

from envdoctor.config import load_config
from envdoctor.exceptions import ConfigurationError


def test_default_configuration():
    config = load_config()

    assert config.min_python_version == "3.11"
    assert config.min_disk_gb == 2.0
    assert "git" in config.required_tools
    assert config.report_formats == ("json", "text")


def test_load_custom_configuration(tmp_path):
    config_file = tmp_path / "config.toml"
    config_file.write_text(
        '[general]\n'
        'min_python_version = "3.12"\n'
        'min_disk_gb = 5\n'
        '[tools]\n'
        'required = ["git"]\n'
        'optional = ["docker"]\n'
        '[report]\n'
        'formats = "json"\n'
        'output_dir = "custom-reports"\n',
        encoding="utf-8",
    )

    config = load_config(config_file)

    assert config.min_python_version == "3.12"
    assert config.min_disk_gb == 5.0
    assert config.required_tools == ("git",)
    assert config.optional_tools == ("docker",)
    assert config.report_formats == ("json",)
    assert str(config.output_dir) == "custom-reports"


def test_malformed_configuration(tmp_path):
    config_file = tmp_path / "bad.toml"
    config_file.write_text("[general\nmin_disk_gb = 5", encoding="utf-8")

    with pytest.raises(ConfigurationError):
        load_config(config_file)


def test_missing_configuration_file(tmp_path):
    with pytest.raises(ConfigurationError):
        load_config(tmp_path / "missing.toml")


def test_invalid_python_version(tmp_path):
    config_file = tmp_path / "invalid.toml"
    config_file.write_text(
        '[general]\nmin_python_version = "2.7"\n',
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_config(config_file)


def test_duplicate_tools_are_rejected(tmp_path):
    config_file = tmp_path / "duplicate.toml"
    config_file.write_text(
        '[tools]\nrequired = ["git", "git"]\n',
        encoding="utf-8",
    )

    with pytest.raises(ConfigurationError):
        load_config(config_file)
