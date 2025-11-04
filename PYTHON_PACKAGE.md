# Python Package for Anthropic Sandbox Runtime

## Overview

This directory contains a Python package implementation of the Anthropic Sandbox Runtime. The Python package provides the same core functionality as the Node.js version:

- **Network restrictions**: Control which hosts/domains can be accessed
- **Filesystem restrictions**: Control which files/directories can be read/written
- **Unix socket restrictions**: Control access to local IPC sockets (Linux)
- **Violation monitoring**: Track and report sandbox violations

## Package Structure

```
python_src/
└── anthropic_sandbox_runtime/
    ├── __init__.py              # Package exports
    ├── cli.py                   # CLI interface (srt command)
    ├── sandbox_manager.py       # Main sandbox manager
    ├── sandbox_config.py        # Configuration schemas (Pydantic)
    ├── sandbox_violation_store.py  # Violation tracking
    └── utils/
        └── platform.py          # Platform detection
```

## Status

This is a **skeleton implementation** that demonstrates the package structure and basic interfaces. To make it fully functional, the following components need to be implemented:

### Remaining Work

1. **Proxy Servers** (`python_src/anthropic_sandbox_runtime/proxy/`)
   - HTTP/HTTPS proxy server for network filtering
   - SOCKS5 proxy server for TCP connections
   - Network domain allowlist/denylist enforcement

2. **Platform-Specific Implementations**
   - **macOS** (`python_src/anthropic_sandbox_runtime/sandbox/macos/`)
     - Seatbelt profile generation
     - `sandbox-exec` command wrapping
     - Violation log monitoring
   - **Linux** (`python_src/anthropic_sandbox_runtime/sandbox/linux/`)
     - Bubblewrap command generation
     - Bind mount configuration
     - Seccomp filter application (helper script already exists)
     - Network namespace bridging with socat

3. **Utilities**
   - Path normalization and glob pattern matching
   - Shell command quoting/parsing
   - Configuration file loading
   - Debug logging

4. **Tests**
   - Unit tests for configuration validation
   - Integration tests for sandbox functionality
   - Platform-specific tests

## Installation

Once implemented, the package can be installed with:

```bash
# Install from source
pip install -e .

# Or build and install
pip install build
python -m build
pip install dist/anthropic_sandbox_runtime-*.whl
```

## Usage (when complete)

### CLI Usage

```bash
# Run a command in the sandbox
srt curl anthropic.com

# With debug logging
srt --debug curl https://example.com

# With custom settings
srt --settings /path/to/srt-settings.json npm install
```

### Library Usage

```python
from anthropic_sandbox_runtime import SandboxManager, SandboxRuntimeConfig

# Define configuration
config = SandboxRuntimeConfig(
    network=NetworkConfig(
        allowed_domains=["example.com", "api.github.com"],
        denied_domains=[]
    ),
    filesystem=FilesystemConfig(
        deny_read=["~/.ssh"],
        allow_write=[".", "/tmp"],
        deny_write=[".env"]
    )
)

# Initialize sandbox
await SandboxManager.initialize(config)

# Wrap command with sandbox
sandboxed_command = await SandboxManager.wrap_with_sandbox("curl https://example.com")

# Execute (using subprocess)
import subprocess
subprocess.run(sandboxed_command, shell=True)

# Cleanup
await SandboxManager.reset()
```

## Dependencies

### Required
- `pydantic>=2.0.0` - Configuration validation
- `click>=8.0.0` - CLI interface

### Platform-Specific Requirements

**Linux:**
- `bubblewrap` (bwrap) - Container runtime
- `socat` - Socket relay for proxy bridging
- `python3` - Already used for seccomp filter application
- `ripgrep` - Fast search tool

**macOS:**
- `ripgrep` - Fast search tool

## Comparison with Node.js Version

| Component | Node.js | Python |
|-----------|---------|--------|
| Configuration | Zod schemas | Pydantic models |
| CLI | Commander.js | Click |
| HTTP Server | Node.js http | HTTP server (asyncio/http.server) |
| Process Management | child_process | subprocess |
| Platform Detection | Custom | platform module |

## Implementation Notes

1. **Async/Await**: The Python version uses asyncio for async operations, matching the TypeScript async patterns.

2. **Configuration**: Pydantic provides similar validation capabilities to Zod, with excellent Python type hints.

3. **Proxy Servers**: Python's `http.server` or libraries like `aiohttp` can handle HTTP/HTTPS proxying. For SOCKS5, libraries like `python-socks` or custom implementations are needed.

4. **Platform Code**: The macOS and Linux implementations can largely mirror the TypeScript versions, using Python's subprocess and file I/O capabilities.

5. **Seccomp Helper**: The existing `vendor/seccomp-src/apply-seccomp-and-exec.py` can be included directly in the Python package.

## Next Steps

To complete the Python package:

1. Implement HTTP/HTTPS proxy server
2. Implement SOCKS5 proxy server
3. Port macOS sandbox utilities (Seatbelt profile generation)
4. Port Linux sandbox utilities (bubblewrap integration)
5. Implement path normalization and glob matching
6. Add comprehensive tests
7. Update documentation

The structure provided here gives a solid foundation for these implementations.
