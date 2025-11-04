"""
Sandbox Violation Store - Track and manage sandbox violations.
"""

from typing import List, Dict, Optional
from datetime import datetime


class SandboxViolation:
    """Represents a sandbox violation event."""

    def __init__(
        self,
        path: str,
        operation: str,
        command: Optional[str] = None,
        timestamp: Optional[datetime] = None,
    ):
        self.path = path
        self.operation = operation
        self.command = command
        self.timestamp = timestamp or datetime.now()


class SandboxViolationStore:
    """
    Store for tracking sandbox violations.

    Similar to the TypeScript version, tracks violations for monitoring
    and permission prompting.
    """

    def __init__(self):
        self._violations: List[SandboxViolation] = []

    def add_violation(
        self,
        path: str,
        operation: str,
        command: Optional[str] = None,
    ) -> None:
        """Add a violation to the store."""
        violation = SandboxViolation(path, operation, command)
        self._violations.append(violation)

    def get_violations(
        self, command: Optional[str] = None
    ) -> List[SandboxViolation]:
        """Get violations, optionally filtered by command."""
        if command:
            return [v for v in self._violations if v.command == command]
        return self._violations.copy()

    def clear(self) -> None:
        """Clear all violations."""
        self._violations.clear()
