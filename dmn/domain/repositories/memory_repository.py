"""MemoryRepository interface (port) - Domain layer contract for memory persistence."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from ..entities.memory import Memory


class MemoryRepository(ABC):
    """
    Repository interface for memory persistence operations.

    This is a port in Clean Architecture - the domain layer defines
    the interface, and adapter layer provides implementations.
    """

    @abstractmethod
    def save(self, memory: Memory) -> Memory:
        """
        Persist a memory to storage.

        Args:
            memory: Memory entity to save

        Returns:
            The saved memory (with any generated fields populated)

        Raises:
            RepositoryError: If save operation fails
        """
        pass

    @abstractmethod
    def find_by_id(self, memory_id: str) -> Optional[Memory]:
        """
        Retrieve memory by ID.

        Args:
            memory_id: Unique memory identifier

        Returns:
            Memory if found, None otherwise
        """
        pass

    @abstractmethod
    def find_by_timeframe(
        self,
        start: datetime,
        end: datetime,
        memory_type: Optional[str] = None
    ) -> List[Memory]:
        """
        Retrieve memories within time range, optionally filtered by type.

        Args:
            start: Start of time range (inclusive)
            end: End of time range (inclusive)
            memory_type: Optional filter by memory type

        Returns:
            List of memories matching criteria, ordered by created_at DESC
        """
        pass

    @abstractmethod
    def find_by_tag(self, tag: str) -> List[Memory]:
        """
        Retrieve all memories with given tag.

        Args:
            tag: Tag to search for

        Returns:
            List of memories with the tag, ordered by created_at DESC
        """
        pass

    @abstractmethod
    def find_by_entity(self, entity_name: str) -> List[Memory]:
        """
        Retrieve memories mentioning specific entity.

        Args:
            entity_name: Name of entity to search for

        Returns:
            List of memories mentioning the entity, ordered by created_at DESC
        """
        pass

    @abstractmethod
    def find_by_session(self, session_id: str) -> List[Memory]:
        """
        Retrieve all memories for a specific session.

        Args:
            session_id: Session identifier

        Returns:
            List of memories for the session, ordered by created_at ASC
        """
        pass

    @abstractmethod
    def update(self, memory: Memory) -> Memory:
        """
        Update existing memory.

        Args:
            memory: Memory entity with updated fields

        Returns:
            The updated memory

        Raises:
            RepositoryError: If memory doesn't exist or update fails
        """
        pass

    @abstractmethod
    def delete(self, memory_id: str) -> bool:
        """
        Delete memory by ID.

        Args:
            memory_id: Unique memory identifier

        Returns:
            True if deleted, False if not found
        """
        pass

    @abstractmethod
    def link_memories(
        self,
        source_id: str,
        target_id: str,
        link_type: str
    ) -> None:
        """
        Create relationship between two memories.

        Args:
            source_id: Source memory ID
            target_id: Target memory ID
            link_type: Type of relationship (e.g., 'summary_of', 'related_to')

        Raises:
            RepositoryError: If either memory doesn't exist
        """
        pass

    @abstractmethod
    def get_linked_memories(
        self,
        memory_id: str,
        link_type: Optional[str] = None
    ) -> List[Memory]:
        """
        Get memories linked to given memory.

        Args:
            memory_id: Memory ID to find links for
            link_type: Optional filter by link type

        Returns:
            List of linked memories
        """
        pass

    @abstractmethod
    def count_by_type(self, memory_type: str) -> int:
        """
        Count memories of a specific type.

        Args:
            memory_type: Type to count

        Returns:
            Number of memories of that type
        """
        pass

    @abstractmethod
    def get_recent(self, limit: int, memory_type: Optional[str] = None) -> List[Memory]:
        """
        Get most recent memories.

        Args:
            limit: Maximum number of memories to return
            memory_type: Optional filter by type

        Returns:
            List of recent memories, ordered by created_at DESC
        """
        pass
