"""
Configuration schemas for Sandbox Runtime using Pydantic.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, field_validator


class NetworkConfig(BaseModel):
    """Network restriction configuration."""

    allowed_domains: List[str] = Field(default_factory=list, alias="allowedDomains")
    denied_domains: List[str] = Field(default_factory=list, alias="deniedDomains")
    allow_unix_sockets: Optional[List[str]] = Field(
        default=None, alias="allowUnixSockets"
    )
    allow_local_binding: bool = Field(default=False, alias="allowLocalBinding")
    allow_all_unix_sockets: bool = Field(
        default=False, alias="allowAllUnixSockets"
    )

    @field_validator("allowed_domains", "denied_domains", mode="before")
    @classmethod
    def validate_domain_patterns(cls, v: Any) -> List[str]:
        """Validate domain patterns."""
        if not isinstance(v, list):
            return []
        patterns = []
        for pattern in v:
            if not isinstance(pattern, str):
                continue
            # Reject protocols, paths, ports, etc.
            if "://" in pattern or "/" in pattern or ":" in pattern:
                raise ValueError(
                    f"Invalid domain pattern '{pattern}': "
                    "must not include protocols, paths, or ports"
                )
            # Allow localhost
            if pattern == "localhost":
                patterns.append(pattern)
                continue
            # Allow wildcard domains like *.example.com
            if pattern.startswith("*."):
                domain = pattern[2:]
                if (
                    not domain
                    or "." not in domain
                    or domain.startswith(".")
                    or domain.endswith(".")
                ):
                    raise ValueError(
                        f"Invalid wildcard pattern '{pattern}': "
                        "must have at least two parts after wildcard (e.g., *.example.com)"
                    )
                parts = domain.split(".")
                if len(parts) < 2 or not all(p for p in parts):
                    raise ValueError(
                        f"Invalid wildcard pattern '{pattern}': "
                        "each part must be non-empty"
                    )
                patterns.append(pattern)
                continue
            # Reject any other use of wildcards
            if "*" in pattern:
                raise ValueError(
                    f"Invalid domain pattern '{pattern}': "
                    "wildcards must be at the start like '*.example.com'"
                )
            # Regular domains must have at least one dot
            if "." not in pattern or pattern.startswith(".") or pattern.endswith("."):
                raise ValueError(
                    f"Invalid domain pattern '{pattern}': "
                    "must be a valid domain with at least one dot"
                )
            patterns.append(pattern)
        return patterns

    class Config:
        populate_by_name = True


class FilesystemConfig(BaseModel):
    """Filesystem restriction configuration."""

    deny_read: List[str] = Field(default_factory=list, alias="denyRead")
    allow_write: List[str] = Field(default_factory=list, alias="allowWrite")
    deny_write: List[str] = Field(default_factory=list, alias="denyWrite")

    class Config:
        populate_by_name = True


class IgnoreViolationsConfig(BaseModel):
    """Configuration for ignoring violations."""

    violations: Dict[str, List[str]] = Field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "IgnoreViolationsConfig":
        """Create from dictionary format."""
        return cls(violations=data)


class SandboxRuntimeConfig(BaseModel):
    """Main sandbox runtime configuration."""

    network: NetworkConfig
    filesystem: FilesystemConfig
    ignore_violations: Optional[IgnoreViolationsConfig] = Field(
        default=None, alias="ignoreViolations"
    )
    enable_weaker_nested_sandbox: bool = Field(
        default=False, alias="enableWeakerNestedSandbox"
    )

    @classmethod
    def default(cls) -> "SandboxRuntimeConfig":
        """Create default configuration."""
        return cls(
            network=NetworkConfig(),
            filesystem=FilesystemConfig(),
        )

    class Config:
        populate_by_name = True
