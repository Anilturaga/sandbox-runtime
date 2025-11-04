"""
Anthropic Sandbox Runtime (ASRT)

A lightweight sandboxing tool for enforcing filesystem and network restrictions
on arbitrary processes at the OS level, without requiring a container.
"""

from .sandbox_manager import SandboxManager
from .sandbox_violation_store import SandboxViolationStore
from .sandbox_config import (
    SandboxRuntimeConfig,
    NetworkConfig,
    FilesystemConfig,
    IgnoreViolationsConfig,
)

__version__ = "0.0.2"

__all__ = [
    "SandboxManager",
    "SandboxViolationStore",
    "SandboxRuntimeConfig",
    "NetworkConfig",
    "FilesystemConfig",
    "IgnoreViolationsConfig",
]
