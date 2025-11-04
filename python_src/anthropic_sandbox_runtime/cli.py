"""
CLI interface for the sandbox runtime.
"""

import json
import os
import sys
import asyncio
import logging
from pathlib import Path
from typing import Optional
import click
from .sandbox_config import SandboxRuntimeConfig
from .sandbox_manager import SandboxManager
import subprocess


def load_config(config_path: Path) -> Optional[SandboxRuntimeConfig]:
    """Load and validate configuration from file."""
    if not config_path.exists():
        return None

    try:
        with open(config_path, "r") as f:
            content = f.read().strip()
            if not content:
                return None
            data = json.loads(content)
            return SandboxRuntimeConfig.model_validate(data)
    except json.JSONDecodeError as e:
        click.echo(f"Invalid JSON in config file {config_path}: {e}", err=True)
        return None
    except Exception as e:
        click.echo(f"Failed to load config from {config_path}: {e}", err=True)
        return None


def get_default_config_path() -> Path:
    """Get default configuration file path."""
    return Path.home() / ".srt-settings.json"


@click.command()
@click.argument("command", nargs=-1, required=True)
@click.option(
    "--debug",
    "-d",
    is_flag=True,
    help="Enable debug logging",
)
@click.option(
    "--settings",
    "-s",
    type=click.Path(exists=False, path_type=Path),
    help="Path to config file (default: ~/.srt-settings.json)",
)
def main(command: tuple, debug: bool, settings: Optional[Path]) -> None:
    """
    Run commands in a sandbox with network and filesystem restrictions.

    COMMAND: Command to run in the sandbox
    """
    # Setup logging
    if debug:
        logging.basicConfig(
            level=logging.DEBUG, format="%(levelname)s: %(message)s"
        )
    else:
        logging.basicConfig(
            level=logging.WARNING, format="%(levelname)s: %(message)s"
        )

    # Load configuration
    config_path = settings or get_default_config_path()
    runtime_config = load_config(config_path)

    if not runtime_config:
        logging.debug(
            f"No config found at {config_path}, using default config"
        )
        runtime_config = SandboxRuntimeConfig.default()

    # Run async main function
    asyncio.run(run_sandboxed_command(command, runtime_config))


async def run_sandboxed_command(
    command: tuple, config: SandboxRuntimeConfig
) -> None:
    """Run a command in the sandbox."""
    try:
        # Initialize sandbox
        logging.debug("Initializing sandbox...")
        await SandboxManager.initialize(config)

        # Join command arguments
        command_str = " ".join(command)
        logging.debug(f"Original command: {command_str}")

        # Wrap command with sandbox
        sandboxed_command = await SandboxManager.wrap_with_sandbox(command_str)

        # Execute sandboxed command
        click.echo(f"Running: {command_str}")
        process = subprocess.Popen(
            sandboxed_command, shell=True, stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr
        )

        # Wait for process to complete
        exit_code = process.wait()
        sys.exit(exit_code)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    finally:
        # Cleanup
        await SandboxManager.reset()


if __name__ == "__main__":
    main()
