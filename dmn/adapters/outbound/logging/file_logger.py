"""File-based logger adapter implementing Logger port."""

import json
import logging
import logging.handlers
from pathlib import Path
from typing import Any, Dict
from datetime import datetime

from ....application.ports.logger import Logger


class FileLogger(Logger):
    """
    File-based logger adapter implementing Logger port.

    Creates separate log files for different purposes:
    - app.log: General application logs
    - api.log: LLM API interactions
    - audit.log: Memory operations and state changes
    - error.log: Error and exception logs
    """

    def __init__(
        self,
        log_dir: str = "data/logs",
        level: str = "INFO",
        rotation: str = "daily",
        max_file_size_mb: int = 10,
        retention_days: int = 30,
        format_type: str = "json"
    ):
        """
        Initialize file logger.

        Args:
            log_dir: Directory for log files
            level: Minimum log level (DEBUG, INFO, WARNING, ERROR)
            rotation: Rotation strategy (daily, weekly, size-based)
            max_file_size_mb: Max file size for size-based rotation
            retention_days: Number of days to retain logs
            format_type: Log format (json or text)
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.level = getattr(logging, level.upper())
        self.format_type = format_type

        # Create loggers for different purposes
        self.app_logger = self._create_logger("app", "app.log")
        self.api_logger = self._create_logger("api", "api.log")
        self.audit_logger = self._create_logger("audit", "audit.log")
        self.error_logger = self._create_logger("error", "error.log")

    def _create_logger(self, name: str, filename: str) -> logging.Logger:
        """Create and configure a logger instance."""
        logger = logging.getLogger(f"dmn.{name}")
        logger.setLevel(self.level)
        logger.handlers.clear()  # Clear any existing handlers

        # Create file handler
        log_file = self.log_dir / filename
        handler = logging.FileHandler(log_file)
        handler.setLevel(self.level)

        # Set formatter
        if self.format_type == "json":
            handler.setFormatter(JSONFormatter())
        else:
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)

        logger.addHandler(handler)
        return logger

    def debug(self, message: str, **kwargs: Any) -> None:
        """Log debug-level message."""
        self._log(self.app_logger, logging.DEBUG, message, kwargs)

    def info(self, message: str, **kwargs: Any) -> None:
        """Log info-level message."""
        self._log(self.app_logger, logging.INFO, message, kwargs)

    def warning(self, message: str, **kwargs: Any) -> None:
        """Log warning-level message."""
        self._log(self.app_logger, logging.WARNING, message, kwargs)

    def error(self, message: str, **kwargs: Any) -> None:
        """Log error-level message."""
        self._log(self.error_logger, logging.ERROR, message, kwargs)

    def audit(self, event_type: str, details: Dict[str, Any]) -> None:
        """Log audit event."""
        audit_data = {
            "event_type": event_type,
            "timestamp": datetime.now().isoformat(),
            **details
        }
        self._log(self.audit_logger, logging.INFO, f"AUDIT: {event_type}", audit_data)

    def exception(self, message: str, exc_info: Any = True, **kwargs: Any) -> None:
        """Log exception with stack trace."""
        self.error_logger.exception(message, extra={"metadata": kwargs})

    def _log(self, logger: logging.Logger, level: int, message: str, metadata: Dict[str, Any]) -> None:
        """Internal logging method with metadata support."""
        if self.format_type == "json":
            # Metadata will be included in JSON format
            logger.log(level, message, extra={"metadata": metadata})
        else:
            # For text format, append metadata as string
            if metadata:
                metadata_str = ", ".join(f"{k}={v}" for k, v in metadata.items())
                message = f"{message} | {metadata_str}"
            logger.log(level, message)


class JSONFormatter(logging.Formatter):
    """Custom formatter that outputs logs as JSON."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.fromtimestamp(record.created).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add metadata if present
        if hasattr(record, 'metadata'):
            log_data.update(record.metadata)

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_data)
