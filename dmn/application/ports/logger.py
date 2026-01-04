"""Logger interface (port) - Application layer contract for logging operations."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class Logger(ABC):
    """
    Interface for logging operations.

    This is a port in Clean Architecture - the application layer defines
    the interface, and adapter layer provides implementations (e.g., FileLogger).
    """

    @abstractmethod
    def debug(self, message: str, **kwargs: Any) -> None:
        """
        Log debug-level message.

        Args:
            message: Log message
            **kwargs: Additional structured data to log
        """
        pass

    @abstractmethod
    def info(self, message: str, **kwargs: Any) -> None:
        """
        Log info-level message.

        Args:
            message: Log message
            **kwargs: Additional structured data to log
        """
        pass

    @abstractmethod
    def warning(self, message: str, **kwargs: Any) -> None:
        """
        Log warning-level message.

        Args:
            message: Log message
            **kwargs: Additional structured data to log
        """
        pass

    @abstractmethod
    def error(self, message: str, **kwargs: Any) -> None:
        """
        Log error-level message.

        Args:
            message: Log message
            **kwargs: Additional structured data to log
        """
        pass

    @abstractmethod
    def audit(self, event_type: str, details: Dict[str, Any]) -> None:
        """
        Log audit event (memory operations, state changes, etc.).

        Args:
            event_type: Type of audit event (e.g., "memory_created", "loop_executed")
            details: Structured details about the event
        """
        pass

    @abstractmethod
    def exception(self, message: str, exc_info: Any = True, **kwargs: Any) -> None:
        """
        Log exception with stack trace.

        Args:
            message: Log message
            exc_info: Exception info (typically True to capture current exception)
            **kwargs: Additional structured data to log
        """
        pass
