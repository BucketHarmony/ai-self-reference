"""StateRepository interface (port) - Domain layer contract for state persistence."""

from abc import ABC, abstractmethod

from ..entities.state import AgentState


class StateRepository(ABC):
    """
    Repository interface for agent state persistence.

    This is a port in Clean Architecture - defines the contract for
    persisting and retrieving agent state.

    Note: AgentState is a singleton entity (only one instance exists).
    """

    @abstractmethod
    def save(self, state: AgentState) -> AgentState:
        """
        Persist agent state to storage.

        Args:
            state: AgentState to save

        Returns:
            The saved state

        Raises:
            RepositoryError: If save operation fails
        """
        pass

    @abstractmethod
    def load(self) -> AgentState:
        """
        Load current agent state from storage.

        If no state exists, initializes and returns default state.

        Returns:
            Current agent state

        Raises:
            RepositoryError: If load operation fails
        """
        pass

    @abstractmethod
    def initialize_default(self) -> AgentState:
        """
        Create and save default initial state.

        Returns:
            Newly initialized default state
        """
        pass

    @abstractmethod
    def exists(self) -> bool:
        """
        Check if state exists in storage.

        Returns:
            True if state has been initialized
        """
        pass
