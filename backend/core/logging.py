"""
Centralized logging setup using Loguru.
Produces structured, colourful logs for development
and JSON-friendly output for production.
"""
import sys
from loguru import logger
from backend.core.config import settings


def setup_logging() -> None:
    logger.remove()  # Remove default handler

    fmt = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    logger.add(
        sys.stderr,
        format=fmt,
        level=settings.LOG_LEVEL,
        colorize=True,
    )

    # Rotating file log
    logger.add(
        "./data/logs/backend.log",
        rotation="10 MB",
        retention="5 days",
        level="DEBUG",
        format=fmt,
        enqueue=True,
    )

    logger.info("Logging configured ✓")
