import logging
import sys
from typing import Any

from .config import settings


class StructuredFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        # Simple structured log format for demonstration
        # In production, use structlog or json-logger
        return f"{self.formatTime(record)} | {record.levelname} | {record.name} | {record.getMessage()}"


def setup_logging() -> None:
    logger = logging.getLogger()
    logger.setLevel(settings.LOG_LEVEL)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(StructuredFormatter())
    logger.addHandler(handler)


setup_logging()
logger = logging.getLogger(settings.APP_NAME)
