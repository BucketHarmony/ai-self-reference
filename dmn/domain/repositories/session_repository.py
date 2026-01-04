"""SessionRepository interface (port) - Domain layer contract for session persistence."""

from abc import ABC, abstractmethod
from typing import List, Optional

from ..entities.session import Session


class SessionRepository(ABC):
    """
    Repository interface for session persistence operations.

    This is a port in Clean Architecture - the domain layer defines
    the interface, and adapter layer provides implementations.
    """

    @abstractmethod
    def save(self, session: Session) -> Session:
        """
        Persist a session to storage.

        Args:
            session: Session entity to save

        Returns:
            The saved session

        Raises:
            RepositoryError: If save operation fails
        """
        pass

    @abstractmethod
    def find_by_id(self, session_id: str) -> Optional[Session]:
        """
        Retrieve session by ID.

        Args:
            session_id: Unique session identifier

        Returns:
            Session if found, None otherwise
        """
        pass

    @abstractmethod
    def find_active(self) -> Optional[Session]:
        """
        Find currently active session (ended_at is NULL).

        Returns:
            Active session if exists, None otherwise
        """
        pass

    @abstractmethod
    def get_all(self, limit: Optional[int] = None) -> List[Session]:
        """
        Get all sessions.

        Args:
            limit: Optional limit on number of sessions to return

        Returns:
            List of sessions, ordered by started_at DESC
        """
        pass

    @abstractmethod
    def update(self, session: Session) -> Session:
        """
        Update existing session.

        Args:
            session: Session entity with updated fields

        Returns:
            The updated session

        Raises:
            RepositoryError: If session doesn't exist or update fails
        """
        pass

    @abstractmethod
    def end_session(self, session_id: str) -> bool:
        """
        Mark a session as ended.

        Args:
            session_id: Session to end

        Returns:
            True if ended, False if not found

        Raises:
            RepositoryError: If update fails
        """
        pass

    @abstractmethod
    def delete(self, session_id: str) -> bool:
        """
        Delete session by ID.

        Args:
            session_id: Session identifier

        Returns:
            True if deleted, False if not found
        """
        pass
