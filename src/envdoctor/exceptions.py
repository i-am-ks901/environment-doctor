
class EnvironmentDoctorError(Exception):
    """Base exception for Environment Doctor."""


class ConfigurationError(EnvironmentDoctorError):
    """Raised when configuration is invalid or cannot be loaded."""


class DiagnosticError(EnvironmentDoctorError):
    """Raised when a diagnostic check cannot be completed."""


class ReportGenerationError(EnvironmentDoctorError):
    """Raised when a report cannot be generated or saved."""
