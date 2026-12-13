"""gpt-image-cli — GPT Image and OpenRouter image generation."""

from __future__ import annotations

from typing import NoReturn

__all__ = ["main"]
__version__ = "0.4.0"


def main() -> int | NoReturn:
    """Lazily import the CLI entrypoint to avoid `python -m` double-import warnings."""
    from .cli import main as cli_main

    return cli_main()
