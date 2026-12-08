
# Environment Doctor

A cross-platform Python CLI tool that inspects a developer's machine and generates structured environment health reports.

## Features

- Python version compatibility checks
- Available disk space inspection
- Environment variable validation
- Required and optional developer tool detection
- Custom TOML configuration
- JSON and human-readable reports
- Meaningful process exit codes
- Automated unit tests

## Requirements

- Python 3.11 or newer
- pip

## Installation

Clone the repository:

```bash
git clone https://github.com/i-am-ks901/environment-doctor.git
cd environment-doctor
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Install the project:

```bash
python -m pip install .
```

For development and testing:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Run diagnostics:

```bash
envdoctor check
```

Alternatively:

```bash
python -m envdoctor check
```

Run without saving reports:

```bash
envdoctor check --no-report
```

Use a custom configuration:

```bash
envdoctor check --config examples/sample-config.toml
```

Choose a report format:

```bash
envdoctor check --format json
envdoctor check --format text
envdoctor check --format both
```

Choose an output directory:

```bash
envdoctor check --output-dir reports
```

## Configuration

Environment Doctor supports TOML configuration files.

Example:

```toml
[general]
min_python_version = "3.11"
min_disk_gb = 2

[tools]
required = ["git"]
optional = ["node", "npm", "docker", "code"]

[report]
formats = "both"
output_dir = "reports"
```

The configuration allows you to specify minimum Python and disk requirements, required and optional developer tools, report formats, and the output directory.

## Reports

Reports are generated in the configured output directory.

Default files:

- `environment-report.json`
- `environment-report.txt`

The JSON report contains application metadata, timestamps, overall status, a summary, and individual diagnostic results.

## Exit Codes

| Code | Meaning |
|---|---|
| 0 | Diagnostics completed without required-check failures |
| 1 | One or more required checks failed |
| 2 | Invalid arguments or configuration |
| 3 | Internal error or report generation failure |

Optional tool warnings do not cause a failure exit code.

## Running Tests

Run the test suite:

```bash
python -m pytest -v
```

Run tests with coverage:

```bash
python -m pytest --cov=envdoctor --cov-report=term-missing
```

## Technology Stack

- Python 3.11+
- argparse
- pathlib
- shutil
- tomllib
- JSON
- pytest
- pytest-cov

## License

This project is licensed under the MIT License.
