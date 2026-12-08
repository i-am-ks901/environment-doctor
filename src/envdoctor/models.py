
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Literal


CheckStatus = Literal["pass", "warning", "fail"]


@dataclass(frozen=True)
class CheckResult:
    name: str
    status: CheckStatus
    value: str
    message: str
    category: str = "system"
    recommendation: str | None = None

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Check name cannot be empty.")

        if self.status not in {"pass", "warning", "fail"}:
            raise ValueError(f"Invalid check status: {self.status}")

        if not isinstance(self.value, str) or not self.value.strip():
            raise ValueError("Check value cannot be empty.")

        if not isinstance(self.message, str) or not self.message.strip():
            raise ValueError("Check message cannot be empty.")

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "status": self.status,
            "value": self.value,
            "message": self.message,
            "category": self.category,
            "recommendation": self.recommendation,
        }


@dataclass(frozen=True)
class DiagnosticReport:
    app_name: str
    app_version: str
    checks: tuple[CheckResult, ...]
    generated_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    def __post_init__(self):
        if not self.app_name.strip():
            raise ValueError("Application name cannot be empty.")

        if not self.app_version.strip():
            raise ValueError("Application version cannot be empty.")

        if not isinstance(self.generated_at, datetime):
            raise ValueError("Generated timestamp must be a datetime.")

        if self.generated_at.tzinfo is None:
            raise ValueError("Generated timestamp must be timezone-aware.")

        if not isinstance(self.checks, tuple):
            raise TypeError("Checks must be provided as a tuple.")

        if not all(
            isinstance(check, CheckResult) for check in self.checks
        ):
            raise TypeError(
                "Every check must be a CheckResult instance."
            )

    @property
    def overall_status(self) -> Literal[
        "healthy", "warning", "unhealthy", "unknown"
    ]:
        if not self.checks:
            return "unknown"

        statuses = {check.status for check in self.checks}

        if "fail" in statuses:
            return "unhealthy"

        if "warning" in statuses:
            return "warning"

        return "healthy"

    @property
    def summary(self) -> dict:
        return {
            "total": len(self.checks),
            "passed": sum(
                check.status == "pass" for check in self.checks
            ),
            "warnings": sum(
                check.status == "warning" for check in self.checks
            ),
            "failed": sum(
                check.status == "fail" for check in self.checks
            ),
        }

    def to_dict(self) -> dict:
        return {
            "application": self.app_name,
            "version": self.app_version,
            "generated_at": self.generated_at.isoformat(),
            "overall_status": self.overall_status,
            "summary": self.summary,
            "checks": [check.to_dict() for check in self.checks],
        }
