"""Application-specific exceptions for the Smart Issue Tracker."""


class IssueNotFoundError(Exception):
    """Raised when a requested issue does not exist."""


class ValidationError(Exception):
    """Raised when input fails business validation rules."""
