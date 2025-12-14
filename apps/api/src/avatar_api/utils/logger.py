"""Structured logging configuration."""

import structlog


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """
    Get a structured logger instance.

    Args:
        name: Logger name (usually __name__)

    Returns:
        BoundLogger: Configured logger instance
    """
    return structlog.get_logger(name)

