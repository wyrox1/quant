from __future__ import annotations

from loguru import logger


def configure_logging() -> None:
    """Configure a simple stdout logger for command-line workflows."""

    logger.remove()
    logger.add(
        sink=lambda message: print(message, end=""),
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        level="INFO",
    )
