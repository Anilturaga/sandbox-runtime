"""Platform detection utilities."""

import platform
from enum import Enum


class PlatformType(str, Enum):
    """Supported platform types."""

    MACOS = "macos"
    LINUX = "linux"
    WINDOWS = "windows"
    UNKNOWN = "unknown"


def get_platform() -> PlatformType:
    """Detect the current platform."""
    system = platform.system().lower()
    if system == "darwin":
        return PlatformType.MACOS
    elif system == "linux":
        return PlatformType.LINUX
    elif system == "windows":
        return PlatformType.WINDOWS
    else:
        return PlatformType.UNKNOWN


def is_macos() -> bool:
    """Check if running on macOS."""
    return get_platform() == PlatformType.MACOS


def is_linux() -> bool:
    """Check if running on Linux."""
    return get_platform() == PlatformType.LINUX


def is_windows() -> bool:
    """Check if running on Windows."""
    return get_platform() == PlatformType.WINDOWS
